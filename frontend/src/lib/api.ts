import type {
  AuditEvent,
  ChannelType,
  ConversationDetail,
  ConversationSummary,
  HealthResponse,
  LanguageType,
  StatsResponse,
  TokenResponse,
  TurnResponse,
  User,
} from '../types'

const TOKEN_KEY = 'hellodakter_token'

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setStoredToken(token: string | null): void {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  else localStorage.removeItem(TOKEN_KEY)
}

export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken()
  const headers = new Headers(options.headers)
  if (!headers.has('Content-Type') && !(options.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json')
  }
  if (token) headers.set('Authorization', `Bearer ${token}`)

  const res = await fetch(path, { ...options, headers })
  if (!res.ok) {
    let msg = `Request failed (${res.status})`
    try {
      const data = await res.json()
      if (typeof data?.detail === 'string') msg = data.detail
      else if (Array.isArray(data?.detail) && data.detail[0]?.msg) msg = data.detail[0].msg
    } catch {
      // ignore non-json error body
    }
    throw new ApiError(msg, res.status)
  }
  return res.json() as Promise<T>
}

export const api = {
  health: () => request<HealthResponse>('/api/health'),

  register: (payload: {
    email: string
    full_name: string
    password: string
    preferred_language: LanguageType
    district: string
  }) => request<TokenResponse>('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) }),

  login: (payload: { email: string; password: string }) =>
    request<TokenResponse>('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) }),

  me: () => request<User>('/api/auth/me'),

  updateProfile: (payload: {
    full_name?: string
    preferred_language?: LanguageType
    district?: string
    emergency_contact?: string
    data_consent?: boolean
  }) => request<User>('/api/auth/profile', { method: 'PATCH', body: JSON.stringify(payload) }),

  stats: () => request<StatsResponse>('/api/stats'),

  audit: (limit = 50) => request<AuditEvent[]>(`/api/audit?limit=${limit}`),

  listConsultations: (params?: { channel?: string; language?: string; triage_level?: number; status?: string }) => {
    const qs = new URLSearchParams()
    if (params?.channel) qs.set('channel', params.channel)
    if (params?.language) qs.set('language', params.language)
    if (params?.triage_level) qs.set('triage_level', String(params.triage_level))
    if (params?.status) qs.set('status', params.status)
    const suffix = qs.toString() ? `?${qs.toString()}` : ''
    return request<ConversationSummary[]>(`/api/consultations${suffix}`)
  },

  createConsultation: (payload: {
    channel: ChannelType
    language: LanguageType
    caller_phone?: string
    consent_acknowledged?: boolean
  }) => request<ConversationDetail>('/api/consultations', { method: 'POST', body: JSON.stringify(payload) }),

  getConsultation: (id: string) => request<ConversationDetail>(`/api/consultations/${id}`),

  sendMessage: (id: string, content: string, language?: LanguageType) =>
    request<TurnResponse>(`/api/consultations/${id}/messages`, {
      method: 'POST',
      body: JSON.stringify({ content, language }),
    }),

  endConsultation: (id: string) =>
    request<ConversationDetail>(`/api/consultations/${id}/end`, { method: 'POST' }),

  acknowledgeEscalation: (id: string) =>
    request<ConversationDetail>(`/api/consultations/${id}/escalate`, { method: 'POST' }),

  synthesizeTts: async (text: string, language: LanguageType): Promise<Blob> => {
    const res = await fetch('/api/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language }),
    })
    if (!res.ok) {
      throw new ApiError(`TTS failed (${res.status})`, res.status)
    }
    return res.blob()
  },
}

export function getOpsWebSocketUrl(): string {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${protocol}//${window.location.host}/ws/ops`
}
