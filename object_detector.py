
from ultralytics import YOLO
from functools import lru_cache
import torch
import threading

model_lock = threading.Lock()


@lru_cache(maxsize=1)
def load_model():
    return YOLO("yolo11n.pt")


def get_device():
    return "cuda:0" if torch.cuda.is_available() else "cpu"


def detect_objects(frame, confidence=0.45):

    model = load_model()

    with model_lock:
        results = model.predict(
            source=frame,
            conf=confidence,
            device=get_device(),
            imgsz=640,
            verbose=False
        )

    result = results[0]
    detections = []

    for box in result.boxes:

        class_id = int(box.cls.item())
        score = float(box.conf.item())

        detections.append({
            "object": result.names[class_id],
            "confidence": round(score * 100, 2),
            "box": box.xyxy[0].tolist()
        })

    annotated_frame = result.plot()

    return annotated_frame, detections


if __name__ == "__main__":
    load_model()
    print("YOLO11 loaded successfully!")
    print("Processing device:", get_device())
