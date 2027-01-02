import json
from datetime import datetime, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.db.models import AuditEvent, ConsultationRecord, Conversation, Message
from app.schemas.consultation import (
    AuditEventSchema,
    ConsultationRecordSchema,
    ConversationDetailSchema,
    ConversationSummarySchema,
    StatsResponse,
)


def build_sms_preview(triage_level: int, symptoms: list[str], recommended_action: str) -> str:
    sym_str = ", ".join(symptoms) if symptoms else "reported symptoms"
    if triage_level == 3:
        return (
            f"HelloDakter URGENT: Possible emergency ({sym_str}). "
            "Please call 999 or 16263 (Shastho Batayon) NOW or visit the nearest hospital ER."
        )
    if triage_level == 2:
        return (
            f"HelloDakter Advisory: For ({sym_str}), please consult a licensed doctor or call 16263 (Shastho Batayon). "
            f"{recommended_action}"
        ).strip()
    return (
        f"HelloDakter Care Note: Rest, hydrate well, and monitor ({sym_str}). "
        "If symptoms worsen or last >3 days, call 16263 or visit a doctor."
    )


def serialize_record(record: ConsultationRecord | None) -> ConsultationRecordSchema | None:
    if record is None:
        return None
    try:
        symptoms = json.loads(record.symptoms_json) if record.symptoms_json else []
    except json.JSONDecodeError:
        symptoms = []
    return ConsultationRecordSchema(
        symptoms=symptoms,
        duration_text=record.duration_text,
        risk_group=record.risk_group,
        triage_level=record.triage_level,
        recommended_action=record.recommended_action,
        summary_bn=record.summary_bn,
        summary_en=record.summary_en,
        sms_preview=record.sms_preview,
        updated_at=record.updated_at,
    )


def serialize_summary(conv: Conversation) -> ConversationSummarySchema:
    messages = conv.messages or []
    last_msg = messages[-1].content if messages else None
    return ConversationSummarySchema(
        id=conv.id,
        channel=conv.channel,
        caller_masked=conv.caller_masked,
        language=conv.language,
        detected_dialect=conv.detected_dialect,
        status=conv.status,
        triage_level=conv.triage_level,
        escalation_status=conv.escalation_status,
        consent_acknowledged=conv.consent_acknowledged,
        started_at=conv.started_at,
        ended_at=conv.ended_at,
        message_count=len(messages),
        last_message=last_msg,
    )


def serialize_detail(conv: Conversation) -> ConversationDetailSchema:
    base = serialize_summary(conv)
    return ConversationDetailSchema(
        **base.model_dump(),
        messages=conv.messages,
        record=serialize_record(conv.record),
        audit_events=[AuditEventSchema.model_validate(ev) for ev in conv.audit_events],
    )


def upsert_consultation_record(
    db: Session,
    conv: Conversation,
    *,
    symptoms: list[str],
    duration_text: str,
    risk_group: str,
    triage_level: int,
    recommended_action: str,
    summary_bn: str,
    summary_en: str,
) -> ConsultationRecord:
    record = db.query(ConsultationRecord).filter(ConsultationRecord.conversation_id == conv.id).first()
    if record is None:
        record = ConsultationRecord(conversation_id=conv.id)
        db.add(record)

    existing_symptoms: list[str] = []
    if record.symptoms_json:
        try:
            existing_symptoms = json.loads(record.symptoms_json)
        except json.JSONDecodeError:
            existing_symptoms = []
    merged = list(dict.fromkeys([*existing_symptoms, *symptoms]))

    record.symptoms_json = json.dumps(merged, ensure_ascii=False)
    if duration_text:
        record.duration_text = duration_text
    if risk_group:
        record.risk_group = risk_group
    record.triage_level = max(record.triage_level or 1, triage_level)
    if recommended_action:
        record.recommended_action = recommended_action
    if summary_bn:
        record.summary_bn = summary_bn
    if summary_en:
        record.summary_en = summary_en
    record.sms_preview = build_sms_preview(record.triage_level, merged, record.recommended_action)
    record.updated_at = datetime.now(timezone.utc)
    db.flush()
    return record


def get_stats(db: Session) -> StatsResponse:
    convs = db.query(Conversation).all()
    active_calls = sum(1 for c in convs if c.status == "active")
    emergency_alerts = sum(1 for c in convs if c.triage_level == 3)
    escalated_count = sum(1 for c in convs if c.escalation_status in ("queued", "acknowledged"))
    safety_blocks = (
        db.query(func.count(AuditEvent.id))
        .filter(AuditEvent.event_type == "output_blocked")
        .scalar()
        or 0
    )
    avg_latency = (
        db.query(func.avg(Message.latency_ms))
        .filter(Message.role == "assistant", Message.latency_ms.isnot(None))
        .scalar()
    )

    by_channel: dict[str, int] = {"cellular": 0, "web": 0, "whatsapp": 0}
    by_language: dict[str, int] = {"bn": 0, "ctg": 0, "en": 0}
    by_triage: dict[str, int] = {"1": 0, "2": 0, "3": 0}

    for c in convs:
        by_channel[c.channel] = by_channel.get(c.channel, 0) + 1
        by_language[c.detected_dialect] = by_language.get(c.detected_dialect, 0) + 1
        key = str(c.triage_level)
        by_triage[key] = by_triage.get(key, 0) + 1

    return StatsResponse(
        active_calls=active_calls,
        total_sessions=len(convs),
        emergency_alerts=emergency_alerts,
        escalated_count=escalated_count,
        safety_blocks=int(safety_blocks),
        avg_latency_ms=round(float(avg_latency), 1) if avg_latency is not None else None,
        by_channel=by_channel,
        by_language=by_language,
        by_triage=by_triage,
    )


def fetch_conversation_or_none(db: Session, conversation_id: str) -> Conversation | None:
    return (
        db.query(Conversation)
        .options(
            joinedload(Conversation.messages),
            joinedload(Conversation.record),
            joinedload(Conversation.audit_events),
        )
        .filter(Conversation.id == conversation_id)
        .first()
    )
