"""Official Meta WhatsApp Cloud API webhook endpoint (NO unofficial Baileys/OpenWA)."""

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.ai.orchestrator import run_triage_turn
from app.core.config import get_settings
from app.core.logging import logger, mask_phone
from app.db.database import get_db
from app.db.models import Conversation, Message
from app.services.consultation_service import (
    fetch_conversation_or_none,
    serialize_summary,
    upsert_consultation_record,
)
from app.services.ws_manager import ops_ws_manager

router = APIRouter(prefix="/api/webhooks", tags=["whatsapp"])


@router.get("/whatsapp")
def verify_whatsapp_webhook(
    hub_mode: str | None = Query(default=None, alias="hub.mode"),
    hub_verify_token: str | None = Query(default=None, alias="hub.verify_token"),
    hub_challenge: str | None = Query(default=None, alias="hub.challenge"),
):
    settings = get_settings()
    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token and hub_challenge:
        return PlainTextResponse(content=hub_challenge, status_code=status.HTTP_200_OK)
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Webhook verification failed")


@router.post("/whatsapp")
async def receive_whatsapp_event(request: Request, db: Session = Depends(get_db)):
    body = await request.json()
    processed = 0

    for entry in body.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            for msg in value.get("messages", []):
                if msg.get("type") != "text":
                    continue
                sender = str(msg.get("from") or "wa-user")
                text_body = str(msg.get("text", {}).get("body") or "").strip()
                if not text_body:
                    continue

                masked = mask_phone(sender)
                conv = (
                    db.query(Conversation)
                    .filter(Conversation.channel == "whatsapp", Conversation.caller_masked == masked, Conversation.status == "active")
                    .first()
                )
                if conv is None:
                    conv = Conversation(
                        channel="whatsapp",
                        caller_masked=masked,
                        language="bn",
                        detected_dialect="bn",
                    )
                    db.add(conv)
                    db.flush()

                try:
                    result = await run_triage_turn(user_message=text_body, language_hint=conv.language, history_lines=[])
                except Exception as exc:
                    logger.warning(f"WhatsApp AI turn failed: {exc}")
                    continue

                db.add(Message(conversation_id=conv.id, role="user", content=text_body, detected_dialect=result.detected_dialect))
                db.add(
                    Message(
                        conversation_id=conv.id,
                        role="assistant",
                        content=result.reply,
                        triage_level=result.triage_level,
                        detected_dialect=result.detected_dialect,
                        ai_provider=result.ai_provider,
                        ai_model=result.ai_model,
                        latency_ms=result.latency_ms,
                    )
                )
                conv.detected_dialect = result.detected_dialect
                conv.triage_level = max(conv.triage_level, result.triage_level)
                if result.triage_level == 3:
                    conv.escalation_status = "queued"
                    conv.status = "escalated"

                upsert_consultation_record(
                    db,
                    conv,
                    symptoms=result.symptoms,
                    duration_text=result.duration_text,
                    risk_group=result.risk_group,
                    triage_level=result.triage_level,
                    recommended_action=result.recommended_action,
                    summary_bn=result.summary_bn,
                    summary_en=result.summary_en,
                )
                db.commit()

                refreshed = fetch_conversation_or_none(db, conv.id)
                await ops_ws_manager.broadcast("session_updated", {"session": serialize_summary(refreshed).model_dump()})
                processed += 1

    return {"status": "ok", "processed": processed}
