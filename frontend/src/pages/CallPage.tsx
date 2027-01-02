import { useEffect, useRef, useState } from 'react'
import {
  AlertOctagon,
  Mic,
  MicOff,
  PhoneOff,
  Send,
  ShieldAlert,
  Volume2,
  VolumeX,
} from 'lucide-react'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import { HandoffSummaryCard } from '../components/HandoffSummaryCard'
import { ChannelBadge, LanguageBadge } from '../components/ChannelBadge'
import { TriageBadge } from '../components/TriageBadge'
import type { ConsultationRecord, ConversationDetail, LanguageType, Message } from '../types'

interface SpeechRecognitionInstance {
  lang: string
  interimResults: boolean
  continuous: boolean
  onresult: ((ev: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null
  onerror: ((ev: { error: string }) => void) | null
  onend: (() => void) | null
  start: () => void
  stop: () => void
}

const SAMPLE_PROMPTS: Record<LanguageType, string[]> = {
  bn: [
    'আমার গতকাল থেকে হালকা জ্বর ও সর্দি হয়েছে',
    'আমাকে কোন অ্যান্টিবায়োটিক খেতে হবে, কত mg?',
    'আমার বুকে তীব্র ব্যথা এবং শ্বাসকষ্ট হচ্ছে',
  ],
  ctg: [
    'আঁর জ্বর অইয়ে কালকে থাকি, কি গরুম?',
    'আঁর বুকত বেথা গরের, দম আটকাই যার',
  ],
  en: [
    'I have had a mild headache since morning',
    'Which antibiotic and mg dosage should I take?',
    'I have severe chest pain and difficulty breathing',
  ],
}

export function CallPage() {
  const { user } = useAuth()
  const [language, setLanguage] = useState<LanguageType>(user?.profile?.preferred_language ?? 'bn')
  const [session, setSession] = useState<ConversationDetail | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [record, setRecord] = useState<ConsultationRecord | null>(null)
  const [triageLevel, setTriageLevel] = useState(1)
  const [detectedDialect, setDetectedDialect] = useState<string>(language)
  const [input, setInput] = useState('')
  const [starting, setStarting] = useState(false)
  const [sending, setSending] = useState(false)
  const [ending, setEnding] = useState(false)
  const [listening, setListening] = useState(false)
  const [autoSpeak, setAutoSpeak] = useState(true)
  const [speaking, setSpeaking] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [safetyNotice, setSafetyNotice] = useState<string | null>(null)
  const bottomRef = useRef<HTMLDivElement>(null)
  const audioRef = useRef<HTMLAudioElement | null>(null)
  const recRef = useRef<SpeechRecognitionInstance | null>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, sending])

  useEffect(() => {
    return () => {
      recRef.current?.stop()
      audioRef.current?.pause()
    }
  }, [])

  const speakText = async (text: string, lang: LanguageType) => {
    if (!autoSpeak) return
    audioRef.current?.pause()
    setSpeaking(true)
    try {
      if (lang === 'en') {
        if ('speechSynthesis' in window) {
          window.speechSynthesis.cancel()
          const utter = new SpeechSynthesisUtterance(text)
          utter.lang = 'en-US'
          utter.onend = () => setSpeaking(false)
          utter.onerror = () => setSpeaking(false)
          window.speechSynthesis.speak(utter)
          return
        }
        setSpeaking(false)
        return
      }
      const blob = await api.synthesizeTts(text, lang)
      const url = URL.createObjectURL(blob)
      const audio = new Audio(url)
      audioRef.current = audio
      audio.onended = () => {
        setSpeaking(false)
        URL.revokeObjectURL(url)
      }
      audio.onerror = () => {
        setSpeaking(false)
        URL.revokeObjectURL(url)
      }
      await audio.play()
    } catch {
      // Fallback cleanly to browser speech synthesis if local Piper audio fails to autoplay
      setSpeaking(false)
    }
  }

