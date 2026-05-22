"""
LangGraph-style orchestrator that runs all 12 agents in sequence.
Manages the shared workflow state and persists results to SQLite.
"""
import json
import asyncio
from typing import Any, Dict, Optional
from loguru import logger
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.supervisor_agent import SupervisorAgent
from app.agents.data_collector_agent import DataCollectorAgent
from app.agents.data_cleaning_agent import DataCleaningAgent
from app.agents.sql_agent import SQLAgent
from app.agents.statistical_agent import StatisticalAgent
from app.agents.forecasting_agent import ForecastingAgent
from app.agents.insight_agent import InsightAgent
from app.agents.visualization_agent import VisualizationAgent
from app.agents.recommendation_agent import RecommendationAgent
from app.agents.executive_agent import ExecutiveAgent
from app.agents.validation_agent import ValidationAgent
from app.agents.copilot_agent import CopilotAgent
from app.websocket.manager import ConnectionManager
from app.database import AsyncSessionLocal, AgentMessage, Result, Session as DBSession
from sqlalchemy import select


# In-memory registry: session_id -> workflow state (for Copilot access)
_active_states: Dict[str, Dict] = {}


def get_state(session_id: str) -> Optional[Dict]:
    """Retrieve workflow state by session ID."""
    return _active_states.get(session_id)


def set_state(session_id: str, state: Dict):
    """Store workflow state for a session."""
    _active_states[session_id] = state


class WorkflowOrchestrator:
    """
    Runs the 12-agent pipeline in order, passing shared state between agents.
    Each agent receives and returns the full state dict.
    """

    def __init__(self, ws_manager: ConnectionManager):
        self.ws_manager = ws_manager
        self.supervisor = SupervisorAgent(ws_manager)
        self.data_collector = DataCollectorAgent(ws_manager)
        self.data_cleaner = DataCleaningAgent(ws_manager)
        self.sql_agent = SQLAgent(ws_manager)
        self.statistical = StatisticalAgent(ws_manager)
        self.forecaster = ForecastingAgent(ws_manager)
        self.insight = InsightAgent(ws_manager)
        self.visualization = VisualizationAgent(ws_manager)
        self.recommender = RecommendationAgent(ws_manager)
        self.executive = ExecutiveAgent(ws_manager)
        self.validator = ValidationAgent(ws_manager)
        self.copilot = CopilotAgent(ws_manager)

    def _initial_state(self, session_id: str, file_path: str) -> Dict:
        return {
            "session_id": session_id,
            "file_path": file_path,
            "raw_df": None,
            "cleaned_df": None,
            "schema": {},
            "kpis": {},
            "forecast": {},
            "insights": [],
            "recommendations": [],
            "charts": [],
            "executive_report": {},
            "validation_result": {},
            "messages": [],
            "current_agent": "supervisor_agent",
            "status": "idle",
            "error": None,
        }

    async def _persist_message(self, session_id: str, message: Dict):
        """Save an agent message to the database."""
        try:
            async with AsyncSessionLocal() as db:
                msg = AgentMessage(
                    session_id=session_id,
                    agent_id=message.get("agent_id", ""),
                    agent_name=message.get("agent_name", ""),
                    message_type=message.get("message_type", ""),
                    content=message.get("content", ""),
                    timestamp=datetime.utcnow(),
                    duration_ms=message.get("duration_ms", 0),
                    data_json=json.dumps(message.get("data", {}), default=str),
                )
                db.add(msg)
                await db.commit()
        except Exception as e:
            logger.warning(f"Failed to persist agent message: {e}")

    async def _persist_results(self, session_id: str, state: Dict):
        """Save final results to the results table."""
        try:
            async with AsyncSessionLocal() as db:
                result = Result(
                    session_id=session_id,
                    kpis_json=json.dumps(state.get("kpis", {}), default=str),
                    forecast_json=json.dumps(state.get("forecast", {}), default=str),
                    insights_json=json.dumps(state.get("insights", []), default=str),
                    recommendations_json=json.dumps(state.get("recommendations", []), default=str),
                    charts_json=json.dumps(state.get("charts", []), default=str),
                    executive_report_json=json.dumps(state.get("executive_report", {}), default=str),
                    created_at=datetime.utcnow(),
                )
                db.add(result)
                await db.commit()
        except Exception as e:
            logger.warning(f"Failed to persist results: {e}")

    async def _update_session_status(self, session_id: str, status: str):
        """Update the session status in the DB."""
        try:
            async with AsyncSessionLocal() as db:
                result = await db.execute(select(DBSession).where(DBSession.id == session_id))
                session = result.scalar_one_or_none()
                if session:
                    session.status = status
                    await db.commit()
        except Exception as e:
            logger.warning(f"Failed to update session status: {e}")

    async def run(self, session_id: str, file_path: str):
        """
        Execute all 12 agents in sequence for the given session.
        Persists state to SQLite and broadcasts real-time updates via WebSocket.
        """
        logger.info(f"[Orchestrator] Starting workflow for session {session_id}")

        state = self._initial_state(session_id, file_path)
        set_state(session_id, state)

        await self._update_session_status(session_id, "running")

        # Ordered pipeline
        pipeline = [
            (self.supervisor, "run"),
            (self.data_collector, "run"),
            (self.data_cleaner, "run"),
            (self.sql_agent, "run"),
            (self.statistical, "run"),
            (self.forecaster, "run"),
            (self.insight, "run"),
            (self.visualization, "run"),
            (self.recommender, "run"),
            (self.executive, "run"),
            (self.validator, "run"),
        ]

        try:
            for agent, method in pipeline:
                logger.info(f"[Orchestrator] Running: {agent.name}")
                try:
                    state = await getattr(agent, method)(session_id, state)
                    set_state(session_id, state)
                    # Strip DataFrames before persisting (not JSON-serializable)
                    await asyncio.sleep(0)  # yield to event loop
                except Exception as e:
                    logger.error(f"[Orchestrator] Agent {agent.name} failed: {e}")
                    state["error"] = str(e)
                    # Continue workflow — don't abort on single agent failure

            # Supervisor finalizes
            state = await self.supervisor.finalize(session_id, state)
            set_state(session_id, state)

            # Persist results (strip non-serializable objects)
            clean_state = {k: v for k, v in state.items() if k not in ("raw_df", "cleaned_df")}
            await self._persist_results(session_id, clean_state)
            await self._update_session_status(session_id, "complete")

            logger.info(f"[Orchestrator] Workflow complete for session {session_id}")

        except Exception as e:
            logger.error(f"[Orchestrator] Fatal workflow error: {e}")
            state["status"] = "error"
            state["error"] = str(e)
            set_state(session_id, state)
            await self._update_session_status(session_id, "error")
            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="error",
                progress=0,
                current_agent="none",
            )

    async def ask_copilot(self, session_id: str, question: str) -> str:
        """Route a user question to the Copilot Agent with full state context."""
        state = get_state(session_id)
        if not state:
            return "No active session found. Please upload a file first."
        if state.get("status") != "complete":
            return "Analysis is still in progress. Please wait for all agents to complete."
        return await self.copilot.answer(question, state)
