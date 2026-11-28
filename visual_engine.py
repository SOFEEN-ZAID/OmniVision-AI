
import gc
import time
import threading

from pathlib import Path

import torch

from PIL import Image, ImageOps

from transformers import (
    AutoProcessor,
    AutoModelForVision2Seq
)


# =========================
# MODEL CONFIGURATION
# =========================

MODEL_ID = "HuggingFaceTB/SmolVLM-500M-Instruct"

MODEL_DIRECTORY = (
    Path(__file__).parent
    / "models"
    / "visual_ai"
)

MODEL_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True
)

MODEL_LOCK = threading.RLock()

MODEL = None
PROCESSOR = None
ACTIVE_DEVICE = None


# =========================
# VISUAL PROMPTS
# =========================

VISUAL_PROMPTS = {

    "Describe Scene":
        "Describe this image clearly. Explain the visible "
        "objects, surroundings, colors and activities.",

    "List Objects":
        "List the main visible objects in this image.",

    "Explain Environment":
        "Describe the visible environment and surroundings.",

    "Identify Colors":
        "Describe the main colors and the objects "
        "associated with those colors.",

    "Describe Activities":
        "Describe the visible activities in this image "
        "without guessing anyone's identity or intentions.",

    "Count Visible Objects":
        "Estimate the number of clearly visible objects. "
        "Explain that the count may be approximate.",

    "Image Summary":
        "Summarize this image in two or three sentences.",

    "Read Visible Text":
        "Transcribe clearly readable text in the image. "
        "Do not invent unreadable text.",

    "Describe Food":
        "Describe any visible food and its appearance. "
        "Do not guess calories or nutritional values.",

    "Describe Technology":
        "Describe the visible electronic devices "
        "and technology in the image.",

    "Describe Nature":
        "Describe the visible natural environment, "
        "plants, animals and landscape.",

    "Detailed Analysis":
        "Provide a detailed factual description of "
        "the visible image contents. Mention uncertainty."
}


# =========================
# DEVICE MANAGEMENT
# =========================

def get_visual_device(preference="Auto"):

    if preference == "CPU":
        return "cpu"

    if torch.cuda.is_available():
        return "cuda"

    return "cpu"


def release_visual_model():

    global MODEL
    global PROCESSOR
    global ACTIVE_DEVICE

    with MODEL_LOCK:

        MODEL = None
        PROCESSOR = None
        ACTIVE_DEVICE = None

        gc.collect()

        if torch.cuda.is_available():
            torch.cuda.empty_cache()


# =========================
# LOAD LOCAL AI MODEL
# =========================

def load_visual_model(device="cpu"):

    global MODEL
    global PROCESSOR
    global ACTIVE_DEVICE

    with MODEL_LOCK:

        if (
            MODEL is not None
            and ACTIVE_DEVICE == device
        ):

            return MODEL, PROCESSOR

        release_visual_model()

        print(
            "[VISUAL AI] Loading model on:",
            device,
            flush=True
        )

        dtype = (
            torch.float16
            if device == "cuda"
            else torch.float32
        )

        processor = AutoProcessor.from_pretrained(
            MODEL_ID,
            cache_dir=str(MODEL_DIRECTORY),
            trust_remote_code=False
        )

        model = AutoModelForVision2Seq.from_pretrained(
            MODEL_ID,
            cache_dir=str(MODEL_DIRECTORY),
            torch_dtype=dtype,
            attn_implementation="eager",
            low_cpu_mem_usage=True,
            trust_remote_code=False
        )

        model = model.to(device)

        model.eval()

        MODEL = model
        PROCESSOR = processor
        ACTIVE_DEVICE = device

        print(
            "[VISUAL AI] Model loaded successfully.",
            flush=True
        )

        return MODEL, PROCESSOR


# =========================
# IMAGE PREPROCESSING
# =========================

def prepare_image(image):

    if not isinstance(image, Image.Image):
        raise TypeError("A PIL image is required.")

    image = ImageOps.exif_transpose(
        image
    ).convert("RGB")

    # Reduce memory usage on a 4 GB GPU.
    image.thumbnail(
        (768, 768),
        Image.Resampling.LANCZOS
    )

    return image


