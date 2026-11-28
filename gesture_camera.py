
import av
import time
import threading

from datetime import datetime
from collections import deque

from gesture_engine import GestureEngine
from voice_engine import announce


class GestureCameraProcessor:

    def __init__(
        self,
        swap_handedness=False,
        voice_enabled=False,
        rate=165,
        volume=1.0
    ):

        self.engine = GestureEngine(
            swap_handedness=swap_handedness
        )

        self.lock = threading.Lock()

        self.voice_enabled = voice_enabled

        self.rate = rate
        self.volume = volume

        self.hand_data = []

        self.combined = None

        self.fps = 0

        self.error = None

        self.history = deque(maxlen=1000)

        self.pending = {}

        self.confirmed = {}

        self.last_events = {}

    def set_voice_enabled(
        self,
        enabled,
        rate=165,
        volume=1.0
    ):

        with self.lock:

            self.voice_enabled = bool(enabled)

            self.rate = rate

            self.volume = volume

    def speak_gesture(
        self,
        hand,
        gesture,
        fingers
    ):

        if not self.voice_enabled:

            return

        if gesture == "Custom Gesture":

            return

        if gesture == "Assalamu Alaikum":

            message = "Assalamu Alaikum."

        elif hand == "Both":

            message = gesture

        else:

            message = (
                f"{hand} hand. "
                f"{gesture}. "
                f"{fingers} fingers."
            )

        announce(
            message,
            rate=self.rate,
            volume=self.volume,
            cooldown=5
        )

    def record_gestures(
        self,
        hands,
        combined
    ):

        now = time.monotonic()

        current = {}

        for hand in hands:

            current[hand["hand"]] = (
                hand["gesture"],
                hand["fingers"]
            )

        if combined:

            current["Both"] = (
                combined,
                sum(
                    hand["fingers"]
                    for hand in hands
                )
            )

        for key in list(self.pending):

            if key not in current:

                self.pending.pop(key, None)

                self.confirmed.pop(key, None)

        for hand, (gesture, fingers) in current.items():

            previous = self.pending.get(hand)

            if previous is None or previous[0] != gesture:

                self.pending[hand] = (
                    gesture,
                    now
                )

                continue

            if now - previous[1] < 0.25:

                continue

            if self.confirmed.get(hand) == gesture:

                continue

            event_key = (hand, gesture)

            last_time = self.last_events.get(
                event_key,
                -1000
            )

            if now - last_time < 1.5:

                continue

            self.history.append({
                "timestamp": datetime.now().isoformat(
                    sep=" ",
                    timespec="seconds"
                ),
                "hand": hand,
                "gesture": gesture,
                "fingers": fingers
            })

            self.confirmed[hand] = gesture

            self.last_events[event_key] = now

            if combined and hand != "Both":

                continue

            if (
                hand == "Right"
                and gesture == "Open Palm / Stop"
            ):

                continue

            self.speak_gesture(
                hand,
                gesture,
                fingers
            )

    def recv(self, frame):

        image = frame.to_ndarray(
            format="bgr24"
        )

        start = time.perf_counter()

        try:

            annotated, hands, combined = (
                self.engine.process(image)
            )

            elapsed = (
                time.perf_counter() - start
            )

            with self.lock:

                self.hand_data = hands

                self.combined = combined

                self.fps = round(
                    1 / max(elapsed, 0.0001),
                    2
                )

                self.error = None

                self.record_gestures(
                    hands,
                    combined
                )

            return av.VideoFrame.from_ndarray(
                annotated,
                format="bgr24"
            )

        except Exception as error:

            with self.lock:

                self.error = str(error)

            return frame

    def get_stats(self):

        with self.lock:

            return {
                "hands": [
                    dict(hand)
                    for hand in self.hand_data
                ],
                "combined": self.combined,
                "fps": self.fps,
                "error": self.error,
                "history": [
                    dict(event)
                    for event in self.history
                ]
            }

    def clear_history(self):

        with self.lock:

            self.history.clear()

            self.pending.clear()

            self.confirmed.clear()

            self.last_events.clear()
