
import base64
import io
import time
import threading
import platform

import cv2
import torch
import psutil
import numpy as np

from PIL import Image, ImageOps

from api_database import save_analysis


AI_LOCK = threading.RLock()

MAX_IMAGE_SIZE = 15 * 1024 * 1024

MAX_AUDIO_SIZE = 20 * 1024 * 1024


# =====================================
# IMAGE PROCESSING
# =====================================

def decode_image(image_bytes):

    if not image_bytes:

        raise ValueError("No image provided.")

    if len(image_bytes) > MAX_IMAGE_SIZE:

        raise ValueError("Maximum image size is 15 MB.")

    try:

        image = Image.open(
            io.BytesIO(image_bytes)
        )

        if image.width * image.height > 40000000:

            raise ValueError("Image resolution is too large.")

        image = ImageOps.exif_transpose(
            image
        ).convert("RGB")

        image.thumbnail((1920, 1920))

        return image

    except Exception as error:

        raise ValueError(
            f"Invalid image: {error}"
        )


def encode_image(image):

    success, buffer = cv2.imencode(
        ".jpg",
        image
    )

    if not success:

        raise RuntimeError("Image encoding failed.")

    encoded = base64.b64encode(
        buffer.tobytes()
    ).decode("utf-8")

    return "data:image/jpeg;base64," + encoded


def processing_device():

    return (
        "CUDA"
        if torch.cuda.is_available()
        else "CPU"
    )


def store_result(
    module,
    result,
    question="",
    enabled=False
):

    if not enabled:

        return None

    # Do not store raw images or audio.

    clean_result = {
        key: value
        for key, value in result.items()
        if key != "annotated_image"
    }

    return save_analysis(
        module=module,
        result=clean_result,
        question=question,
        device=result.get("device", "CPU"),
        processing_time=result.get(
            "processing_time", 0
        )
    )


# =====================================
# OBJECT DETECTION
# =====================================

def run_object_detection(
    image_bytes,
    confidence=0.45,
    save=False
):

    from object_detector import detect_objects

    image = decode_image(image_bytes)

    frame = cv2.cvtColor(
        np.array(image),
        cv2.COLOR_RGB2BGR
    )

    start = time.perf_counter()

    with AI_LOCK:

        annotated, detections = detect_objects(
            frame,
            confidence
        )

    result = {
        "module": "Object Detection",
        "detections": detections,
        "total_objects": len(detections),
        "annotated_image": encode_image(annotated),
        "device": processing_device(),
        "processing_time": round(
            time.perf_counter() - start, 2
        )
    }

    result["history_id"] = store_result(
        "Object Detection",
        result,
        enabled=save
    )

    return result


# =====================================
# DOCUMENT OCR
# =====================================

def run_document_ocr(
    image_bytes,
    confidence=0.30,
    save=False
):

    from ocr_engine import extract_text

    image = decode_image(image_bytes)

    frame = cv2.cvtColor(
        np.array(image),
        cv2.COLOR_RGB2BGR
    )

    start = time.perf_counter()

    with AI_LOCK:

        annotated, text, records = extract_text(
            frame,
            confidence
        )

    result = {
        "module": "Document OCR",
        "text": text,
        "records": records,
        "word_count": len(text.split()),
        "character_count": len(text),
        "line_count": len(text.splitlines()),
        "annotated_image": encode_image(annotated),
        "device": processing_device(),
        "processing_time": round(
            time.perf_counter() - start, 2
        )
    }

    result["history_id"] = store_result(
        "Document OCR",
        result,
        enabled=save
    )

    return result


# =====================================
# SPEECH RECOGNITION
# =====================================

def run_transcription(
    audio_bytes,
    language=None,
    save=False
):

    from voice_engine import transcribe_audio

    if not audio_bytes:

        raise ValueError("No audio provided.")

    if len(audio_bytes) > MAX_AUDIO_SIZE:

        raise ValueError("Maximum audio size is 20 MB.")

    result = transcribe_audio(
        audio_bytes,
        language=language
    )

    result["module"] = "Speech Recognition"

    result["device"] = "CPU"

    result["history_id"] = store_result(
        "Speech Recognition",
        result,
        enabled=save
    )

    return result


