export type ChannelType = 'cellular' | 'web' | 'whatsapp'
export type LanguageType = 'bn' | 'ctg' | 'en'

export interface UserProfile {
  preferred_language: LanguageType
  district: string
  emergency_contact_masked: string
  data_consent: boolean
  updated_at?: string | null
}

export interface User {
  id: string
  email: string
  full_name: string
  role: string
  is_active: boolean
  created_at: string
  profile: UserProfile | null
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user: User
}

export interface Message {
  id: string
  conversation_id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  normalized_text?: string | null
  triage_level?: number | null
  detected_dialect?: string | null
  ai_provider?: string | null
  ai_model?: string | null
  latency_ms?: number | null
  safety_flagged: boolean
  created_at: string
}

export interface ConsultationRecord {
  symptoms: string[]
  duration_text: string
  risk_group: string
  triage_level: number
  recommended_action: string
  summary_bn: string
  summary_en: string
  sms_preview: string
  updated_at?: string | null
}

export interface AuditEvent {
  id: string
  conversation_id?: string | null
  event_type: string
  severity: 'info' | 'warning' | 'critical' | string
  detail: string
  created_at: string
}

export interface ConversationSummary {
  id: string
  channel: ChannelType | string
  caller_masked: string
  language: LanguageType | string
  detected_dialect: LanguageType | string
  status: 'active' | 'ended' | 'escalated' | string
  triage_level: number
  escalation_status: 'none' | 'queued' | 'acknowledged' | string
  consent_acknowledged: boolean
  started_at: string
  ended_at?: string | null
  message_count: number
  last_message?: string | null
}

export interface ConversationDetail extends ConversationSummary {
  messages: Message[]
  record?: ConsultationRecord | null
  audit_events: AuditEvent[]
}

export interface TurnResponse {
  user_message: Message
  assistant_message: Message
  triage_level: number
  detected_dialect: string
  symptoms: string[]
  red_flags: string[]
  recommended_action: string
  clarification_needed: boolean
  safety_blocked_reason?: string | null
  record: ConsultationRecord
  conversation_status: string
}

export interface StatsResponse {
  active_calls: number
  total_sessions: number
  emergency_alerts: number
  escalated_count: number
  safety_blocks: number
  avg_latency_ms?: number | null
  by_channel: Record<string, number>
  by_language: Record<string, number>
  by_triage: Record<string, number>
}

export interface HealthResponse {
  status: string
  service: string
  environment: string
  database_ok: boolean
  ai_providers: {
    gemini_configured: boolean
    gemini_model: string
    groq_configured: boolean
    groq_model: string
  }
  tts: {
    piper_bn_available: boolean
  }
  channels: {
    cellular_bridge_ready: boolean
    web_call_ready: boolean
    whatsapp_webhook_configured: boolean
    whatsapp_outbound_configured: boolean
  }
}
