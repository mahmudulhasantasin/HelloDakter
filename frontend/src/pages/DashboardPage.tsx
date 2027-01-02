import { useCallback, useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Activity,
  AlertOctagon,
  CheckCircle2,
  Clock,
  Mic,
  RefreshCw,
  ShieldCheck,
  Wifi,
  WifiOff,
} from 'lucide-react'
import { api, getOpsWebSocketUrl } from '../lib/api'
import { ChannelBadge, LanguageBadge } from '../components/ChannelBadge'
import { TriageBadge } from '../components/TriageBadge'
import { HandoffSummaryCard } from '../components/HandoffSummaryCard'
import { EmptyState, LoadingState } from '../components/StateBlocks'
import type { ConversationDetail, ConversationSummary, StatsResponse } from '../types'

interface EmergencyAlertItem {
  conversation_id: string
  caller_masked: string
  channel: string
  red_flags: string[]
  message: string
}

export function DashboardPage() {
  const [stats, setStats] = useState<StatsResponse | null>(null)
  const [sessions, setSessions] = useState<ConversationSummary[]>([])
  const [selected, setSelected] = useState<ConversationDetail | null>(null)
  const [alerts, setAlerts] = useState<EmergencyAlertItem[]>([])
  const [wsConnected, setWsConnected] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [busyEscalate, setBusyEscalate] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)

  const loadData = useCallback(async () => {
    setError(null)
    try {
      const [s, list] = await Promise.all([api.stats(), api.listConsultations()])
      setStats(s)
      setSessions(list)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load dashboard data')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadData()
  }, [loadData])

  useEffect(() => {
    const ws = new WebSocket(getOpsWebSocketUrl())
    wsRef.current = ws
    const pingTimer = setInterval(() => {
      if (ws.readyState === WebSocket.OPEN) ws.send('ping')
    }, 25000)

    ws.onopen = () => setWsConnected(true)
    ws.onclose = () => setWsConnected(false)
    ws.onerror = () => setWsConnected(false)
    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data) as { event: string; data?: Record<string, unknown> }
        if (msg.event === 'pong') return
        if (msg.event === 'emergency_alert' && msg.data) {
          const item = msg.data as unknown as EmergencyAlertItem
          setAlerts((prev) => [item, ...prev.filter((a) => a.conversation_id !== item.conversation_id)])
        }
        void loadData()
      } catch {
        // ignore malformed frames
      }
    }

    return () => {
      clearInterval(pingTimer)
      ws.close()
    }
  }, [loadData])

  const openDetail = async (id: string) => {
    try {
      const detail = await api.getConsultation(id)
      setSelected(detail)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load session details')
    }
  }

  const acknowledge = async (id: string) => {
    setBusyEscalate(true)
    try {
      const updated = await api.acknowledgeEscalation(id)
      setSelected(updated)
      setAlerts((prev) => prev.filter((a) => a.conversation_id !== id))
      await loadData()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to acknowledge escalation')
    } finally {
      setBusyEscalate(false)
    }
  }

  if (loading) return <LoadingState label="Loading live operations dashboard…" />

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Live Operations Dashboard</h1>
          <p className="text-sm text-slate-600">Unified real-time monitor across Cellular, Web Call, and WhatsApp.</p>
        </div>

        <div className="flex items-center gap-2">
          <span
            className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium ring-1 ${
              wsConnected
                ? 'bg-emerald-50 text-emerald-700 ring-emerald-200'
                : 'bg-slate-100 text-slate-600 ring-slate-200'
            }`}
          >
            {wsConnected ? <Wifi className="w-3.5 h-3.5" /> : <WifiOff className="w-3.5 h-3.5" />}
            {wsConnected ? 'Live WebSocket' : 'Reconnecting'}
          </span>
          <button
            onClick={() => void loadData()}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Refresh
          </button>
          <Link
            to="/call"
            className="inline-flex items-center gap-1.5 rounded-lg bg-teal-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-teal-800"
          >
            <Mic className="w-3.5 h-3.5" />
            New Web Call
          </Link>
        </div>
      </div>

      {error && (
        <div className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-800">{error}</div>
      )}

      {/* Live Level 3 emergency alert banners */}
      {alerts.map((alert) => (
        <div
          key={alert.conversation_id}
          className="rounded-2xl border-2 border-red-500 bg-red-50 p-4 flex flex-wrap items-center justify-between gap-3"
        >
          <div className="flex items-start gap-3">
            <AlertOctagon className="w-6 h-6 text-red-600 shrink-0 mt-0.5 animate-pulse" />
            <div className="space-y-1">
              <div className="font-bold text-red-900 text-sm">
                LEVEL 3 EMERGENCY ALERT · {alert.caller_masked} ({alert.channel})
              </div>
              <div className="text-xs text-red-800">
                Red flags: {alert.red_flags.join(', ') || 'critical symptoms'} · Advise immediate <strong>999 / 16263</strong>
              </div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => void openDetail(alert.conversation_id)}
              className="rounded-lg border border-red-300 bg-white px-3 py-1.5 text-xs font-semibold text-red-800 hover:bg-red-100"
            >
              Inspect
            </button>
            <button
              onClick={() => void acknowledge(alert.conversation_id)}
              disabled={busyEscalate}
              className="rounded-lg bg-red-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-red-700"
            >
              Mark Escalated
            </button>
          </div>
        </div>
      ))}

      {/* KPI cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard icon={<Activity className="w-5 h-5 text-teal-700" />} label="Active Calls" value={stats?.active_calls ?? 0} />
        <KpiCard icon={<CheckCircle2 className="w-5 h-5 text-slate-700" />} label="Total Sessions" value={stats?.total_sessions ?? 0} />
        <KpiCard
          icon={<AlertOctagon className="w-5 h-5 text-red-600" />}
          label="Level 3 Alerts"
          value={stats?.emergency_alerts ?? 0}
          highlight={(stats?.emergency_alerts ?? 0) > 0}
        />
        <KpiCard
          icon={<Clock className="w-5 h-5 text-amber-600" />}
          label="Avg AI Latency"
          value={stats?.avg_latency_ms != null ? `${stats.avg_latency_ms} ms` : '—'}
        />
      </div>

      {/* Distribution summary */}
      {stats && (
        <div className="grid md:grid-cols-3 gap-4 text-xs">
          <div className="rounded-xl border border-slate-200 bg-white p-3.5 flex items-center justify-between">
            <span className="font-semibold text-slate-700">Channels</span>
            <span className="text-slate-600">
              GSM {stats.by_channel.cellular ?? 0} · Web {stats.by_channel.web ?? 0} · WA {stats.by_channel.whatsapp ?? 0}
            </span>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-3.5 flex items-center justify-between">
            <span className="font-semibold text-slate-700">Dialects</span>
            <span className="text-slate-600">
              BN {stats.by_language.bn ?? 0} · CTG {stats.by_language.ctg ?? 0} · EN {stats.by_language.en ?? 0}
            </span>
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-3.5 flex items-center justify-between">
            <span className="inline-flex items-center gap-1 font-semibold text-slate-700">
              <ShieldCheck className="w-3.5 h-3.5 text-teal-700" />
              Safety Filter Blocks
            </span>
            <span className="font-semibold text-slate-900">{stats.safety_blocks}</span>
          </div>
        </div>
      )}

      {/* Sessions + Inspector */}
      {sessions.length === 0 ? (
        <EmptyState
          title="No consultations recorded yet"
          description="Open the AI Call page to start a real Bangla, Chittagonian, or English triage session and see it stream here live."
          action={
            <Link
              to="/call"
              className="inline-flex items-center gap-2 rounded-xl bg-teal-700 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-800"
            >
              <Mic className="w-4 h-4" />
              Start First Call
            </Link>
          }
        />
      ) : (
        <div className="grid lg:grid-cols-12 gap-5">
          <div className="lg:col-span-7 space-y-3">
            {sessions.map((s) => (
              <button
                key={s.id}
                onClick={() => void openDetail(s.id)}
                className={`w-full text-left rounded-2xl border p-4 bg-white shadow-sm transition hover:border-teal-400 space-y-2 ${
                  selected?.id === s.id ? 'border-teal-700 ring-1 ring-teal-700' : 'border-slate-200'
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <ChannelBadge channel={s.channel} />
                    <LanguageBadge lang={s.detected_dialect} />
                    <span className="font-mono text-xs text-slate-700">{s.caller_masked}</span>
                  </div>
                  <TriageBadge level={s.triage_level} compact />
                </div>
                {s.last_message && (
                  <p className="text-sm text-slate-700 line-clamp-2 bangla">{s.last_message}</p>
                )}
                <div className="flex items-center justify-between text-[11px] text-slate-500">
                  <span>
                    Status: <strong className="text-slate-700 capitalize">{s.status}</strong>
                    {s.escalation_status !== 'none' && ` · Escalation: ${s.escalation_status}`}
                  </span>
                  <span>
                    {s.message_count} msgs · {new Date(s.started_at).toLocaleTimeString()}
                  </span>
                </div>
              </button>
            ))}
          </div>

          <div className="lg:col-span-5 space-y-4">
            {selected ? (
              <>
                <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <h2 className="text-sm font-bold text-slate-900">Session Transcript</h2>
                    {selected.triage_level === 3 && selected.escalation_status === 'queued' && (
                      <button
                        onClick={() => void acknowledge(selected.id)}
                        disabled={busyEscalate}
                        className="rounded-lg bg-red-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-red-700"
                      >
                        Acknowledge L3
                      </button>
                    )}
                  </div>
                  <div className="space-y-2 max-h-72 overflow-y-auto pr-1">
                    {selected.messages.map((m) => (
                      <div
                        key={m.id}
                        className={`rounded-xl px-3 py-2 text-xs bangla ${
                          m.role === 'user' ? 'bg-teal-50 text-teal-950 ml-6' : 'bg-slate-100 text-slate-900 mr-6'
                        }`}
                      >
                        <div className="font-sans text-[10px] font-semibold uppercase text-slate-500 mb-0.5">
                          {m.role} {m.ai_provider ? `· ${m.ai_provider}` : ''}
                        </div>
                        {m.content}
                      </div>
                    ))}
                  </div>
                </div>
                {selected.record && <HandoffSummaryCard record={selected.record} />}
              </>
            ) : (
              <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-6 text-center text-sm text-slate-500">
                Select any session card to inspect its live transcript, AI provider metadata, and doctor handoff summary.
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

function KpiCard({
  icon,
  label,
  value,
  highlight = false,
}: {
  icon: React.ReactNode
  label: string
  value: number | string
  highlight?: boolean
}) {
  return (
    <div
      className={`rounded-2xl border p-4 bg-white shadow-sm ${
        highlight ? 'border-red-300 ring-1 ring-red-200' : 'border-slate-200'
      }`}
    >
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-slate-500">{label}</span>
        {icon}
      </div>
      <div className={`mt-2 text-2xl font-bold ${highlight ? 'text-red-700' : 'text-slate-900'}`}>{value}</div>
    </div>
  )
}
