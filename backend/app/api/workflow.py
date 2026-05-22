"""Workflow API — status and progress endpoints."""
from fastapi import APIRouter, HTTPException
from loguru import logger

from app.workflows.orchestrator import get_state
from app.models.schemas import WorkflowStatusResponse

router = APIRouter()


@router.get("/workflow/status/{session_id}", response_model=WorkflowStatusResponse)
async def get_workflow_status(session_id: str):
    """Return current workflow status for a session."""
    state = get_state(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found.")

    # Map status to progress %
    progress_map = {
        "idle": 0,
        "running": 50,
        "complete": 100,
        "error": 0,
    }

    return WorkflowStatusResponse(
        session_id=session_id,
        status=state.get("status", "idle"),
        current_agent=state.get("current_agent", "none"),
        progress=progress_map.get(state.get("status", "idle"), 0),
        messages=state.get("messages", []),
    )
