import { Globe, MessageCircle, Phone } from 'lucide-react'

export function ChannelBadge({ channel }: { channel: string }) {
  if (channel === 'cellular') {
    return (
      <span className="inline-flex items-center gap-1 rounded-md bg-slate-900 px-2 py-0.5 text-xs font-medium text-white">
        <Phone className="w-3 h-3" />
        Cellular GSM
      </span>
    )
  }
  if (channel === 'whatsapp') {
    return (
      <span className="inline-flex items-center gap-1 rounded-md bg-green-700 px-2 py-0.5 text-xs font-medium text-white">
        <MessageCircle className="w-3 h-3" />
        WhatsApp
      </span>
    )
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-md bg-teal-700 px-2 py-0.5 text-xs font-medium text-white">
      <Globe className="w-3 h-3" />
      Web Call
    </span>
  )
}

export function LanguageBadge({ lang }: { lang: string }) {
  const label = lang === 'ctg' ? 'CTG · চাটগাঁইয়া' : lang === 'bn' ? 'BN · বাংলা' : 'EN · English'
  const cls =
    lang === 'ctg'
      ? 'bg-indigo-50 text-indigo-800 ring-indigo-200'
      : lang === 'bn'
        ? 'bg-teal-50 text-teal-800 ring-teal-200'
        : 'bg-slate-100 text-slate-700 ring-slate-200'
  return (
    <span className={`inline-flex items-center rounded-md px-2 py-0.5 text-xs font-medium ring-1 bangla ${cls}`}>
      {label}
    </span>
  )
}
