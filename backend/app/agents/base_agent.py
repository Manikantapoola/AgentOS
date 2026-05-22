"""BaseAgent class that all 12 specialized agents inherit from."""
import time
import asyncio
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from datetime import datetime
from loguru import logger
import anthropic

from app.config import ANTHROPIC_API_KEY, CLAUDE_MODEL
from app.websocket.manager import ConnectionManager


class BaseAgent(ABC):
    """
    Abstract base class for all AgentOS agents.
    Provides WebSocket broadcasting, Claude API access, and structured logging.
    """

    def __init__(self, name: str, agent_id: str, ws_manager: ConnectionManager):
        self.name = name
        self.agent_id = agent_id
        self.ws_manager = ws_manager
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        self.model = CLAUDE_MODEL
        self._start_time: Optional[float] = None
        logger.info(f"Agent initialized: {self.name} ({self.agent_id})")

    def _elapsed_ms(self) -> int:
        """Return milliseconds since agent task started."""
        if self._start_time is None:
            return 0
        return int((time.time() - self._start_time) * 1000)

    async def broadcast(
        self,
        message_type: str,
        content: str,
        task_id: str = "",
        data: Optional[Dict] = None,
    ):
        """Send a structured WebSocket message to all connected clients."""
        await self.ws_manager.broadcast_agent_message(
            agent_id=self.agent_id,
            agent_name=self.name,
            message_type=message_type,
            content=content,
            task_id=task_id,
            duration_ms=self._elapsed_ms(),
            data=data,
        )

    async def think(self, delay: float = 0.5):
        """Small async pause to let the UI render the thinking state."""
        await asyncio.sleep(delay)

    async def call_claude(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
        """
        Call the Anthropic Claude API synchronously in an executor thread
        so it doesn't block the event loop.
        Returns the raw text response.
        """
        loop = asyncio.get_event_loop()

        def _call():
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            return message.content[0].text

        try:
            result = await loop.run_in_executor(None, _call)
            return result
        except Exception as e:
            logger.error(f"Claude API call failed in {self.name}: {e}")
            raise

    @abstractmethod
    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's primary task.
        Receives shared workflow state dict, returns updated state dict.
        """
        raise NotImplementedError
