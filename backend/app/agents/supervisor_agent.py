"""Supervisor Agent — orchestrates all other agents and broadcasts workflow control messages."""
import time
from typing import Any, Dict
from loguru import logger
from app.agents.base_agent import BaseAgent


class SupervisorAgent(BaseAgent):
    """
    Boss agent that controls the overall workflow.
    Delegates tasks to specialized agents and monitors progress.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Supervisor Agent",
            agent_id="supervisor_agent",
            ws_manager=ws_manager,
        )

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze the uploaded file and broadcast the workflow plan to all agents."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Starting workflow for session {session_id}")

        state["current_agent"] = self.agent_id
        state["status"] = "running"

        await self.broadcast(
            "TASK_START",
            "AgentOS activated. Analyzing uploaded file and initializing the analytics pipeline.",
            task_id="task_001",
        )
        await self.think(0.8)

        filename = state.get("file_path", "").split("/")[-1].split("\\")[-1]
        await self.broadcast(
            "DELEGATION",
            f"File '{filename}' received. Delegating schema detection to Data Collector Agent. "
            "12 specialized agents standing by.",
            task_id="task_001",
            data={"workflow_plan": [
                "Data Collector", "Data Cleaning", "SQL Analysis",
                "Statistical Analysis", "Forecasting", "Insight Generation",
                "Visualization", "Recommendations", "Executive Summary", "Validation"
            ]},
        )
        await self.think(0.5)

        await self.ws_manager.broadcast_workflow_status(
            session_id=session_id,
            status="running",
            progress=5,
            current_agent="data_collector_agent",
        )

        logger.info(f"[{self.name}] Workflow plan broadcast complete. Duration: {self._elapsed_ms()}ms")
        state["messages"].append({
            "agent": self.name,
            "type": "DELEGATION",
            "content": "Workflow initialized, delegating to Data Collector Agent.",
        })
        return state

    async def finalize(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Called after all agents complete — broadcasts DONE and unlocks Copilot."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Finalizing workflow for session {session_id}")

        await self.broadcast(
            "COMPLETE",
            "All 12 agents have completed their tasks. Dashboard is live. "
            "Copilot Agent is now available — ask me anything about your data.",
            task_id="task_012",
            data={"copilot_enabled": True},
        )
        await self.ws_manager.broadcast_workflow_status(
            session_id=session_id,
            status="complete",
            progress=100,
            current_agent="copilot_agent",
        )

        state["status"] = "complete"
        state["current_agent"] = "copilot_agent"
        return state
