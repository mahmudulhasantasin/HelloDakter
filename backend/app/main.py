from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, consultations, health, whatsapp
from app.core.config import get_settings
from app.core.logging import logger
from app.db.database import init_db
from app.services.ws_manager import ops_ws_manager


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    logger.info("HelloDakter API initialized and database ready")
    yield


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "HelloDakter (ShasthoBondhu AI) — Multilingual AI Healthcare Triage & Guidance Assistant API. "
        "NOT a doctor; provides safety-first triage across Cellular, Web, and official WhatsApp Cloud API channels."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(consultations.router)
app.include_router(whatsapp.router)


@app.get("/")
def root():
    return {
        "service": settings.app_name,
        "docs": "/docs",
        "health": "/api/health",
        "notice": "AI Healthcare Triage Assistant — not a licensed doctor. Emergency: 999 / 16263.",
    }


@app.websocket("/ws/ops")
async def websocket_ops(websocket: WebSocket):
    await ops_ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text('{"event":"pong"}')
    except WebSocketDisconnect:
        ops_ws_manager.disconnect(websocket)
    except Exception:
        ops_ws_manager.disconnect(websocket)
