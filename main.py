
import csv
import io
import json

from contextlib import asynccontextmanager
from typing import Literal

from fastapi import (
    FastAPI,
    File,
    Form,
    UploadFile,
    HTTPException,
    Query
)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.concurrency import run_in_threadpool

from pydantic import BaseModel, Field

from api_database import (
    initialize_database,
    get_history,
    get_analytics,
    delete_analysis,
    clear_history
)

from api_services import (
    run_object_detection,
    run_document_ocr,
    run_transcription,
    run_voice_command,
    run_text_to_speech,
    stop_pending_speech,
    run_visual_ai,
    visual_model_status,
    release_visual_memory,
    get_visual_prompts,
    get_system_information
)


# =====================================
# APPLICATION CONFIGURATION
# =====================================

@asynccontextmanager
async def lifespan(app):

    initialize_database()

    print("OmniVision AI Backend Started")

    yield


app = FastAPI(
    title="OmniVision AI API",
    description=(
        "Local multimodal AI platform with "
        "computer vision, OCR, speech recognition "
        "and visual question answering."
    ),
    version="5.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=[
        "GET", "POST", "DELETE"
    ],
    allow_headers=["*"]
)


# =====================================
# REQUEST MODELS
# =====================================

class VoiceCommandRequest(BaseModel):

    command: str = Field(
        min_length=1,
        max_length=1000
    )

    context: dict = Field(
        default_factory=dict
    )

    save: bool = False


class SpeechRequest(BaseModel):

    text: str = Field(
        min_length=1,
        max_length=2000
    )

    rate: int = Field(
        default=165,
        ge=80,
        le=250
    )

    volume: float = Field(
        default=1.0,
        ge=0,
        le=1
    )


# =====================================
# HELPER FUNCTIONS
# =====================================

async def read_upload(file, maximum_size):

    try:

        data = await file.read(
            maximum_size + 1
        )

        if len(data) > maximum_size:

            raise HTTPException(
                status_code=413,
                detail="Uploaded file is too large."
            )

        if not data:

            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        return data

    finally:

        await file.close()


async def execute_service(function, *args):

    try:

        return await run_in_threadpool(
            function,
            *args
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        print("[API ERROR]", repr(error))

        raise HTTPException(
            status_code=500,
            detail=(
                "AI processing failed. "
                "Check the backend terminal."
            )
        )


# =====================================
# HEALTH CHECK
# =====================================

@app.get("/")
def home():

    return {
        "status": "online",
        "application": "OmniVision AI",
        "version": "5.0.0",
        "message": "OmniVision AI API is running"
    }


@app.get("/api/health")
def health():

    return {
        "status": "healthy",
        "backend": "FastAPI",
        "database": "SQLite"
    }


# =====================================
# SYSTEM INFORMATION
# =====================================

@app.get("/api/system")
def system_information():

    return get_system_information()


# =====================================
# OBJECT DETECTION
# =====================================

@app.post("/api/detect")
async def detect(
    file: UploadFile = File(...),
    confidence: float = Form(
        0.45, ge=0.1, le=0.95
    ),
    save: bool = Form(False)
):

    data = await read_upload(
        file,
        15 * 1024 * 1024
    )

    return await execute_service(
        run_object_detection,
        data,
        confidence,
        save
    )


# =====================================
# DOCUMENT OCR
# =====================================

@app.post("/api/ocr")
async def document_ocr(
    file: UploadFile = File(...),
    confidence: float = Form(
        0.30, ge=0.1, le=0.95
    ),
    save: bool = Form(False)
):

    data = await read_upload(
        file,
        15 * 1024 * 1024
    )

    return await execute_service(
        run_document_ocr,
        data,
        confidence,
        save
    )


# =====================================
# SPEECH RECOGNITION
# =====================================

@app.post("/api/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    language: Literal[
        "auto", "en", "hi"
    ] = Form("auto"),
    save: bool = Form(False)
):

    data = await read_upload(
        file,
        20 * 1024 * 1024
    )

    selected_language = (
        None
        if language == "auto"
        else language
    )

    return await execute_service(
        run_transcription,
        data,
        selected_language,
        save
    )


# =====================================
# VOICE ASSISTANT
# =====================================

@app.post("/api/voice/command")
async def voice_command(
    request: VoiceCommandRequest
):

    return await execute_service(
        run_voice_command,
        request.command,
        request.context,
        request.save
    )


@app.get("/api/voice/commands")
def voice_commands():

    from voice_assistant import COMMAND_GROUPS

    return {
        "groups": COMMAND_GROUPS,
        "total": sum(
            len(commands)
            for commands in COMMAND_GROUPS.values()
        )
    }


@app.post("/api/voice/speak")
async def speak(request: SpeechRequest):

    return await execute_service(
        run_text_to_speech,
        request.text,
        request.rate,
        request.volume
    )


@app.post("/api/voice/stop")
def stop_speech():

    return stop_pending_speech()


# =====================================
# VISUAL AI
# =====================================

