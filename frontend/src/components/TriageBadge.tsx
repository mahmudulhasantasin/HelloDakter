import { AlertOctagon, AlertTriangle, CheckCircle2 } from 'lucide-react'

export function TriageBadge({ level, compact = false }: { level: number; compact?: boolean }) {
  if (level >= 3) {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-red-100 px-2.5 py-0.5 text-xs font-semibold text-red-800 ring-1 ring-red-200">
        <AlertOctagon className="w-3.5 h-3.5" />
        {compact ? 'L3' : 'Level 3 · Emergency'}
      </span>
    )
  }
  if (level === 2) {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-semibold text-amber-800 ring-1 ring-amber-200">
        <AlertTriangle className="w-3.5 h-3.5" />
        {compact ? 'L2' : 'Level 2 · Consult Doctor'}
      </span>
    )
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-semibold text-emerald-800 ring-1 ring-emerald-200">
      <CheckCircle2 className="w-3.5 h-3.5" />
      {compact ? 'L1' : 'Level 1 · Basic Care'}
    </span>
  )
}
