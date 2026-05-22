"""WebSocket connection manager for broadcasting agent messages to all connected clients."""
import json
import asyncio
from typing import Dict, List
from fastapi import WebSocket
from loguru import logger
from datetime import datetime


class ConnectionManager:
    """Manages active WebSocket connections and message broadcasting."""

    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        async with self._lock:
            self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

    async def disconnect(self, websocket: WebSocket):
        """Remove a disconnected WebSocket connection."""
        async with self._lock:
            if websocket in self.active_connections:
                self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def broadcast(self, message: Dict):
        """Broadcast a message to all connected clients, removing stale connections."""
        if not self.active_connections:
            return

        message_str = json.dumps(message, default=str)
        disconnected = []

        async with self._lock:
            connections_snapshot = list(self.active_connections)

        for connection in connections_snapshot:
            try:
                await connection.send_text(message_str)
            except Exception as e:
                logger.warning(f"Failed to send to WebSocket client: {e}")
                disconnected.append(connection)

        if disconnected:
            async with self._lock:
                for conn in disconnected:
                    if conn in self.active_connections:
                        self.active_connections.remove(conn)

    async def broadcast_agent_message(
        self,
        agent_id: str,
        agent_name: str,
        message_type: str,
        content: str,
        task_id: str = "",
        duration_ms: int = 0,
        data: Dict = None,
    ):
        """Convenience method to broadcast a structured agent message."""
        message = {
            "type": "agent_message",
            "agent_id": agent_id,
            "agent_name": agent_name,
            "message_type": message_type,
            "content": content,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "task_id": task_id,
            "duration_ms": duration_ms,
            "data": data or {},
        }
        await self.broadcast(message)

    async def broadcast_workflow_status(self, session_id: str, status: str, progress: int, current_agent: str):
        """Broadcast overall workflow progress update."""
        message = {
            "type": "workflow_status",
            "session_id": session_id,
            "status": status,
            "progress": progress,
            "current_agent": current_agent,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        await self.broadcast(message)

    async def broadcast_kpi_update(self, session_id: str, kpis: Dict):
        """Broadcast live KPI data update to the dashboard."""
        message = {
            "type": "kpi_update",
            "session_id": session_id,
            "kpis": kpis,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        await self.broadcast(message)

    async def broadcast_chart_update(self, session_id: str, chart: Dict):
        """Broadcast a single chart config as it becomes available."""
        message = {
            "type": "chart_update",
            "session_id": session_id,
            "chart": chart,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        await self.broadcast(message)

    @property
    def connection_count(self) -> int:
        return len(self.active_connections)


# Singleton instance shared across the application
ws_manager = ConnectionManager()
