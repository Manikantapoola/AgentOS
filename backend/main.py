"""
AgentOS — FastAPI backend entry point.
Registers all API routes, WebSocket endpoint, and initializes the database.
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.config import CORS_ORIGINS
from app.database import init_db
from app.websocket.manager import ws_manager
from app.api.upload import router as upload_router
from app.api.workflow import router as workflow_router
from app.api.results import router as results_router
from app.api.copilot import router as copilot_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database tables on startup."""
    logger.info("AgentOS backend starting up...")
    await init_db()
    logger.info("Database initialized.")
    yield
    logger.info("AgentOS backend shutting down.")


app = FastAPI(
    title="AgentOS API",
    description="Autonomous AI Business Intelligence Operating System",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow configured origins plus all Vercel preview/prod URLs
_allow_origins = list(set(CORS_ORIGINS + [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]))
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(upload_router, prefix="/api", tags=["Upload"])
app.include_router(workflow_router, prefix="/api", tags=["Workflow"])
app.include_router(results_router, prefix="/api", tags=["Results"])
app.include_router(copilot_router, prefix="/api", tags=["Copilot"])


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "AgentOS API",
        "version": "1.0.0",
        "active_connections": ws_manager.connection_count,
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for live agent message streaming.
    Clients connect here to receive real-time updates from all agents.
    """
    await ws_manager.connect(websocket)
    logger.info(f"New WebSocket connection. Total: {ws_manager.connection_count}")
    try:
        while True:
            # Keep connection alive — the server pushes data, client just listens
            data = await websocket.receive_text()
            # Echo back any ping messages
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)
        logger.info(f"WebSocket disconnected. Total: {ws_manager.connection_count}")
    except Exception as e:
        logger.warning(f"WebSocket error: {e}")
        await ws_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
