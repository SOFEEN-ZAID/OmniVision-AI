
import cv2
import time
import threading
import mediapipe as mp
import numpy as np
import urllib.request

from pathlib import Path
from collections import deque
from functools import lru_cache


MODEL_PATH = (
    Path(__file__).parent
    / "models"
    / "hand_landmarker.task"
)

MODEL_URL = (
    "https://storage.googleapis.com/"
    "mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/1/"
    "hand_landmarker.task"
)

MODEL_LOCK = threading.Lock()

CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]


def download_model():

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not MODEL_PATH.exists():

        print("Downloading MediaPipe model...")

        temporary = MODEL_PATH.with_suffix(".tmp")

        urllib.request.urlretrieve(
            MODEL_URL,
            str(temporary)
        )

        temporary.replace(MODEL_PATH)

        print("Model downloaded successfully!")


@lru_cache(maxsize=1)
def load_hand_model():

    download_model()

    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(
            model_asset_path=str(MODEL_PATH)
        ),
        running_mode=mp.tasks.vision.RunningMode.IMAGE,
        num_hands=2,
        min_hand_detection_confidence=0.5,
        min_hand_presence_confidence=0.5
    )

    return (
        mp.tasks.vision.HandLandmarker
        .create_from_options(options)
    )


def distance(a, b):

    return float(np.linalg.norm(a - b))


def angle(a, b, c):

    ba = a - b
    bc = c - b

    denominator = (
        np.linalg.norm(ba)
        * np.linalg.norm(bc)
    )

    if denominator < 1e-8:
        return 0.0

    cosine = np.dot(ba, bc) / denominator

    return float(
        np.degrees(
            np.arccos(
                np.clip(cosine, -1, 1)
            )
        )
    )


def get_fingers(points):

    palm = max(
        distance(points[0], points[9]),
        1e-6
    )

    thumb = (
        angle(points[2], points[3], points[4]) > 145
        and distance(points[4], points[5]) > palm * 0.55
    )

    fingers = [int(thumb)]

    joints = [
        (5, 6, 7, 8),
        (9, 10, 11, 12),
        (13, 14, 15, 16),
        (17, 18, 19, 20)
    ]

    for mcp, pip, dip, tip in joints:

        extended = (
            angle(
                points[mcp],
                points[pip],
                points[dip]
            ) > 150
            and angle(
                points[pip],
                points[dip],
                points[tip]
            ) > 145
        )

        fingers.append(int(extended))

    return fingers


def get_direction(vector):

    x, y = vector[:2]

    if abs(x) > abs(y):

        return "Right" if x > 0 else "Left"

    return "Down" if y > 0 else "Up"


def classify_static(points, fingers):

    pattern = tuple(fingers)

    palm = max(
        distance(points[0], points[9]),
        1e-6
    )

    pinch_distance = (
        distance(points[4], points[8]) / palm
    )

    # OK sign and pinch
    if pinch_distance < 0.25:

        if fingers[2:] == [1, 1, 1]:
            return "OK Sign"

        if sum(fingers[2:]) <= 1:
            return "Pinch"

    if pattern == (0, 0, 0, 0, 0):
        return "Closed Fist"

    if pattern == (1, 1, 1, 1, 1):
        return "Open Palm / Stop"

    if pattern == (1, 0, 0, 0, 0):

        direction = get_direction(
            points[4] - points[2]
        )

        if direction == "Up":
            return "Thumbs Up"

        if direction == "Down":
            return "Thumbs Down"

        return "Thumb Extended"

    if pattern == (0, 1, 0, 0, 0):

        direction = get_direction(
            points[8] - points[5]
        )

        return f"Pointing {direction}"

    gestures = {
        (0, 1, 1, 0, 0): "Peace Sign",
        (1, 1, 0, 0, 1): "I Love You",
        (0, 1, 0, 0, 1): "Rock Sign",
        (1, 0, 0, 0, 1): "Call Me",
        (0, 1, 1, 1, 0): "Three Fingers",
        (0, 1, 1, 1, 1): "Four Fingers"
    }

    return gestures.get(
        pattern,
        "Custom Gesture"
    )