# =====================================
# VOICE COMMANDS
# =====================================

def run_voice_command(
    command,
    context=None,
    save=False
):

    from voice_assistant import process_command

    command = command.strip()

    if not command:

        raise ValueError("Enter a voice command.")

    start = time.perf_counter()

    result = process_command(
        command,
        context or {}
    )

    result["command"] = command

    result["module"] = "Voice Assistant"

    result["device"] = "CPU"

    result["processing_time"] = round(
        time.perf_counter() - start, 4
    )

    result["history_id"] = store_result(
        "Voice Assistant",
        result,
        question=command,
        enabled=save
    )

    return result


# =====================================
# TEXT TO SPEECH
# =====================================

def run_text_to_speech(
    text,
    rate=165,
    volume=1.0
):

    from voice_engine import announce

    text = text.strip()

    if not text:

        raise ValueError("No text provided.")

    queued = announce(
        text[:2000],
        rate=rate,
        volume=volume,
        cooldown=0
    )

    return {
        "success": queued,
        "message": (
            "Speech queued successfully."
            if queued
            else "Speech queue is busy."
        )
    }


def stop_pending_speech():

    from voice_engine import clear_announcements

    clear_announcements()

    return {
        "success": True,
        "message": "Pending speech cleared."
    }


# =====================================
# MULTIMODAL VISUAL AI
# =====================================

def run_visual_ai(
    image_bytes,
    question,
    device="Auto",
    max_tokens=128,
    save=False
):

    from visual_engine import analyze_image

    image = decode_image(image_bytes)

    question = question.strip()

    if not question:

        raise ValueError("Enter a visual question.")

    with AI_LOCK:

        result = analyze_image(
            image,
            question,
            device_preference=device,
            max_tokens=max_tokens
        )

    result["module"] = "Visual AI"

    result["history_id"] = store_result(
        "Visual AI",
        result,
        question=question,
        enabled=save
    )

    return result


def visual_model_status():

    from visual_engine import get_visual_status

    return get_visual_status()


def release_visual_memory():

    from visual_engine import release_visual_model

    with AI_LOCK:

        release_visual_model()

    return {
        "success": True,
        "message": "Visual model memory released."
    }


def get_visual_prompts():

    from visual_engine import VISUAL_PROMPTS

    return VISUAL_PROMPTS


# =====================================
# SYSTEM MONITORING
# =====================================

def get_system_information():

    memory = psutil.virtual_memory()

    gpu_available = torch.cuda.is_available()

    result = {
        "application": "OmniVision AI",
        "version": "5.0",
        "operating_system": platform.system(),
        "python_version": platform.python_version(),
        "pytorch_version": str(torch.__version__),
        "opencv_version": cv2.__version__,
        "cpu_usage": psutil.cpu_percent(interval=0.1),
        "cpu_cores": psutil.cpu_count(),
        "ram_total_gb": round(
            memory.total / 1024**3, 2
        ),
        "ram_used_gb": round(
            memory.used / 1024**3, 2
        ),
        "ram_usage": memory.percent,
        "cuda_available": gpu_available,
        "cuda_version": torch.version.cuda,
        "device": processing_device(),
        "gpu_name": "Not available",
        "gpu_total_gb": 0,
        "gpu_used_gb": 0,
        "gpu_usage": 0
    }

    if gpu_available:

        free, total = torch.cuda.mem_get_info(0)

        used = total - free

        result["gpu_name"] = (
            torch.cuda.get_device_name(0)
        )

        result["gpu_total_gb"] = round(
            total / 1024**3, 2
        )

        result["gpu_used_gb"] = round(
            used / 1024**3, 2
        )

        result["gpu_usage"] = round(
            used / total * 100, 2
        )

    return result
