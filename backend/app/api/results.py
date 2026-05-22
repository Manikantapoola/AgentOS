"""Results API — returns full dashboard data for a completed session."""
from fastapi import APIRouter, HTTPException
from loguru import logger

from app.workflows.orchestrator import get_state
from app.models.schemas import FullResultsResponse

router = APIRouter()


@router.get("/results/{session_id}", response_model=FullResultsResponse)
async def get_results(session_id: str):
    """Return complete analysis results for a session."""
    state = get_state(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found.")

    if state.get("status") not in ("complete", "running"):
        raise HTTPException(status_code=202, detail="Analysis still in progress.")

    return FullResultsResponse(
        session_id=session_id,
        kpis=state.get("kpis", {}),
        forecast=state.get("forecast", {}),
        insights=state.get("insights", []),
        recommendations=state.get("recommendations", []),
        charts=state.get("charts", []),
        executive_report=state.get("executive_report", {}),
        status=state.get("status", "running"),
    )