@app.post("/api/visual/analyze")
async def visual_analyze(
    file: UploadFile = File(...),
    question: str = Form(
        ..., min_length=1, max_length=1000
    ),
    device: Literal[
        "Auto", "CPU"
    ] = Form("Auto"),
    max_tokens: int = Form(
        128, ge=32, le=256
    ),
    save: bool = Form(False)
):

    data = await read_upload(
        file,
        15 * 1024 * 1024
    )

    return await execute_service(
        run_visual_ai,
        data,
        question,
        device,
        max_tokens,
        save
    )


@app.get("/api/visual/status")
def visual_status():

    return visual_model_status()


@app.get("/api/visual/prompts")
def visual_prompts():

    return get_visual_prompts()


@app.post("/api/visual/release")
async def release_model():

    return await execute_service(
        release_visual_memory
    )


# =====================================
# DATABASE HISTORY
# =====================================

@app.get("/api/history")
def history(
    module: str | None = None,
    limit: int = Query(
        200, ge=1, le=1000
    )
):

    return {
        "history": get_history(
            module,
            limit
        )
    }


@app.get("/api/analytics")
def analytics():

    return get_analytics()


@app.delete("/api/history/{analysis_id}")
def remove_analysis(analysis_id: int):

    deleted = delete_analysis(
        analysis_id
    )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Analysis not found."
        )

    return {
        "success": True,
        "message": "Analysis deleted."
    }


@app.delete("/api/history")
def remove_all_history(
    confirm: bool = Query(False)
):

    if not confirm:

        raise HTTPException(
            status_code=400,
            detail="Confirmation required."
        )

    clear_history()

    return {
        "success": True,
        "message": "Analysis history cleared."
    }


# =====================================
# REPORT EXPORT
# =====================================

def csv_safe(value):

    value = str(value)

    if value.lstrip().startswith(
        ("=", "+", "-", "@")
    ):

        return "'" + value

    return value


@app.get("/api/reports/csv")
def export_csv():

    records = get_history(limit=1000)

    output = io.StringIO()

    fields = [
        "id",
        "module",
        "question",
        "result",
        "device",
        "processing_time",
        "created_at"
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fields
    )

    writer.writeheader()

    for record in records:

        record["result"] = json.dumps(
            record["result"],
            ensure_ascii=False
        )

        writer.writerow({
            key: csv_safe(
                record.get(key, "")
            )
            for key in fields
        })

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            'attachment; filename="omnivision_history.csv"'
        }
    )


@app.get("/api/reports/json")
def export_json():

    records = get_history(limit=1000)

    return Response(
        content=json.dumps(
            records,
            indent=4,
            ensure_ascii=False
        ),
        media_type="application/json",
        headers={
            "Content-Disposition":
            'attachment; filename="omnivision_history.json"'
        }
    )


@app.get("/api/reports/txt/{analysis_id}")
def export_text(analysis_id: int):

    import sqlite3

    from api_database import DB_PATH

    with sqlite3.connect(DB_PATH) as conn:

        conn.row_factory = sqlite3.Row

        row = conn.execute(
            """
            SELECT *
            FROM analysis_history
            WHERE id = ?
            """,
            (analysis_id,)
        ).fetchone()

    if row is None:

        raise HTTPException(
            status_code=404,
            detail="Analysis not found."
        )

    record = dict(row)

    report = (
        "OMNIVISION AI REPORT\n"
        "============================\n\n"
        f"Module: {record['module']}\n"
        f"Question: {record['question']}\n"
        f"Device: {record['device']}\n"
        f"Processing Time: "
        f"{record['processing_time']} seconds\n"
        f"Date: {record['created_at']}\n\n"
        "RESULT\n"
        "----------------------------\n"
        + json.dumps(
            json.loads(record["result"]),
            indent=2,
            ensure_ascii=False
        )
        + "\n\nAI-generated results may be inaccurate."
    )

    return Response(
        content=report,
        media_type="text/plain",
        headers={
            "Content-Disposition":
            f'attachment; filename="report_{analysis_id}.txt"'
        }
    )

from api_gestures import router as gesture_router

app.include_router(gesture_router)

from api_advanced import router as advanced_router

app.include_router(advanced_router)


# ==========================================
# DAY 7 - PRODUCTION FRONTEND HOSTING
# ==========================================

from pathlib import Path
from fastapi.staticfiles import StaticFiles

FRONTEND_DIST = (
    Path(__file__).resolve().parent
    / "frontend"
    / "dist"
)

if (FRONTEND_DIST / "index.html").is_file():

    from auth_routes import router as auth_router

    app.include_router(auth_router)
    
    app.mount(
        "/",
        StaticFiles(
            directory=str(FRONTEND_DIST),
            html=True
        ),
        name="frontend"
    )

    print("Production frontend is ready.")

else:

    print("Frontend build not found.")
    print("Run npm run build inside frontend.")

# ==========================================
# DAY 7 - DEPLOYMENT SECURITY
# ==========================================

from deployment_security import DeploymentSecurityMiddleware

app.add_middleware(DeploymentSecurityMiddleware)