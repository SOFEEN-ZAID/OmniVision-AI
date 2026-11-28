
import cv2
import torch
import easyocr
import threading
import numpy as np

from functools import lru_cache


ocr_lock = threading.Lock()


@lru_cache(maxsize=1)
def load_ocr_model():

    return easyocr.Reader(
        ["en"],
        gpu=torch.cuda.is_available()
    )


def extract_text(image, min_confidence=0.30):

    reader = load_ocr_model()

    with ocr_lock:
        results = reader.readtext(
            image,
            detail=1,
            paragraph=False
        )

    annotated = image.copy()
    extracted_lines = []
    records = []

    for box, text, confidence in results:

        if confidence < min_confidence:
            continue

        points = np.array(
            box,
            dtype=np.int32
        )

        cv2.polylines(
            annotated,
            [points],
            True,
            (0, 255, 0),
            2
        )

        x, y = points[0]

        cv2.putText(
            annotated,
            f"{confidence * 100:.1f}%",
            (int(x), max(20, int(y) - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 0),
            2
        )

        extracted_lines.append(text)

        records.append({
            "text": text,
            "confidence": round(
                confidence * 100, 2
            )
        })

    full_text = "\n".join(extracted_lines)

    return annotated, full_text, records


if __name__ == "__main__":

    load_ocr_model()

    print("EasyOCR loaded successfully!")

    print(
        "Processing device:",
        "GPU" if torch.cuda.is_available()
        else "CPU"
    )
