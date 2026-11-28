
from pathlib import Path
from urllib.request import urlretrieve

MODELS = Path(__file__).parent / "models"

MODELS.mkdir(exist_ok=True)

destination = MODELS / "hand_landmarker.task"

URL = (
    "https://storage.googleapis.com/"
    "mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/1/"
    "hand_landmarker.task"
)

if destination.exists():

    print("Hand landmarker model already exists.")

else:

    print("Downloading MediaPipe hand landmarker...")

    temporary = destination.with_suffix(".download")

    try:

        urlretrieve(URL, temporary)

        temporary.replace(destination)

        print("Model downloaded successfully.")

    finally:

        if temporary.exists():

            temporary.unlink()

print("Model location:", destination)
