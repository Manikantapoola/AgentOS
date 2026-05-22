"""Copilot API — chat endpoint for the Copilot Agent."""
from fastapi import APIRouter, HTTPException
from loguru import logger
from datetime import datetime

from app.models.schemas import CopilotRequest, CopilotResponse
from app.api.upload import get_orchestrator

router = APIRouter()


@router.post("/copilot/chat", response_model=CopilotResponse)
async def copilot_chat(request: CopilotRequest):
    """
    Send a question to the Copilot Agent.
    Only available after workflow completes (status == 'complete').
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    logger.info(f"Copilot question for session {request.session_id}: {request.message[:80]}")

    orchestrator = get_orchestrator()
    response_text = await orchestrator.ask_copilot(request.session_id, request.message)

    return CopilotResponse(
        response=response_text,
        session_id=request.session_id,
        timestamp=datetime.utcnow().isoformat() + "Z",
    )
