import { useCallback, useEffect, useState } from 'react'
import { ShieldAlert } from 'lucide-react'
import { api } from '../lib/api'
import { ChannelBadge, LanguageBadge } from '../components/ChannelBadge'
import { TriageBadge } from '../components/TriageBadge'
import { HandoffSummaryCard } from '../components/HandoffSummaryCard'
import { EmptyState, LoadingState } from '../components/StateBlocks'
import type { AuditEvent, ConversationDetail, ConversationSummary } from '../types'

export function HistoryPage() {
  const [rows, setRows] = useState<ConversationSummary[]>([])
  const [auditEvents, setAuditEvents] = useState<AuditEvent[]>([])
  const [selected, setSelected] = useState<ConversationDetail | null>(null)
  const [channel, setChannel] = useState('')
  const [language, setLanguage] = useState('')
  const [triage, setTriage] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(async () => {
    setError(null)
    try {
      const [list, aud] = await Promise.all([
        api.listConsultations({
          channel: channel || undefined,
          language: language || undefined,
          triage_level: triage ? Number(triage) : undefined,
        }),
        api.audit(30),
      ])
      setRows(list)
      setAuditEvents(aud)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load history')
    } finally {
      setLoading(false)
    }
  }, [channel, language, triage])

  useEffect(() => {
    void load()
  }, [load])

  const openRow = async (id: string) => {
    try {
      setSelected(await api.getConsultation(id))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to open record')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Conversation History &amp; Safety Audit</h1>
          <p className="text-sm text-slate-600">Review masked consultations, AI latency metadata, and blocked unsafe responses.</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <select
            value={channel}
            onChange={(e) => setChannel(e.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm"
          >
            <option value="">All Channels</option>
            <option value="cellular">Cellular GSM</option>
            <option value="web">Web Call</option>
            <option value="whatsapp">WhatsApp</option>
          </select>
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm"
          >
            <option value="">All Languages</option>
            <option value="bn">বাংলা (BN)</option>
            <option value="ctg">চাটগাঁইয়া (CTG)</option>
            <option value="en">English (EN)</option>
          </select>
          <select
            value={triage}
            onChange={(e) => setTriage(e.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm"
          >
            <option value="">All Triage Levels</option>
            <option value="1">Level 1</option>
            <option value="2">Level 2</option>
            <option value="3">Level 3 (Emergency)</option>
          </select>
        </div>
      </div>

      {error && (
        <div className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-800">{error}</div>
      )}

      {loading ? (
        <LoadingState label="Loading history…" />
      ) : rows.length === 0 ? (
        <EmptyState
          title="No matching consultations"
          description="Try clearing the filters or start a new triage call to populate records."
        />
      ) : (
        <div className="grid lg:grid-cols-12 gap-5">
          <div className="lg:col-span-7 overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="px-4 py-3">Caller</th>
                  <th className="px-4 py-3">Channel</th>
                  <th className="px-4 py-3">Language</th>
                  <th className="px-4 py-3">Triage</th>
                  <th className="px-4 py-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {rows.map((r) => (
                  <tr
                    key={r.id}
                    onClick={() => void openRow(r.id)}
                    className={`cursor-pointer hover:bg-teal-50/40 ${selected?.id === r.id ? 'bg-teal-50/70' : ''}`}
                  >
                    <td className="px-4 py-3 font-mono text-xs text-slate-800">{r.caller_masked}</td>
                    <td className="px-4 py-3">
                      <ChannelBadge channel={r.channel} />
                    </td>
                    <td className="px-4 py-3">
                      <LanguageBadge lang={r.detected_dialect} />
                    </td>
                    <td className="px-4 py-3">
                      <TriageBadge level={r.triage_level} compact />
                    </td>
                    <td className="px-4 py-3 text-xs capitalize text-slate-600">{r.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="lg:col-span-5 space-y-4">
            {selected?.record && <HandoffSummaryCard record={selected.record} />}
            {selected && (
              <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-2">
                <h3 className="text-sm font-semibold text-slate-900">Full Transcript ({selected.messages.length})</h3>
                <div className="space-y-2 max-h-64 overflow-y-auto">
                  {selected.messages.map((m) => (
                    <div key={m.id} className="text-xs rounded-lg bg-slate-50 p-2.5 bangla">
                      <span className="font-sans font-semibold text-slate-600 uppercase mr-1">{m.role}:</span>
                      {m.content}
                      {m.safety_flagged && (
                        <span className="ml-2 font-sans text-[10px] font-semibold text-amber-700 bg-amber-100 px-1.5 py-0.5 rounded">
                          SAFETY FLAGGED
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Safety Audit Log */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
        <div className="flex items-center gap-2">
          <ShieldAlert className="w-5 h-5 text-amber-600" />
          <h2 className="text-base font-bold text-slate-900">Safety &amp; Red-Flag Audit Events</h2>
        </div>
        {auditEvents.length === 0 ? (
          <p className="text-sm text-slate-500">No safety events triggered yet.</p>
        ) : (
          <div className="divide-y divide-slate-100 text-sm">
            {auditEvents.map((ev) => (
              <div key={ev.id} className="py-2.5 flex flex-wrap items-center justify-between gap-2">
                <div className="space-y-0.5">
                  <span
                    className={`inline-block rounded px-2 py-0.5 text-[11px] font-semibold mr-2 ${
                      ev.severity === 'critical'
                        ? 'bg-red-100 text-red-800'
                        : ev.severity === 'warning'
                          ? 'bg-amber-100 text-amber-800'
                          : 'bg-slate-100 text-slate-700'
                    }`}
                  >
                    {ev.event_type}
                  </span>
                  <span className="text-slate-700">{ev.detail}</span>
                </div>
                <span className="text-xs text-slate-400">{new Date(ev.created_at).toLocaleString()}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