# =========================
# GENERATE AI ANSWER
# =========================

def generate_answer(
    image,
    question,
    device,
    max_tokens=128
):

    model, processor = load_visual_model(
        device
    )

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image"},
                {
                    "type": "text",
                    "text": (
                        question
                        + "\nAnswer using visible evidence. "
                        "If uncertain, say so."
                    )
                }
            ]
        }
    ]

    prompt = processor.apply_chat_template(
        messages,
        add_generation_prompt=True
    )

    inputs = processor(
        text=prompt,
        images=[image],
        return_tensors="pt"
    )

    inputs = {
        key: value.to(device)
        for key, value in inputs.items()
    }

    if (
        device == "cuda"
        and "pixel_values" in inputs
    ):

        inputs["pixel_values"] = (
            inputs["pixel_values"].to(
                torch.float16
            )
        )

    input_length = inputs[
        "input_ids"
    ].shape[1]

    with torch.inference_mode():

        generated_ids = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            do_sample=False,
            use_cache=True
        )

    answer_ids = generated_ids[
        :, input_length:
    ]

    answer = processor.batch_decode(
        answer_ids,
        skip_special_tokens=True
    )[0].strip()

    return (
        answer
        or "The model could not generate an answer."
    )


# =========================
# MAIN VISUAL AI FUNCTION
# =========================

def analyze_image(
    image,
    question,
    device_preference="Auto",
    max_tokens=128
):

    question = str(question).strip()[:1000]

    if not question:
        raise ValueError(
            "Please enter a visual question."
        )

    image = prepare_image(image)

    max_tokens = max(
        32,
        min(256, int(max_tokens))
    )

    device = get_visual_device(
        device_preference
    )

    start = time.perf_counter()

    fallback = False

    with MODEL_LOCK:

        try:

            answer = generate_answer(
                image,
                question,
                device,
                max_tokens
            )

        except RuntimeError as error:

            if device != "cuda":
                raise

            print(
                "[VISUAL AI] GPU inference failed:",
                str(error),
                flush=True
            )

            fallback = True

        if fallback:

            release_visual_model()

            device = "cpu"

            print(
                "[VISUAL AI] Switching to CPU.",
                flush=True
            )

            answer = generate_answer(
                image,
                question,
                device,
                max_tokens
            )

    elapsed = round(
        time.perf_counter() - start,
        2
    )

    return {
        "question": question,
        "answer": answer,
        "model": MODEL_ID,
        "device": device.upper(),
        "processing_time": elapsed,
        "image_width": image.width,
        "image_height": image.height,
        "cpu_fallback": fallback
    }


# =========================
# MODEL INFORMATION
# =========================

def get_visual_status():

    return {
        "model": MODEL_ID,
        "loaded": MODEL is not None,
        "active_device": ACTIVE_DEVICE,
        "cuda_available": (
            torch.cuda.is_available()
        ),
        "gpu_name": (
            torch.cuda.get_device_name(0)
            if torch.cuda.is_available()
            else "Not available"
        )
    }


# =========================
# MODEL TEST
# =========================

if __name__ == "__main__":

    from PIL import ImageDraw

    print("Testing OmniVision Visual AI...")

    print(
        "CUDA available:",
        torch.cuda.is_available()
    )

    image = Image.new(
        "RGB",
        (512, 512),
        "white"
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (60, 80, 220, 300),
        fill="blue"
    )

    draw.ellipse(
        (280, 120, 450, 290),
        fill="red"
    )

    result = analyze_image(
        image,
        "Describe the shapes and colors in this image.",
        device_preference="Auto",
        max_tokens=100
    )

    print("\nAI Answer:")

    print(result["answer"])

    print(
        "\nDevice:",
        result["device"]
    )

    print(
        "Processing time:",
        result["processing_time"],
        "seconds"
    )

    print("\nVisual AI test completed.")
