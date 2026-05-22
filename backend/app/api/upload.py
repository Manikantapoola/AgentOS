"""Upload API — accepts Excel/CSV files and triggers the agent workflow."""
import uuid
import asyncio
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from loguru import logger

from app.config import UPLOAD_DIR, MAX_FILE_SIZE_MB
from app.database import AsyncSessionLocal, Session as DBSession
from app.models.schemas import UploadResponse
from app.websocket.manager import ws_manager

router = APIRouter()

# Lazy import to avoid circular refs
_orchestrator = None


def get_orchestrator():
    """Get or create the singleton orchestrator."""
    global _orchestrator
    if _orchestrator is None:
        from app.workflows.orchestrator import WorkflowOrchestrator
        _orchestrator = WorkflowOrchestrator(ws_manager)
    return _orchestrator


@router.post("/upload", response_model=UploadResponse)
async def upload_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    Accept an uploaded Excel (.xlsx) or CSV (.csv) file.
    Creates a session in the database and kicks off the agent workflow in the background.
    """
    # Validate file type
    if not file.filename or not (file.filename.endswith(".xlsx") or file.filename.endswith(".csv")):
        raise HTTPException(status_code=400, detail="Only .xlsx and .csv files are supported.")

    # Read file content and check size
    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(status_code=413, detail=f"File exceeds {MAX_FILE_SIZE_MB}MB limit.")

    # Generate session ID and save file
    session_id = str(uuid.uuid4())
    safe_name = f"{session_id}_{file.filename}"
    file_path = Path(UPLOAD_DIR) / safe_name

    with open(file_path, "wb") as f:
        f.write(contents)

    logger.info(f"File uploaded: {file.filename} ({size_mb:.2f}MB) → session {session_id}")

    # Detect row/col count for quick response
    row_count = 0
    col_count = 0
    try:
        import pandas as pd
        if file.filename.endswith(".csv"):
            df_preview = pd.read_csv(file_path, nrows=5)
        else:
            df_preview = pd.read_excel(file_path, engine="openpyxl", nrows=5)
        col_count = len(df_preview.columns)
        # Full row count
        if file.filename.endswith(".csv"):
            df_full = pd.read_csv(file_path)
        else:
            df_full = pd.read_excel(file_path, engine="openpyxl")
        row_count = len(df_full)
    except Exception as e:
        logger.warning(f"Preview count failed: {e}")

    # Persist session to DB
    try:
        async with AsyncSessionLocal() as db:
            session = DBSession(
                id=session_id,
                filename=file.filename,
                status="running",
                row_count=row_count,
                column_count=col_count,
            )
            db.add(session)
            await db.commit()
    except Exception as e:
        logger.error(f"Failed to save session to DB: {e}")

    # Kick off background workflow
    orchestrator = get_orchestrator()
    background_tasks.add_task(orchestrator.run, session_id, str(file_path))

    return UploadResponse(
        session_id=session_id,
        filename=file.filename,
        rows=row_count,
        columns=col_count,
        message=f"File uploaded successfully. Workflow started with {row_count:,} rows.",
    )
