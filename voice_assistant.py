
import re
import sys
import platform
import torch

from datetime import datetime
from collections import Counter


GESTURES = [
    "Closed Fist",
    "Open Palm / Stop",
    "Thumbs Up",
    "Thumbs Down",
    "Peace Sign",
    "OK Sign",
    "Pointing Up",
    "Pointing Down",
    "Pointing Left",
    "Pointing Right",
    "I Love You",
    "Rock Sign",
    "Call Me",
    "Pinch",
    "Hand Waving",
    "Clapping",
    "Assalamu Alaikum",
    "Heart Gesture",
    "Two Open Palms",
    "Three Fingers",
    "Four Fingers"
]


COMMAND_GROUPS = {
    "Greetings": [
        "Assalamu Alaikum",
        "Hello",
        "Good morning",
        "Good afternoon",
        "Good evening",
        "How are you",
        "Who are you",
        "Thank you",
        "Goodbye",
        "Tell me a joke"
    ],

    "Object Intelligence": [
        "What can you see",
        "Count objects",
        "Count people",
        "Is there a laptop",
        "Is there a phone",
        "Is there a bottle",
        "Highest confidence",
        "Lowest confidence",
        "List unique objects",
        "Average detection confidence"
    ],

    "Document Intelligence": [
        "Read document",
        "Count words",
        "Count characters",
        "Count lines",
        "Read first line",
        "Read last line",
        "Document preview",
        "OCR confidence"
    ],

    "Gesture Intelligence": [
        "Recognize gesture",
        "How many fingers",
        "Count hands",
        "Right hand gesture",
        "Left hand gesture",
        "Gesture history",
        "Most frequent gesture",
        "Count unique gestures",
        "Supported gestures",
        "Say Assalamu Alaikum"
    ],

    "System Intelligence": [
        "What is the time",
        "What is today's date",
        "What day is it",
        "GPU information",
        "GPU memory",
        "CUDA status",
        "Python version",
        "PyTorch version",
        "Operating system",
        "Application version",
        "Project technologies",
        "Help"
    ],

    "Application Controls": [
        "Open Live Camera",
        "Open Image Detection",
        "Open Document OCR",
        "Open Gesture Recognition",
        "Open Gesture Analytics",
        "Go to Home",
        "Open Voice History",
        "Open System Information",
        "Stop queued speaking",
        "Repeat last response",
        "Speak faster",
        "Speak slower"
    ]
}


NAVIGATION = {
    "open live camera": "Live Camera",
    "open image detection": "Image Detection",
    "open document ocr": "Document OCR",
    "open gesture recognition": "Hand Gesture Recognition",
    "open gesture analytics": "Gesture Analytics",
    "go to home": "Home",
    "open voice history": "Voice History",
    "open system information": "System Information",
    "open voice assistant": "Voice Assistant"
}


ALIASES = {
    "hi": "hello",
    "hey": "hello",
    "assalamualaikum": "assalamu alaikum",
    "assalam alaikum": "assalamu alaikum",
    "salam alaikum": "assalamu alaikum",
    "as salam alaikum": "assalamu alaikum",
    "अस्सलाम वालेकुम": "assalamu alaikum",
    "thanks": "thank you",
    "bye": "goodbye",
    "your name": "who are you",
    "what do you see": "what can you see",
    "describe objects": "what can you see",
    "detected objects": "what can you see",
    "how many objects": "count objects",
    "how many people": "count people",
    "read text": "read document",
    "read the document": "read document",
    "document padho": "read document",
    "डॉक्यूमेंट पढ़ो": "read document",
    "finger count": "how many fingers",
    "how many hands": "count hands",
    "current time": "what is the time",
    "tell me the time": "what is the time",
    "what time is it": "what is the time",
    "current date": "what is today s date",
    "what is the date": "what is today s date",
    "tell me the date": "what is today s date",
    "system information": "gpu information",
    "graphics card": "gpu information",
    "stop speaking": "stop queued speaking",
    "repeat": "repeat last response",
    "home": "go to home",
    "open camera": "open live camera",
    "open ocr": "open document ocr",
    "open hand gesture recognition": "open gesture recognition",
    "what can you do": "help",
    "commands": "help"
}


def normalize_text(text):

    text = str(text).lower().strip()

    text = re.sub(
        r"[^\w\s]",
        " ",
        text
    )

    text = " ".join(text.split())

    for prefix in [
        "hey omnivision ",
        "omnivision ",
        "please ",
        "can you "
    ]:

        if text.startswith(prefix):

            text = text[len(prefix):]

    if text.endswith(" please"):

        text = text[:-7]

    return ALIASES.get(text, text)


def reply(intent, response, action=None, value=None):

    return {
        "intent": intent,
        "response": str(response),
        "action": action,
        "value": value
    }