class GestureEngine:

    def __init__(self, swap_handedness=False):

        self.swap_handedness = swap_handedness

        self.motion = {
            "Left": deque(maxlen=120),
            "Right": deque(maxlen=120)
        }

        self.greeting_start = None

        self.clap_history = deque(maxlen=120)

    def detect_wave(self, hand, points, now):

        history = self.motion[hand]

        center = np.mean(
            points[[0, 5, 9, 13, 17]],
            axis=0
        )

        history.append(
            (now, float(center[0]))
        )

        while history and now - history[0][0] > 1.5:
            history.popleft()

        if len(history) < 6:
            return False

        positions = np.array([
            item[1] for item in history
        ])

        if np.ptp(positions) < 0.08:
            return False

        changes = np.diff(positions)

        changes = changes[
            np.abs(changes) > 0.008
        ]

        if len(changes) < 3:
            return False

        signs = np.sign(changes)

        reversals = np.sum(
            signs[1:] != signs[:-1]
        )

        return reversals >= 2

    def detect_greeting(self, points, now):

        upright = (
            points[12][1]
            < points[0][1] - 0.08
        )

        history = self.motion["Right"]

        positions = [
            item[1] for item in history
            if now - item[0] <= 1.2
        ]

        stable = (
            len(positions) >= 3
            and np.ptp(positions) < 0.035
        )

        if not upright or not stable:

            self.greeting_start = None

            return False

        if self.greeting_start is None:

            self.greeting_start = now

        return (
            now - self.greeting_start >= 1.2
        )

    def classify_two_hands(self, hands, now):

        if len(hands) != 2:

            self.clap_history.clear()

            return None

        first, second = hands

        a = first["points"]
        b = second["points"]

        scale = max(
            (
                distance(a[0], a[9])
                + distance(b[0], b[9])
            ) / 2,
            1e-6
        )

        center_a = np.mean(
            a[[0, 5, 9, 13, 17]],
            axis=0
        )

        center_b = np.mean(
            b[[0, 5, 9, 13, 17]],
            axis=0
        )

        gap = distance(center_a, center_b) / scale

        both_open = (
            sum(first["finger_states"]) >= 4
            and sum(second["finger_states"]) >= 4
        )

        if both_open:

            self.clap_history.append(
                (now, gap)
            )

            while (
                self.clap_history
                and now - self.clap_history[0][0] > 1.5
            ):

                self.clap_history.popleft()

            gaps = [
                item[1]
                for item in self.clap_history
            ]

            if (
                len(gaps) >= 4
                and max(gaps) > 1.6
                and min(gaps) < 0.75
                and gap > 1.0
            ):

                return "Clapping"

        else:

            self.clap_history.clear()

        thumbs_close = (
            distance(a[4], b[4]) / scale < 0.4
        )

        indexes_close = (
            distance(a[8], b[8]) / scale < 0.4
        )

        index_curved = (
            angle(a[5], a[6], a[7]) < 155
            and angle(b[5], b[6], b[7]) < 155
        )

        if (
            thumbs_close
            and indexes_close
            and index_curved
            and not both_open
        ):

            return "Heart Gesture"

        if both_open:

            return "Two Open Palms"

        return None

    def process(self, frame):

        now = time.monotonic()

        model = load_hand_model()

        annotated = frame.copy()

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=np.ascontiguousarray(rgb)
        )

        with MODEL_LOCK:

            result = model.detect(image)

        height, width = frame.shape[:2]

        hands = []
        active_hands = set()

        for i, landmarks in enumerate(
            result.hand_landmarks
        ):

            hand = (
                result.handedness[i][0]
                .category_name
            )

            if self.swap_handedness:

                hand = (
                    "Left" if hand == "Right"
                    else "Right"
                )

            active_hands.add(hand)

            points = np.array([
                [
                    lm.x,
                    lm.y * height / width,
                    lm.z
                ]
                for lm in landmarks
            ])

            fingers = get_fingers(points)

            gesture = classify_static(
                points,
                fingers
            )

            if sum(fingers) == 5:

                waving = self.detect_wave(
                    hand,
                    points,
                    now
                )

                if waving:

                    gesture = "Hand Waving"

                    if hand == "Right":
                        self.greeting_start = None

                elif hand == "Right":

                    if self.detect_greeting(
                        points,
                        now
                    ):

                        gesture = "Assalamu Alaikum"

            else:

                self.motion[hand].clear()

                if hand == "Right":

                    self.greeting_start = None

            coordinates = [
                (
                    int(lm.x * width),
                    int(lm.y * height)
                )
                for lm in landmarks
            ]

            for start, end in CONNECTIONS:

                cv2.line(
                    annotated,
                    coordinates[start],
                    coordinates[end],
                    (255, 180, 0),
                    2
                )

            for point in coordinates:

                cv2.circle(
                    annotated,
                    point,
                    4,
                    (0, 255, 0),
                    -1
                )

            hands.append({
                "hand": hand,
                "gesture": gesture,
                "fingers": sum(fingers),
                "landmarks": len(landmarks),
                "points": points,
                "finger_states": fingers,
                "coordinates": coordinates
            })

        for hand in ["Left", "Right"]:

            if hand not in active_hands:

                self.motion[hand].clear()

        if "Right" not in active_hands:

            self.greeting_start = None

        combined = self.classify_two_hands(
            hands,
            now
        )

        records = []

        for hand in hands:

            coordinates = hand["coordinates"]

            x = max(
                0,
                min(p[0] for p in coordinates)
            )

            y = max(
                25,
                min(p[1] for p in coordinates) - 15
            )

            label = (
                f"{hand['hand']}: "
                f"{hand['gesture']} "
                f"({hand['fingers']})"
            )

            cv2.putText(
                annotated,
                label,
                (x, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )

            records.append({
                "hand": hand["hand"],
                "gesture": hand["gesture"],
                "fingers": hand["fingers"],
                "landmarks": hand["landmarks"]
            })

        total_fingers = sum(
            hand["fingers"]
            for hand in hands
        )

        cv2.rectangle(
            annotated,
            (0, 0),
            (width, 42),
            (20, 20, 20),
            -1
        )

        cv2.putText(
            annotated,
            f"Hands: {len(hands)} | Fingers: {total_fingers}",
            (10, 27),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2
        )

        if combined:

            cv2.putText(
                annotated,
                combined,
                (10, height - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

        return annotated, records, combined


if __name__ == "__main__":

    load_hand_model()

    print(
        "Advanced gesture model loaded successfully!"
    )
