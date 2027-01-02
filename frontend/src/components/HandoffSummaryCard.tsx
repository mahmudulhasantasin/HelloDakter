import { ClipboardList, Copy, Check, MessageSquareText } from 'lucide-react'
import { useState } from 'react'
import type { ConsultationRecord } from '../types'
import { TriageBadge } from './TriageBadge'

export function HandoffSummaryCard({ record }: { record: ConsultationRecord }) {
  const [copied, setCopied] = useState(false)

  const handleCopy = async () => {
    const text = [
      `HelloDakter Clinical Handoff (Level ${record.triage_level})`,
      `Symptoms: ${record.symptoms.join(', ') || 'none recorded'}`,
      `Duration: ${record.duration_text || 'not specified'}`,
      `Risk group: ${record.risk_group}`,
      `Summary (BN): ${record.summary_bn}`,
      `Summary (EN): ${record.summary_en}`,
      `Next step: ${record.recommended_action}`,
    ].join('\n')
    await navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 1800)
  }

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <ClipboardList className="w-4 h-4 text-teal-700" />
          <h3 className="text-sm font-semibold text-slate-900">Doctor Handoff Summary</h3>
        </div>
        <button
          onClick={handleCopy}
          className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
        >
          {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <TriageBadge level={record.triage_level} />
        <span className="text-xs rounded-full bg-slate-100 px-2.5 py-0.5 text-slate-700">
          Risk: {record.risk_group || 'general'}
        </span>
        {record.duration_text && (
          <span className="text-xs rounded-full bg-slate-100 px-2.5 py-0.5 text-slate-700">
            Duration: {record.duration_text}
          </span>
        )}
      </div>

      {record.symptoms.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {record.symptoms.map((sym) => (
            <span
              key={sym}
              className="rounded-md bg-teal-50 px-2 py-0.5 text-xs font-medium text-teal-800 ring-1 ring-teal-100"
            >
              {sym}
            </span>
          ))}
        </div>
      )}

      {record.summary_bn && (
        <div className="rounded-xl bg-slate-50 p-3 text-sm text-slate-800 bangla">
          <div className="text-[11px] uppercase tracking-wide font-semibold text-slate-500 mb-1">Summary (বাংলা)</div>
          {record.summary_bn}
        </div>
      )}
      {record.summary_en && (
        <div className="rounded-xl bg-slate-50 p-3 text-sm text-slate-700">
          <div className="text-[11px] uppercase tracking-wide font-semibold text-slate-500 mb-1">Summary (EN)</div>
          {record.summary_en}
        </div>
      )}

      {record.sms_preview && (
        <div className="rounded-xl border border-teal-100 bg-teal-50/50 p-3 text-xs text-teal-950">
          <div className="flex items-center gap-1.5 font-semibold text-teal-800 mb-1">
            <MessageSquareText className="w-3.5 h-3.5" />
            SMS / WhatsApp Preview (Not Sent Automatically)
          </div>
          {record.sms_preview}
        </div>
      )}
    </div>
  )
}
