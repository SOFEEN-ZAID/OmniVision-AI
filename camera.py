
import av
import time
import threading

from object_detector import detect_objects


class CameraProcessor:

    def __init__(self, confidence=0.45):

        self.confidence = confidence
        self.lock = threading.Lock()
        self.detections = []
        self.fps = 0
        self.error = None

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")
        start = time.perf_counter()

        try:
            annotated, detections = detect_objects(
                image,
                self.confidence
            )

            elapsed = time.perf_counter() - start

            with self.lock:
                self.detections = detections
                self.fps = round(
                    1 / max(elapsed, 0.0001), 2
                )
                self.error = None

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
            return (
                list(self.detections),
                self.fps,
                self.error
            )
