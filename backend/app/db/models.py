import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="user", nullable=False)  # user | operator | admin
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    profile: Mapped["UserProfile"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    conversations: Mapped[list["Conversation"]] = relationship(back_populates="user")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    preferred_language: Mapped[str] = mapped_column(String(8), default="bn", nullable=False)  # bn | ctg | en
    district: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    emergency_contact_masked: Mapped[str] = mapped_column(String(40), default="", nullable=False)
    data_consent: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship(back_populates="profile")


class Conversation(Base):
    __tablename__ = "conversations"
    __table_args__ = (
        Index("ix_conversations_status_started", "status", "started_at"),
        Index("ix_conversations_channel_triage", "channel", "triage_level"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    channel: Mapped[str] = mapped_column(String(24), default="web", nullable=False)  # cellular | web | whatsapp
    caller_masked: Mapped[str] = mapped_column(String(48), default="web-guest", nullable=False)
    language: Mapped[str] = mapped_column(String(8), default="bn", nullable=False)  # bn | ctg | en
    detected_dialect: Mapped[str] = mapped_column(String(8), default="bn", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)  # active | ended | escalated
    triage_level: Mapped[int] = mapped_column(Integer, default=1, nullable=False)  # 1 | 2 | 3
    escalation_status: Mapped[str] = mapped_column(String(32), default="none", nullable=False)  # none | queued | acknowledged
    consent_acknowledged: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User | None"] = relationship(back_populates="conversations")
    messages: Mapped[list["Message"]] = relationship(
        back_populates="conversation", cascade="all, delete-orphan", order_by="Message.created_at"
    )
    record: Mapped["ConsultationRecord | None"] = relationship(
        back_populates="conversation", uselist=False, cascade="all, delete-orphan"
    )
    audit_events: Mapped[list["AuditEvent"]] = relationship(
        back_populates="conversation", cascade="all, delete-orphan"
    )


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (Index("ix_messages_conv_created", "conversation_id", "created_at"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    conversation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(16), nullable=False)  # user | assistant | system
    content: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    triage_level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    detected_dialect: Mapped[str | None] = mapped_column(String(8), nullable=True)
    ai_provider: Mapped[str | None] = mapped_column(String(48), nullable=True)
    ai_model: Mapped[str | None] = mapped_column(String(80), nullable=True)
    latency_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    safety_flagged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    conversation: Mapped["Conversation"] = relationship(back_populates="messages")


class ConsultationRecord(Base):
    __tablename__ = "consultation_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    conversation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("conversations.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    symptoms_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    duration_text: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    risk_group: Mapped[str] = mapped_column(String(80), default="general", nullable=False)
    triage_level: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    recommended_action: Mapped[str] = mapped_column(Text, default="", nullable=False)
    summary_bn: Mapped[str] = mapped_column(Text, default="", nullable=False)
    summary_en: Mapped[str] = mapped_column(Text, default="", nullable=False)
    sms_preview: Mapped[str] = mapped_column(Text, default="", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    conversation: Mapped["Conversation"] = relationship(back_populates="record")


class AuditEvent(Base):
    __tablename__ = "audit_events"
    __table_args__ = (Index("ix_audit_created", "created_at"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    conversation_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=True
    )
    event_type: Mapped[str] = mapped_column(String(48), nullable=False)  # red_flag_triggered | output_blocked | escalated | api_error
    severity: Mapped[str] = mapped_column(String(16), default="info", nullable=False)  # info | warning | critical
    detail: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    conversation: Mapped["Conversation | None"] = relationship(back_populates="audit_events")