def process_command(command, context=None):

    context = context or {}

    text = normalize_text(command)

    if not text:

        return reply(
            "empty",
            "Please enter a command."
        )

    # =========================
    # NAVIGATION
    # =========================

    if text in NAVIGATION:

        page = NAVIGATION[text]

        return reply(
            "navigation",
            f"Opening {page}.",
            "navigate",
            page
        )

    # =========================
    # SPEECH CONTROLS
    # =========================

    if text == "stop queued speaking":

        return reply(
            "speech_control",
            "Pending speech cleared.",
            "stop_speech"
        )

    if text == "repeat last response":

        previous = context.get(
            "last_response",
            ""
        )

        return reply(
            "speech_control",
            previous or "No previous response is available.",
            "repeat"
        )

    if text == "speak faster":

        return reply(
            "speech_control",
            "Speaking speed increased.",
            "change_rate",
            15
        )

    if text == "speak slower":

        return reply(
            "speech_control",
            "Speaking speed decreased.",
            "change_rate",
            -15
        )

    # =========================
    # GREETINGS
    # =========================

    greetings = {
        "assalamu alaikum":
            "Wa Alaikum Assalam. Welcome to OmniVision AI.",

        "say assalamu alaikum":
            "Assalamu Alaikum.",

        "hello":
            "Hello. Welcome to OmniVision AI.",

        "good morning":
            "Good morning. Have a wonderful day.",

        "good afternoon":
            "Good afternoon. How can I help you?",

        "good evening":
            "Good evening. OmniVision AI is ready.",

        "how are you":
            "All available assistant systems are ready.",

        "who are you":
            "I am OmniVision AI, a local multimodal visual assistant.",

        "thank you":
            "You are welcome.",

        "goodbye":
            "Goodbye. Have a great day.",

        "tell me a joke":
            "Why do programmers prefer dark mode? Because light attracts bugs."
    }

    if text in greetings:

        return reply(
            "greeting",
            greetings[text]
        )

    # =========================
    # OBJECT INTELLIGENCE
    # =========================

    detections = context.get(
        "detections",
        []
    )

    counts = Counter(
        item.get("object", "unknown")
        for item in detections
    )

    object_commands = [
        "what can you see",
        "count objects",
        "count people",
        "is there a laptop",
        "is there a phone",
        "is there a bottle",
        "highest confidence",
        "lowest confidence",
        "list unique objects",
        "average detection confidence"
    ]

    if text in object_commands:

        if not context.get("detection_available", False):

            return reply(
                "object_intelligence",
                "Run image detection or refresh live camera statistics first."
            )

        if text == "count objects":

            response = (
                f"The latest result contains "
                f"{len(detections)} detected objects."
            )

        elif text == "count people":

            response = (
                f"{counts.get('person', 0)} "
                "people were detected."
            )

        elif text == "what can you see":

            summary = ", ".join(
                f"{count} {name}"
                for name, count in counts.items()
            )

            response = (
                f"The latest result contains {summary}."
                if summary
                else "No supported objects were detected."
            )

        elif text.startswith("is there a "):

            name = text.replace(
                "is there a ",
                "",
                1
            )

            model_name = (
                "cell phone"
                if name == "phone"
                else name
            )

            count = counts.get(
                model_name,
                0
            )

            response = (
                f"Yes. Detected {count} {name}."
                if count
                else f"No {name} was detected."
            )

        elif text == "list unique objects":

            response = (
                "Detected categories: "
                + ", ".join(sorted(counts))
                if counts
                else "No objects were detected."
            )

        elif not detections:

            response = "No confidence scores are available."

        elif text == "highest confidence":

            item = max(
                detections,
                key=lambda x: x["confidence"]
            )

            response = (
                f"{item['object']} has the highest "
                f"confidence of {item['confidence']:.2f} percent."
            )

        elif text == "lowest confidence":

            item = min(
                detections,
                key=lambda x: x["confidence"]
            )

            response = (
                f"{item['object']} has the lowest "
                f"confidence of {item['confidence']:.2f} percent."
            )

        else:

            average = sum(
                item["confidence"]
                for item in detections
            ) / len(detections)

            response = (
                f"Average detection confidence is "
                f"{average:.2f} percent."
            )

        return reply(
            "object_intelligence",
            response
        )

    # =========================
    # DOCUMENT INTELLIGENCE
    # =========================

    document = context.get(
        "document_text",
        ""
    )

    records = context.get(
        "ocr_records",
        []
    )

    document_commands = [
        "read document",
        "count words",
        "count characters",
        "count lines",
        "read first line",
        "read last line",
        "document preview",
        "ocr confidence"
    ]

    if text in document_commands:

        if not document.strip():

            return reply(
                "document_intelligence",
                "Please extract document text using OCR first."
            )

        lines = [
            line.strip()
            for line in document.splitlines()
            if line.strip()
        ]

        if text == "read document":

            response = document

        elif text == "count words":

            response = (
                f"The document contains "
                f"{len(document.split())} words."
            )

        elif text == "count characters":

            response = (
                f"The document contains "
                f"{len(document)} characters."
            )

        elif text == "count lines":

            response = (
                f"The extracted text contains "
                f"{len(lines)} lines."
            )

        elif text == "read first line":

            response = lines[0]

        elif text == "read last line":

            response = lines[-1]

        elif text == "document preview":

            response = " ".join(
                document.split()[:50]
            )

        else:

            if records:

                average = sum(
                    item["confidence"]
                    for item in records
                ) / len(records)

                response = (
                    f"Average OCR confidence is "
                    f"{average:.2f} percent."
                )

            else:

                response = "OCR confidence is unavailable."

        return reply(
            "document_intelligence",
            response
        )

    # =========================
    # GESTURE INTELLIGENCE
    # =========================

    snapshot = context.get(
        "gesture_snapshot"
    ) or {}

    hands = snapshot.get(
        "hands",
        []
    )

    combined = snapshot.get(
        "combined"
    )

    history = context.get(
        "gesture_history",
        []
    )

    gesture_counts = Counter(
        event["gesture"]
        for event in history
    )

    if text == "supported gestures":

        return reply(
            "gesture_intelligence",
            "Supported gestures include "
            + ", ".join(GESTURES)
        )

    if text == "gesture history":

        return reply(
            "gesture_intelligence",
            f"There are {len(history)} recorded gesture events."
        )

    if text == "count unique gestures":

        return reply(
            "gesture_intelligence",
            f"There are {len(gesture_counts)} unique recorded gestures."
        )

    if text == "most frequent gesture":

        if gesture_counts:

            gesture, count = (
                gesture_counts.most_common(1)[0]
            )

            response = (
                f"{gesture} is the most frequent "
                f"gesture with {count} events."
            )

        else:

            response = "No gesture history is available."

        return reply(
            "gesture_intelligence",
            response
        )

    hand_commands = [
        "recognize gesture",
        "how many fingers",
        "count hands",
        "right hand gesture",
        "left hand gesture"
    ]

    if text in hand_commands:

        if not snapshot:

            return reply(
                "gesture_intelligence",
                "Please refresh gesture statistics first."
            )

        if text == "count hands":

            response = (
                f"{len(hands)} hands were detected."
            )

        elif text == "how many fingers":

            total = sum(
                hand["fingers"]
                for hand in hands
            )

            response = (
                f"{total} extended fingers were detected."
            )

        elif text in [
            "right hand gesture",
            "left hand gesture"
        ]:

            side = (
                "Right"
                if text.startswith("right")
                else "Left"
            )

            selected = next(
                (
                    hand for hand in hands
                    if hand["hand"] == side
                ),
                None
            )

            response = (
                f"{side} hand gesture is {selected['gesture']}."
                if selected
                else f"No {side.lower()} hand was detected."
            )

        else:

            response = ". ".join(
                f"{hand['hand']} hand: {hand['gesture']}"
                for hand in hands
            )

            if combined:

                response += (
                    f". Combined gesture: {combined}."
                )

            if not response:

                response = "No hands were detected."

        return reply(
            "gesture_intelligence",
            response
        )

    # =========================
    # SYSTEM INTELLIGENCE
    # =========================

    now = datetime.now()

    system_responses = {
        "what is the time":
            now.strftime("The current time is %I:%M %p."),

        "what is today s date":
            now.strftime("Today is %d %B %Y."),

        "what day is it":
            now.strftime("Today is %A."),

        "python version":
            f"Python version is {platform.python_version()}.",

        "pytorch version":
            f"PyTorch version is {torch.__version__}.",

        "operating system":
            f"The operating system is {platform.system()} {platform.release()}.",

        "application version":
            "OmniVision AI version 3.0.",

        "project technologies":
            "OmniVision AI uses Python, YOLO11, OpenCV, "
            "MediaPipe, EasyOCR, Faster Whisper, PyTorch, "
            "pyttsx3, Streamlit, Pandas and Plotly."
    }

    if text in system_responses:

        return reply(
            "system_intelligence",
            system_responses[text]
        )

    if text == "cuda status":

        return reply(
            "system_intelligence",
            "CUDA is available."
            if torch.cuda.is_available()
            else "CUDA is unavailable."
        )

    if text == "gpu information":

        response = (
            "Your graphics card is "
            + torch.cuda.get_device_name(0)
            if torch.cuda.is_available()
            else "No CUDA device is currently available."
        )

        return reply(
            "system_intelligence",
            response
        )

    if text == "gpu memory":

        if torch.cuda.is_available():

            memory = (
                torch.cuda.get_device_properties(0)
                .total_memory / 1024**3
            )

            response = (
                f"Total GPU memory is {memory:.2f} gigabytes."
            )

        else:

            response = "CUDA GPU memory is unavailable."

        return reply(
            "system_intelligence",
            response
        )

    if text == "help":

        total = sum(
            len(commands)
            for commands in COMMAND_GROUPS.values()
        )

        return reply(
            "help",
            f"I support {total} listed commands across greetings, "
            "object detection, document OCR, gesture recognition, "
            "system information and application controls. "
            "Open the command library to see all commands."
        )

    return reply(
        "unknown",
        "This command is not supported yet. "
        "Please check the command library."
    )


if __name__ == "__main__":

    total = sum(
        len(commands)
        for commands in COMMAND_GROUPS.values()
    )

    print("Available commands:", total)

    for group, commands in COMMAND_GROUPS.items():

        print("\n", group)

        for command in commands:

            result = process_command(command)

            print(
                command,
                "->",
                result["intent"]
            )
