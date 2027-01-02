from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ChannelType = Literal["cellular", "web", "whatsapp"]
LanguageType = Literal["bn", "ctg", "en"]


class ConversationCreateRequest(BaseModel):
    channel: ChannelType = "web"
    language: LanguageType = "bn"
    caller_phone: str | None = Field(default=None, max_length=32)
    consent_acknowledged: bool = True


class MessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=2000)
    language: LanguageType | None = None


class MessageSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    conversation_id: str
    role: str
    content: str
    normalized_text: str | None = None
    triage_level: int | None = None
    detected_dialect: str | None = None
    ai_provider: str | None = None
    ai_model: str | None = None
    latency_ms: float | None = None
    safety_flagged: bool = False
    created_at: datetime


class ConsultationRecordSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    symptoms: list[str] = Field(default_factory=list)
    duration_text: str = ""
    risk_group: str = "general"
    triage_level: int = 1
    recommended_action: str = ""
    summary_bn: str = ""
    summary_en: str = ""
    sms_preview: str = ""
    updated_at: datetime | None = None


class AuditEventSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    conversation_id: str | None = None
    event_type: str
    severity: str
    detail: str
    created_at: datetime


class ConversationSummarySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    channel: str
    caller_masked: str
    language: str
    detected_dialect: str
    status: str
    triage_level: int
    escalation_status: str
    consent_acknowledged: bool
    started_at: datetime
    ended_at: datetime | None = None
    message_count: int = 0
    last_message: str | None = None


class ConversationDetailSchema(ConversationSummarySchema):
    messages: list[MessageSchema] = Field(default_factory=list)
    record: ConsultationRecordSchema | None = None
    audit_events: list[AuditEventSchema] = Field(default_factory=list)


class TurnResponse(BaseModel):
    user_message: MessageSchema
    assistant_message: MessageSchema
    triage_level: int
    detected_dialect: str
    symptoms: list[str]
    red_flags: list[str]
    recommended_action: str
    clarification_needed: bool = False
    safety_blocked_reason: str | None = None
    record: ConsultationRecordSchema
    conversation_status: str


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    language: LanguageType = "bn"


class StatsResponse(BaseModel):
    active_calls: int
    total_sessions: int
    emergency_alerts: int
    escalated_count: int
    safety_blocks: int
    avg_latency_ms: float | None = None
    by_channel: dict[str, int]
    by_language: dict[str, int]
    by_triage: dict[str, int]
