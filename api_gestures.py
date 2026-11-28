
import av
import cv2
import time
import threading
import numpy as np

from fastapi import APIRouter, UploadFile, File, Form
from fastapi import HTTPException
from fastapi.concurrency import run_in_threadpool

from gesture_camera import GestureCameraProcessor

from api_services import decode_image, encode_image
from api_database import save_analysis

router = APIRouter(prefix="/api/gestures")

GESTURE_LOCK = threading.RLock()

processor = None
current_swap = False


def get_processor(swap=False):

    global processor, current_swap

    if processor is None or current_swap != swap:

        processor = GestureCameraProcessor(
            swap_handedness=swap,
            voice_enabled=False
        )

        current_swap = swap

    return processor


def process_frame(
    data,
    swap,
    voice,
    rate,
    volume
):

    image = decode_image(data)

    frame = cv2.cvtColor(
        np.array(image),
        cv2.COLOR_RGB2BGR
    )

    frame = cv2.resize(frame, (640, 480))

    start = time.perf_counter()

    with GESTURE_LOCK:

        camera = get_processor(swap)

        camera.set_voice_enabled(
            voice,
            rate=rate,
            volume=volume
        )

        video_frame = av.VideoFrame.from_ndarray(
            frame,
            format="bgr24"
        )

        output = camera.recv(video_frame)

        stats = camera.get_stats()

        if stats["error"]:

            raise RuntimeError(stats["error"])

        annotated = output.to_ndarray(
            format="bgr24"
        )

        hands = stats["hands"]

        return {
            "module": "Gesture Recognition",
            "hands": hands,
            "combined": stats["combined"],
            "total_hands": len(hands),
            "total_fingers": sum(
                hand["fingers"]
                for hand in hands
            ),
            "fps": stats["fps"],
            "history": stats["history"],
            "annotated_image": encode_image(
                annotated
            ),
            "device": "CPU",
            "processing_time": round(
                time.perf_counter() - start,
                3
            )
        }


@router.post("/frame")
async def analyze_frame(
    file: UploadFile = File(...),
    swap: bool = Form(False),
    voice: bool = Form(False),
    rate: int = Form(165, ge=80, le=250),
    volume: float = Form(1.0, ge=0, le=1)
):

    try:

        data = await file.read(
            15 * 1024 * 1024 + 1
        )

        if len(data) > 15 * 1024 * 1024:

            raise HTTPException(
                status_code=413,
                detail="Image is too large."
            )

        return await run_in_threadpool(
            process_frame,
            data,
            swap,
            voice,
            rate,
            volume
        )

    except HTTPException:

        raise

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        print("[GESTURE ERROR]", str(error))

        raise HTTPException(
            status_code=500,
            detail="Gesture processing failed."
        )

    finally:

        await file.close()


@router.get("/supported")
def supported_gestures():

    from voice_assistant import GESTURES

    return {
        "gestures": GESTURES,
        "total": len(GESTURES)
    }


@router.get("/history")
def gesture_history():

    with GESTURE_LOCK:

        if processor is None:

            return {"history": []}

        return {
            "history": processor.get_stats()["history"]
        }


@router.post("/save")
def save_gesture_history():

    with GESTURE_LOCK:

        if processor is None:

            raise HTTPException(
                status_code=400,
                detail="No gesture session available."
            )

        stats = processor.get_stats()

        if not stats["history"]:

            raise HTTPException(
                status_code=400,
                detail="No gesture events recorded."
            )

        result = {
            "hands": stats["hands"],
            "combined": stats["combined"],
            "history": stats["history"],
            "total_events": len(stats["history"])
        }

        history_id = save_analysis(
            module="Gesture Recognition",
            result=result,
            device="CPU"
        )

        return {
            "success": True,
            "history_id": history_id
        }


@router.delete("/history")
def clear_gesture_history():

    with GESTURE_LOCK:

        if processor is not None:

            processor.clear_history()

        return {
            "success": True,
            "message": "Gesture history cleared."
        }


@router.post("/reset")
def reset_gesture_session():

    global processor

    with GESTURE_LOCK:

        processor = None

    return {
        "success": True,
        "message": "Gesture session reset."
    }