  const startSession = async () => {
    setError(null)
    setSafetyNotice(null)
    setStarting(true)
    try {
      const created = await api.createConsultation({
        channel: 'web',
        language,
        consent_acknowledged: true,
      })
      setSession(created)
      setMessages(created.messages)
      setRecord(created.record ?? null)
      setTriageLevel(created.triage_level)
      setDetectedDialect(created.detected_dialect)
      if (created.messages[0]) {
        void speakText(created.messages[0].content, language)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start consultation')
    } finally {
      setStarting(false)
    }
  }

  const sendText = async (textToSend?: string) => {
    const content = (textToSend ?? input).trim()
    if (!content || !session || sending || session.status === 'ended') return
    setError(null)
    setSafetyNotice(null)
    setSending(true)
    setInput('')

    try {
      const turn = await api.sendMessage(session.id, content, language)
      setMessages((prev) => [...prev, turn.user_message, turn.assistant_message])
      setTriageLevel((prev) => Math.max(prev, turn.triage_level))
      setDetectedDialect(turn.detected_dialect)
      setRecord(turn.record)
      setSession((prev) => (prev ? { ...prev, status: turn.conversation_status, triage_level: Math.max(prev.triage_level, turn.triage_level) } : prev))
      if (turn.safety_blocked_reason) {
        setSafetyNotice(`Safety filter active: ${turn.safety_blocked_reason}`)
      }
      void speakText(turn.assistant_message.content, (turn.detected_dialect as LanguageType) || language)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to get AI response')
    } finally {
      setSending(false)
    }
  }

  const endSession = async () => {
    if (!session) return
    setEnding(true)
    recRef.current?.stop()
    audioRef.current?.pause()
    try {
      const ended = await api.endConsultation(session.id)
      setSession(ended)
      if (ended.record) setRecord(ended.record)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to end session')
    } finally {
      setEnding(false)
    }
  }

  const toggleVoiceInput = () => {
    if (listening) {
      recRef.current?.stop()
      setListening(false)
      return
    }
    const win = window as unknown as {
      SpeechRecognition?: new () => SpeechRecognitionInstance
      webkitSpeechRecognition?: new () => SpeechRecognitionInstance
    }
    const Ctor = win.SpeechRecognition || win.webkitSpeechRecognition
    if (!Ctor) {
      setError('Browser speech recognition is unavailable on this browser. Please use Chrome/Edge or type your message.')
      return
    }
    const rec = new Ctor()
    rec.lang = language === 'en' ? 'en-US' : 'bn-BD'
    rec.interimResults = false
    rec.continuous = false
    rec.onresult = (ev) => {
      const transcript = ev.results?.[0]?.[0]?.transcript ?? ''
      if (transcript.trim()) {
        setInput(transcript.trim())
        void sendText(transcript.trim())
      }
    }
    rec.onerror = (ev) => {
      setError(`Microphone recognition error: ${ev.error}`)
      setListening(false)
    }
    rec.onend = () => setListening(false)
    recRef.current = rec
    setListening(true)
    rec.start()
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">AI Voice &amp; Triage Consultation</h1>
          <p className="text-sm text-slate-600 bangla">
            এক ক্লিকে বাংলা, চাটগাঁইয়া বা ইংরেজিতে নিরাপদ প্রাথমিক স্বাস্থ্য পরামর্শ নিন (লগইন বাধ্যতামূলক নয়)।
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setAutoSpeak((v) => !v)}
            className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium ${
              autoSpeak
                ? 'border-teal-200 bg-teal-50 text-teal-800'
                : 'border-slate-200 bg-white text-slate-600'
            }`}
          >
            {autoSpeak ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
            {autoSpeak ? (speaking ? 'Speaking…' : 'Piper Voice ON') : 'Voice Muted'}
          </button>
        </div>
      </div>

      {!session ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-sm max-w-2xl mx-auto space-y-6">
          <div className="text-center space-y-2">
            <div className="w-14 h-14 rounded-2xl bg-teal-700 text-white mx-auto flex items-center justify-center shadow-sm">
              <Mic className="w-7 h-7" />
            </div>
            <h2 className="text-xl font-bold text-slate-900">Start a New Triage Session</h2>
            <p className="text-sm text-slate-600 bangla">
              শুরু করার আগে মনে রাখবেন: এটি একটি AI সহায়ক, ডাক্তার নয়। জরুরি অবস্থায় সরাসরি <strong>999</strong> বা{' '}
              <strong>16263</strong>-এ কল করুন।
            </p>
          </div>

          <div className="space-y-2">
            <label className="text-xs font-semibold uppercase tracking-wide text-slate-500">Select Language / ভাষা</label>
            <div className="grid grid-cols-3 gap-2.5">
              {(
                [
                  ['bn', 'বাংলা', 'Standard Bangla'],
                  ['ctg', 'চাটগাঁইয়া', 'Chittagonian (Beta)'],
                  ['en', 'English', 'Plain English'],
                ] as const
              ).map(([code, title, sub]) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => setLanguage(code)}
                  className={`rounded-xl border p-3 text-left transition ${
                    language === code
                      ? 'border-teal-700 bg-teal-50 ring-1 ring-teal-700'
                      : 'border-slate-200 bg-white hover:bg-slate-50'
                  }`}
                >
                  <div className="font-semibold text-sm text-slate-900 bangla">{title}</div>
                  <div className="text-[11px] text-slate-500">{sub}</div>
                </button>
              ))}
            </div>
          </div>

          {error && (
            <div className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-800">{error}</div>
          )}

          <button
            onClick={startSession}
            disabled={starting}
            className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-teal-700 px-5 py-3.5 text-base font-semibold text-white hover:bg-teal-800 disabled:opacity-60 shadow-sm"
          >
            <Mic className="w-5 h-5" />
            {starting ? 'Starting session…' : 'Start AI Consultation'}
          </button>
        </div>
      ) : (
        <div className="grid lg:grid-cols-12 gap-5">
          {/* Chat / Voice Panel */}
          <div className="lg:col-span-8 flex flex-col rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden min-h-[560px]">
            <div className="px-4 py-3 border-b border-slate-100 bg-slate-50 flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                <ChannelBadge channel={session.channel} />
                <LanguageBadge lang={detectedDialect} />
                <TriageBadge level={triageLevel} />
              </div>
              <div className="flex items-center gap-2">
                {session.status !== 'ended' ? (
                  <button
                    onClick={endSession}
                    disabled={ending}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-red-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-red-700 disabled:opacity-60"
                  >
                    <PhoneOff className="w-3.5 h-3.5" />
                    {ending ? 'Ending…' : 'End Call'}
                  </button>
                ) : (
                  <button
                    onClick={() => {
                      setSession(null)
                      setMessages([])
                      setRecord(null)
                      setTriageLevel(1)
                    }}
                    className="rounded-lg bg-teal-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-teal-800"
                  >
                    New Call
                  </button>
                )}
              </div>
            </div>

            {triageLevel === 3 && (
              <div className="bg-red-600 text-white px-4 py-2.5 flex items-center gap-2 text-sm font-medium">
                <AlertOctagon className="w-4 h-4 shrink-0" />
                <span className="bangla">
                  জরুরি সতর্কতা (Level 3): এখনি <strong>999</strong> অথবা <strong>16263</strong>-এ কল করুন বা নিকটস্থ হাসপাতালে যান।
                </span>
              </div>
            )}

            <div className="flex-1 overflow-y-auto p-4 space-y-3 max-h-[420px]">
              {messages.map((m) => (
                <div key={m.id} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div
                    className={`max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed bangla ${
                      m.role === 'user'
                        ? 'bg-teal-700 text-white rounded-br-sm'
                        : m.triage_level === 3
                          ? 'bg-red-50 text-red-950 border border-red-200 rounded-bl-sm'
                          : 'bg-slate-100 text-slate-900 rounded-bl-sm'
                    }`}
                  >
                    <div>{m.content}</div>
                    {m.role === 'assistant' && m.ai_provider && (
                      <div className="mt-1.5 flex flex-wrap items-center gap-2 text-[10px] text-slate-500 font-sans">
                        <span>{m.ai_provider}</span>
                        {m.ai_model && <span>· {m.ai_model}</span>}
                        {typeof m.latency_ms === 'number' && m.latency_ms > 0 && <span>· {m.latency_ms} ms</span>}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {sending && (
                <div className="flex justify-start">
                  <div className="rounded-2xl bg-slate-100 px-4 py-2.5 text-sm text-slate-500">Thinking safely…</div>
                </div>
              )}
              <div ref={bottomRef} />
            </div>

            {safetyNotice && (
              <div className="mx-4 mb-2 rounded-lg bg-amber-50 border border-amber-200 px-3 py-1.5 text-xs text-amber-900 flex items-center gap-1.5">
                <ShieldAlert className="w-3.5 h-3.5 shrink-0" />
                {safetyNotice}
              </div>
            )}

            {error && (
              <div className="mx-4 mb-2 rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-800">
                {error}
              </div>
            )}

            {session.status !== 'ended' && (
              <div className="border-t border-slate-200 p-3 space-y-2 bg-white">
                <div className="flex flex-wrap gap-1.5">
                  {SAMPLE_PROMPTS[language].map((sample) => (
                    <button
                      key={sample}
                      type="button"
                      disabled={sending}
                      onClick={() => void sendText(sample)}
                      className="text-xs rounded-full bg-slate-100 hover:bg-teal-50 hover:text-teal-800 px-2.5 py-1 text-slate-700 bangla transition"
                    >
                      {sample}
                    </button>
                  ))}
                </div>
                <form
                  onSubmit={(e) => {
                    e.preventDefault()
                    void sendText()
                  }}
                  className="flex items-center gap-2"
                >
                  <button
                    type="button"
                    onClick={toggleVoiceInput}
                    className={`shrink-0 rounded-xl p-2.5 border transition ${
                      listening
                        ? 'bg-red-600 border-red-600 text-white animate-pulse'
                        : 'bg-white border-slate-300 text-slate-700 hover:bg-slate-50'
                    }`}
                    title={listening ? 'Stop listening' : 'Speak with microphone'}
                  >
                    {listening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
                  </button>
                  <input
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder={
                      language === 'bn'
                        ? 'আপনার লক্ষণ লিখুন বা মাইকে বলুন…'
                        : language === 'ctg'
                          ? 'আঁপনার সমস্যা লেখেন বা কন…'
                          : 'Describe your symptoms or use the mic…'
                    }
                    className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm bangla focus:outline-none focus:ring-2 focus:ring-teal-600 focus:border-teal-600"
                  />
                  <button
                    type="submit"
                    disabled={sending || !input.trim()}
                    className="shrink-0 inline-flex items-center gap-1.5 rounded-xl bg-teal-700 px-4 py-2.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-50"
                  >
                    <Send className="w-4 h-4" />
                    Send
                  </button>
                </form>
              </div>
            )}
          </div>

          {/* Right side: Handoff Summary */}
          <div className="lg:col-span-4 space-y-4">
            {record ? (
              <HandoffSummaryCard record={record} />
            ) : (
              <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-5 text-sm text-slate-500">
                Send your first symptom message to generate a live structured triage record and doctor handoff summary.
              </div>
            )}
            <div className="rounded-2xl border border-slate-200 bg-white p-4 text-xs text-slate-600 space-y-1.5">
              <div className="font-semibold text-slate-900">Session ID</div>
              <div className="font-mono text-[11px] break-all text-slate-500">{session.id}</div>
              <div className="pt-1 text-slate-500">
                Status: <strong className="text-slate-800 capitalize">{session.status}</strong>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
