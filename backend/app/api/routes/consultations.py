from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session, joinedload

from app.ai.orchestrator import run_triage_turn
from app.ai.safety import DISCLAIMER_TEXT, prepare_text_for_tts
from app.ai.tts import synthesize_wav
from app.api.deps import get_current_user, get_optional_user
from app.core.logging import logger, mask_phone
from app.db.database import get_db
from app.db.models import AuditEvent, Conversation, Message, User
from app.schemas.consultation import (
    AuditEventSchema,
    ConversationCreateRequest,
    ConversationDetailSchema,
    ConversationSummarySchema,
    MessageRequest,
    MessageSchema,
    StatsResponse,
    TTSRequest,
    TurnResponse,
)
from app.services.consultation_service import (
    fetch_conversation_or_none,
    get_stats,
    serialize_detail,
    serialize_record,
    serialize_summary,
    upsert_consultation_record,
)
from app.services.ws_manager import ops_ws_manager

router = APIRouter(prefix="/api", tags=["consultations"])


@router.get("/stats", response_model=StatsResponse)
def read_stats(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_stats(db)


@router.get("/audit", response_model=list[AuditEventSchema])
def read_audit_events(
    limit: int = Query(default=50, ge=1, le=200),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    events = (
        db.query(AuditEvent)
        .order_by(AuditEvent.created_at.desc())
        .limit(limit)
        .all()
    )
    return [AuditEventSchema.model_validate(ev) for ev in events]


@router.get("/consultations", response_model=list[ConversationSummarySchema])
def list_consultations(
    channel: str | None = Query(default=None),
    language: str | None = Query(default=None),
    triage_level: int | None = Query(default=None, ge=1, le=3),
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=100, ge=1, le=300),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Conversation).options(joinedload(Conversation.messages))
    if channel:
        q = q.filter(Conversation.channel == channel)
    if language:
        q = q.filter(Conversation.detected_dialect == language)
    if triage_level:
        q = q.filter(Conversation.triage_level == triage_level)
    if status_filter:
        q = q.filter(Conversation.status == status_filter)
    rows = q.order_by(Conversation.started_at.desc()).limit(limit).all()
    return [serialize_summary(c) for c in rows]


@router.post("/consultations", response_model=ConversationDetailSchema, status_code=status.HTTP_201_CREATED)
async def create_consultation(
    payload: ConversationCreateRequest,
    optional_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if payload.caller_phone:
        caller_masked = mask_phone(payload.caller_phone)
    elif optional_user:
        caller_masked = optional_user.full_name
    elif payload.channel == "cellular":
        caller_masked = "gsm-caller"
    elif payload.channel == "whatsapp":
        caller_masked = "wa-guest"
    else:
        caller_masked = "web-guest"

    conv = Conversation(
        user_id=optional_user.id if optional_user else None,
        channel=payload.channel,
        caller_masked=caller_masked,
        language=payload.language,
        detected_dialect=payload.language,
        consent_acknowledged=payload.consent_acknowledged,
    )
    db.add(conv)
    db.flush()

    greeting = DISCLAIMER_TEXT.get(payload.language, DISCLAIMER_TEXT["bn"])
    greeting_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=greeting,
        triage_level=1,
        detected_dialect=payload.language,
        ai_provider="safety_rule_engine",
        ai_model="disclaimer-v1",
        latency_ms=0.0,
    )
    db.add(greeting_msg)
    db.commit()

    full = fetch_conversation_or_none(db, conv.id)
    detail = serialize_detail(full)
    await ops_ws_manager.broadcast("session_started", serialize_summary(full).model_dump())
    return detail


@router.get("/consultations/{conversation_id}", response_model=ConversationDetailSchema)
def get_consultation(conversation_id: str, db: Session = Depends(get_db)):
    conv = fetch_conversation_or_none(db, conversation_id)
    if conv is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    return serialize_detail(conv)


@router.post("/consultations/{conversation_id}/messages", response_model=TurnResponse)
async def send_message(
    conversation_id: str,
    payload: MessageRequest,
    db: Session = Depends(get_db),
):
    conv = fetch_conversation_or_none(db, conversation_id)
    if conv is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    lang_hint = payload.language or conv.language
    history_lines = [
        f"{'Caller' if m.role == 'user' else 'HelloDakter'}: {m.content}"
        for m in conv.messages[-8:]
    ]

    try:
        result = await run_triage_turn(
            user_message=payload.content.strip(),
            language_hint=lang_hint,
            history_lines=history_lines,
        )
    except Exception as exc:
        logger.error(f"Triage turn failed for {conversation_id}: {exc}")
        db.add(
            AuditEvent(
                conversation_id=conv.id,
                event_type="api_error",
                severity="warning",
                detail=f"AI turn failed: {exc}",
            )
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"AI service unavailable: {exc}",
        ) from exc

    user_msg = Message(
        conversation_id=conv.id,
        role="user",
        content=payload.content.strip(),
        normalized_text=result.normalized_text,
        detected_dialect=result.detected_dialect,
    )
    assistant_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=result.reply,
        triage_level=result.triage_level,
        detected_dialect=result.detected_dialect,
        ai_provider=result.ai_provider,
        ai_model=result.ai_model,
        latency_ms=result.latency_ms,
        safety_flagged=bool(result.safety_blocked_reason or result.red_flags),
    )
    db.add(user_msg)
    db.add(assistant_msg)

    conv.detected_dialect = result.detected_dialect
    conv.triage_level = max(conv.triage_level, result.triage_level)
    if result.triage_level == 3:
        conv.escalation_status = "queued"
        conv.status = "escalated"

    for ev_type, severity, detail in result.audit_events:
        db.add(
            AuditEvent(
                conversation_id=conv.id,
                event_type=ev_type,
                severity=severity,
                detail=detail,
            )
        )

    record = upsert_consultation_record(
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
    db.refresh(user_msg)
    db.refresh(assistant_msg)
    db.refresh(record)

    refreshed = fetch_conversation_or_none(db, conv.id)
    summary_payload = serialize_summary(refreshed).model_dump()
    await ops_ws_manager.broadcast(
        "session_updated",
        {
            "session": summary_payload,
            "latest_user_message": payload.content.strip(),
            "latest_assistant_message": result.reply,
            "triage_level": result.triage_level,
            "red_flags": result.red_flags,
            "safety_blocked_reason": result.safety_blocked_reason,
        },
    )
    if result.triage_level == 3:
        await ops_ws_manager.broadcast(
            "emergency_alert",
            {
                "conversation_id": conv.id,
                "caller_masked": conv.caller_masked,
                "channel": conv.channel,
                "red_flags": result.red_flags,
                "message": result.reply,
            },
        )

    return TurnResponse(
        user_message=MessageSchema.model_validate(user_msg),
        assistant_message=MessageSchema.model_validate(assistant_msg),
        triage_level=result.triage_level,
        detected_dialect=result.detected_dialect,
        symptoms=result.symptoms,
        red_flags=result.red_flags,
        recommended_action=result.recommended_action,
        clarification_needed=result.clarification_needed,
        safety_blocked_reason=result.safety_blocked_reason,
        record=serialize_record(record),
        conversation_status=conv.status,
    )


@router.post("/consultations/{conversation_id}/end", response_model=ConversationDetailSchema)
async def end_consultation(conversation_id: str, db: Session = Depends(get_db)):
    conv = fetch_conversation_or_none(db, conversation_id)
    if conv is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    if conv.status != "ended":
        conv.status = "ended"
        conv.ended_at = datetime.now(timezone.utc)
        db.commit()

    refreshed = fetch_conversation_or_none(db, conversation_id)
    await ops_ws_manager.broadcast("session_ended", serialize_summary(refreshed).model_dump())
    return serialize_detail(refreshed)


@router.post("/consultations/{conversation_id}/escalate", response_model=ConversationDetailSchema)
async def acknowledge_escalation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = fetch_conversation_or_none(db, conversation_id)
    if conv is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    conv.escalation_status = "acknowledged"
    db.add(
        AuditEvent(
            conversation_id=conv.id,
            event_type="escalated",
            severity="warning",
            detail=f"Emergency callback acknowledged by operator {current_user.email}",
        )
    )
    db.commit()

    refreshed = fetch_conversation_or_none(db, conversation_id)
    await ops_ws_manager.broadcast("session_updated", {"session": serialize_summary(refreshed).model_dump()})
    return serialize_detail(refreshed)


@router.post("/tts")
def generate_tts(payload: TTSRequest):
    if payload.language == "en":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Local Piper voice is Bengali (bn); use browser speech synthesis for English.",
        )
    try:
        spoken_text = prepare_text_for_tts(payload.text, payload.language)
        wav_bytes = synthesize_wav(spoken_text)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Local Piper TTS unavailable: {exc}",
        ) from exc
    return Response(content=wav_bytes, media_type="audio/wav")
