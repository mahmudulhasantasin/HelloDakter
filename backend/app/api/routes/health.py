from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.ai.tts import is_tts_available
from app.core.config import get_settings
from app.db.database import get_db

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    return {
        "status": "ok" if db_ok else "degraded",
        "service": settings.app_name,
        "environment": settings.app_env,
        "database_ok": db_ok,
        "ai_providers": {
            "gemini_configured": bool(settings.gemini_api_key),
            "gemini_model": settings.gemini_model,
            "groq_configured": bool(settings.groq_api_key),
            "groq_model": settings.groq_model,
        },
        "tts": {
            "piper_bn_available": is_tts_available(),
        },
        "channels": {
            "cellular_bridge_ready": True,
            "web_call_ready": True,
            "whatsapp_webhook_configured": bool(settings.whatsapp_verify_token),
            "whatsapp_outbound_configured": bool(settings.whatsapp_access_token and settings.whatsapp_phone_number_id),
        },
    }
