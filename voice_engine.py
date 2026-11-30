
import io
import sys
import time
import queue
import threading
import subprocess
import os
import platform

SERVER_SPEECH_ENABLED = (
    platform.system() == "Windows"
    and os.getenv("OMNIVISION_BROWSER_SPEECH", "0") != "1"
)
from pathlib import Path
from functools import lru_cache
from faster_whisper import WhisperModel


MODEL_SIZE = "base"

MODEL_DIRECTORY = (
    Path(__file__).parent / "models" / "whisper"
)

MODEL_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True
)

STT_LOCK = threading.Lock()
SPEECH_LOCK = threading.Lock()


# =========================
# SPEECH RECOGNITION
# =========================

@lru_cache(maxsize=1)
def load_speech_model():

    return WhisperModel(
        MODEL_SIZE,
        device="cpu",
        compute_type="int8",
        download_root=str(MODEL_DIRECTORY)
    )


def transcribe_audio(audio_bytes, language=None):

    if not audio_bytes:
        raise ValueError("No audio was provided.")

    model = load_speech_model()

    audio = io.BytesIO(audio_bytes)

    start = time.perf_counter()

    with STT_LOCK:

        segments, info = model.transcribe(
            audio,
            language=language,
            beam_size=3,
            vad_filter=True
        )

        records = []

        for segment in segments:

            text = segment.text.strip()

            if text:

                records.append({
                    "start": round(segment.start, 2),
                    "end": round(segment.end, 2),
                    "text": text
                })

    full_text = " ".join(
        item["text"] for item in records
    )

    return {
        "text": full_text,
        "language": info.language,
        "language_probability": round(
            info.language_probability * 100, 2
        ),
        "segments": records,
        "processing_time": round(
            time.perf_counter() - start, 2
        )
    }


# =========================
# SPEECH ENGINE SETTINGS
# =========================

def configure_engine(engine, rate=165, volume=1.0):

    engine.setProperty(
        "rate",
        max(80, min(250, int(rate)))
    )

    engine.setProperty(
        "volume",
        max(0.0, min(1.0, float(volume)))
    )


# =========================
# ISOLATED SPEECH PROCESS
# =========================

SPEECH_SCRIPT = """
import sys
import pyttsx3

text = sys.argv[1]
rate = int(sys.argv[2])
volume = float(sys.argv[3])

engine = pyttsx3.init(driverName="sapi5")

engine.setProperty("rate", rate)
engine.setProperty("volume", volume)

engine.say(text)
engine.runAndWait()
engine.stop()
"""


def speak_now(text, rate=165, volume=1.0):

    if not SERVER_SPEECH_ENABLED:
        return

    text = str(text).strip()[:2000]

    if not text:
        return

    rate = max(80, min(250, int(rate)))

    volume = max(
        0.0, min(1.0, float(volume))
    )

    with SPEECH_LOCK:

        result = subprocess.run(
            [
                sys.executable,
                "-c",
                SPEECH_SCRIPT,
                text,
                str(rate),
                str(volume)
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=240,
            creationflags=getattr(
                subprocess,
                "CREATE_NO_WINDOW",
                0
            )
        )

        if result.returncode != 0:

            raise RuntimeError(
                result.stderr.strip()
                or "Windows speech playback failed."
            )


# =========================
# BACKGROUND SPEECH QUEUE
# =========================

class VoiceAnnouncer:

    def __init__(self):

        self.messages = queue.Queue(
            maxsize=5
        )

        self.last_spoken = {}

        self.lock = threading.Lock()

        self.error = None

        self.worker = threading.Thread(
            target=self.run,
            daemon=True,
            name="OmniVisionSpeechWorker"
        )

        self.worker.start()

    def announce(
        self,
        text,
        rate=165,
        volume=1.0,
        cooldown=4
    ):

        text = str(text).strip()[:2000]

        if not text:
            return False

        now = time.monotonic()

        with self.lock:

            previous = self.last_spoken.get(
                text, -1000
            )

            if now - previous < cooldown:
                return False

            if not self.worker.is_alive():

                self.worker = threading.Thread(
                    target=self.run,
                    daemon=True,
                    name="OmniVisionSpeechWorker"
                )

                self.worker.start()

            try:

                self.messages.put_nowait(
                    (text, rate, volume)
                )

            except queue.Full:

                self.error = "Speech queue is full."

                return False

            self.last_spoken[text] = now

            if len(self.last_spoken) > 500:
                self.last_spoken.clear()

            print(
                "[VOICE] Queued:",
                text[:100],
                flush=True
            )

            return True

    def run(self):

        while True:

            text, rate, volume = (
                self.messages.get()
            )

            try:

                print(
                    "[VOICE] Speaking:",
                    text[:100],
                    flush=True
                )

                speak_now(
                    text,
                    rate,
                    volume
                )

                self.error = None

                print(
                    "[VOICE] Playback completed.",
                    flush=True
                )

            except Exception as error:

                self.error = str(error)

                print(
                    "[VOICE ERROR]",
                    self.error,
                    flush=True
                )

            finally:

                self.messages.task_done()

    def clear_pending(self):

        with self.lock:

            while True:

                try:

                    self.messages.get_nowait()

                    self.messages.task_done()

                except queue.Empty:

                    break

            self.last_spoken.clear()


# =========================
# GLOBAL ANNOUNCER
# =========================

@lru_cache(maxsize=1)
def get_announcer():

    return VoiceAnnouncer()


def announce(
    text,
    rate=165,
    volume=1.0,
    cooldown=4
):

    if not SERVER_SPEECH_ENABLED:
        return False

    return get_announcer().announce(
        text,
        rate,
        volume,
        cooldown
    )

def clear_announcements():

    if SERVER_SPEECH_ENABLED:
        get_announcer().clear_pending()


# =========================
# TEST SPEECH ENGINE
# =========================

if __name__ == "__main__":

    print("Testing direct speech...")

    speak_now(
        "Assalamu Alaikum. "
        "Welcome to OmniVision AI."
    )

    print("Testing background speech...")

    announce(
        "The advanced voice engine is ready.",
        cooldown=0
    )

    get_announcer().messages.join()

    print(
        "Speech error:",
        get_announcer().error
    )

    print("Loading speech recognition model...")

    load_speech_model()

    print("Whisper model loaded successfully!")

    print("Voice engine is ready.")
