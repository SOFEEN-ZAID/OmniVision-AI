
import os
import av
import cv2
import time
import uuid
import threading
import numpy as np

from fastapi import APIRouter, UploadFile, File, Form, Header
from fastapi import HTTPException
from fastapi.concurrency import run_in_threadpool

from gesture_camera import GestureCameraProcessor
from api_services import decode_image, encode_image
from api_database import save_analysis

router = APIRouter(prefix="/api/gestures")

DEMO_MODE = os.getenv("OMNIVISION_DEMO", "0") == "1"

GESTURE_LOCK = threading.RLock()

processor = None
current_swap = False

guest_sessions = {}

SESSION_TIMEOUT = 120
MAX_GUEST_SESSIONS = 2


def validate_session(session_id):

    try:
        return str(uuid.UUID(session_id))
    except (ValueError, TypeError, AttributeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid gesture session."
        )


def cleanup_sessions():

    now = time.monotonic()

    for key in list(guest_sessions):
        if now - guest_sessions[key]["last_seen"] > SESSION_TIMEOUT:
            del guest_sessions[key]


def get_guest_processor(session_id, swap=False):

    session_id = validate_session(session_id)

    cleanup_sessions()

    session = guest_sessions.get(session_id)

    if session is None:

        if len(guest_sessions) >= MAX_GUEST_SESSIONS:
            raise HTTPException(
                status_code=429,
                detail="Guest session limit reached."
            )

        session = {
            "processor": GestureCameraProcessor(
                swap_handedness=swap,
                voice_enabled=False
            ),
            "swap": swap,
            "last_seen": time.monotonic()
        }

        guest_sessions[session_id] = session

    elif session["swap"] != swap:

        session["processor"] = GestureCameraProcessor(
            swap_handedness=swap,
            voice_enabled=False
        )

        session["swap"] = swap

    session["last_seen"] = time.monotonic()

    return session["processor"]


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
    data, swap, voice, rate, volume, session_id=None
):

    image = decode_image(data)

    frame = cv2.cvtColor(
        np.array(image),
        cv2.COLOR_RGB2BGR
    )

    frame = cv2.resize(frame, (640, 480))

    start = time.perf_counter()

    with GESTURE_LOCK:

        if DEMO_MODE:
            camera = get_guest_processor(session_id, swap)
        else:
            camera = get_processor(swap)

        camera.set_voice_enabled(
            False if DEMO_MODE else voice,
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

        if DEMO_MODE:
            key = validate_session(session_id)
            guest_sessions[key]["last_seen"] = time.monotonic()

        return {
            "module": "Gesture Recognition",
            "hands": hands,
            "combined": stats["combined"],
            "total_hands": len(hands),
            "total_fingers": sum(
                hand["fingers"] for hand in hands
            ),
            "fps": stats["fps"],
            "history": [] if DEMO_MODE else stats["history"],
            "annotated_image": encode_image(annotated),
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
    volume: float = Form(1.0, ge=0, le=1),
    session_id: str = Header(
        default=None,
        alias="X-Gesture-Session"
    )
):

    try:

        if DEMO_MODE:
            session_id = validate_session(session_id)

        data = await file.read(
            15 * 1024 * 1024 + 1
        )

        if not data:
            raise HTTPException(
                status_code=400,
                detail="Image is empty."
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
            volume,
            session_id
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

    if DEMO_MODE:
        return {"history": []}

    with GESTURE_LOCK:

        if processor is None:
            return {"history": []}

        return {
            "history": processor.get_stats()["history"]
        }


@router.post("/save")
def save_gesture_history():

    if DEMO_MODE:
        raise HTTPException(
            status_code=403,
            detail="Permanent storage is disabled in guest mode."
        )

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

    if DEMO_MODE:
        raise HTTPException(
            status_code=403,
            detail="Disabled in guest demo mode."
        )

    with GESTURE_LOCK:

        if processor is not None:
            processor.clear_history()

        return {
            "success": True,
            "message": "Gesture history cleared."
        }


@router.post("/reset")
def reset_gesture_session(
    session_id: str = Header(
        default=None,
        alias="X-Gesture-Session"
    )
):

    global processor

    with GESTURE_LOCK:

        if DEMO_MODE:

            session_id = validate_session(session_id)

            cleanup_sessions()

            guest_sessions.pop(session_id, None)

        else:
            processor = None

    return {
        "success": True,
        "message": "Gesture session reset."
    }
