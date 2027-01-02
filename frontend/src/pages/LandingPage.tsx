import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Activity,
  ArrowRight,
  CheckCircle2,
  Globe,
  MessageCircle,
  Mic,
  Phone,
  ShieldCheck,
  Volume2,
} from 'lucide-react'
import { api } from '../lib/api'
import type { HealthResponse } from '../types'

export function LandingPage() {
  const [health, setHealth] = useState<HealthResponse | null>(null)

  useEffect(() => {
    api
      .health()
      .then(setHealth)
      .catch(() => setHealth(null))
  }, [])

  return (
    <div className="space-y-12 pb-8">
      {/* Hero section — clean clinical aesthetic, no generic AI gradient slop */}
      <section className="grid lg:grid-cols-12 gap-8 items-center pt-4">
        <div className="lg:col-span-7 space-y-5">
          <div className="inline-flex items-center gap-2 rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-800 ring-1 ring-teal-200">
            <ShieldCheck className="w-3.5 h-3.5" />
            Safety-First Healthcare Triage for Bangladesh
          </div>

          <h1 className="text-3xl sm:text-5xl font-bold tracking-tight text-slate-900 leading-[1.15]">
            Healthcare guidance in{' '}
            <span className="text-teal-700 bangla">বাংলা, চাটগাঁইয়া</span> &amp; English — from any phone.
          </h1>

          <p className="text-base sm:text-lg text-slate-600 max-w-2xl leading-relaxed bangla">
            HelloDakter (স্বাস্থ্যবন্ধু AI) গ্রামের বাটন ফোন থেকে শুরু করে স্মার্টফোন ব্রাউজার ও অফিসিয়াল WhatsApp পর্যন্ত
            একই নিরাপদ ট্রিজে ইঞ্জিন দিয়ে প্রাথমিক স্বাস্থ্য পরামর্শ, জরুরি রেড-ফ্ল্যাগ শনাক্তকরণ এবং ডাক্তারের জন্য সংক্ষিপ্ত
            হ্যান্ডঅফ সামারি তৈরি করে।
          </p>

          <div className="flex flex-wrap gap-3 pt-1">
            <Link
              to="/call"
              className="inline-flex items-center gap-2 rounded-xl bg-teal-700 px-5 py-3 text-sm font-semibold text-white hover:bg-teal-800 shadow-sm transition"
            >
              <Mic className="w-4 h-4" />
              Start Live AI Call
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/dashboard"
              className="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-slate-800 hover:bg-slate-50 transition"
            >
              <Activity className="w-4 h-4 text-teal-700" />
              Open Operations Dashboard
            </Link>
          </div>
        </div>

        {/* Live system readiness panel */}
        <div className="lg:col-span-5">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <h2 className="text-sm font-semibold text-slate-900">Live System Readiness</h2>
                <p className="text-xs text-slate-500">Fetched directly from FastAPI /api/health</p>
              </div>
              <span
                className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                  health?.status === 'ok'
                    ? 'bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200'
                    : 'bg-amber-50 text-amber-700 ring-1 ring-amber-200'
                }`}
              >
                <span
                  className={`w-2 h-2 rounded-full ${health?.status === 'ok' ? 'bg-emerald-500' : 'bg-amber-500'}`}
                />
                {health ? (health.status === 'ok' ? 'Operational' : 'Degraded') : 'Checking...'}
              </span>
            </div>

            <div className="space-y-2.5 text-sm">
              <StatusRow label="Database (SQLAlchemy)" ok={Boolean(health?.database_ok)} detail={health?.database_ok ? 'Connected' : 'Pending'} />
              <StatusRow
                label="AI Triage LLM (Gemini)"
                ok={Boolean(health?.ai_providers.gemini_configured)}
                detail={health?.ai_providers.gemini_configured ? health.ai_providers.gemini_model : 'No key'}
              />
              <StatusRow
                label="Local Bengali TTS (Piper)"
                ok={Boolean(health?.tts.piper_bn_available)}
                detail={health?.tts.piper_bn_available ? 'bn_BD-google-medium' : 'Model missing'}
              />
              <StatusRow
                label="WhatsApp Cloud Webhook"
                ok={Boolean(health?.channels.whatsapp_webhook_configured)}
                detail={health?.channels.whatsapp_webhook_configured ? 'Verify endpoint ready' : 'Unconfigured'}
              />
            </div>

            <div className="rounded-xl bg-slate-50 border border-slate-200 p-3 text-xs text-slate-600">
              <strong className="text-slate-900">Safety Boundary:</strong> Deterministic Level-3 red-flag rules execute
              <em> before</em> any LLM call. No confirmed diagnoses or medication dosages are ever prescribed.
            </div>
          </div>
        </div>
      </section>

      {/* Locked 3 communication channels */}
      <section className="space-y-4">
        <div className="flex items-end justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold text-slate-900">Three Unified Channels</h2>
            <p className="text-sm text-slate-600">One shared triage engine, isolated sessions, one operations console.</p>
          </div>
        </div>

        <div className="grid md:grid-cols-3 gap-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 space-y-2.5 shadow-sm">
            <div className="w-10 h-10 rounded-xl bg-slate-900 text-white flex items-center justify-center">
              <Phone className="w-5 h-5" />
            </div>
            <h3 className="font-semibold text-slate-900">1. Cellular GSM / PSTN</h3>
            <p className="text-sm text-slate-600">
              Feature phones and smartphone dialers with zero internet needed on the caller side. Prototype bridges via
              Bluetooth HFP + PyAudioWPatch; production scales to BTRC-licensed 096xx IPTSP + Asterisk.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 space-y-2.5 shadow-sm">
            <div className="w-10 h-10 rounded-xl bg-teal-700 text-white flex items-center justify-center">
              <Globe className="w-5 h-5" />
            </div>
            <h3 className="font-semibold text-slate-900">2. Web Voice Call</h3>
            <p className="text-sm text-slate-600">
              Instant one-tap browser consultation at <code className="text-teal-800">/call</code> with real voice input,
              Gemini Flash triage, and local Piper Bengali audio playback.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 space-y-2.5 shadow-sm">
            <div className="w-10 h-10 rounded-xl bg-green-700 text-white flex items-center justify-center">
              <MessageCircle className="w-5 h-5" />
            </div>
            <h3 className="font-semibold text-slate-900">3. Official WhatsApp API</h3>
            <p className="text-sm text-slate-600">
              Verified Meta Cloud API webhook (no unofficial Baileys/OpenWA scrapers) sharing the exact same safety rules
              and dashboard session pipeline.
            </p>
          </div>
        </div>
      </section>

      {/* 3-level triage protocol */}
      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
        <div className="flex items-center gap-2">
          <Volume2 className="w-5 h-5 text-teal-700" />
          <h2 className="text-lg font-bold text-slate-900">3-Level Clinical Triage Protocol</h2>
        </div>
        <div className="grid md:grid-cols-3 gap-4 text-sm">
          <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-4 space-y-1">
            <div className="font-semibold text-emerald-900">Level 1 · Basic Guidance</div>
            <p className="text-emerald-800 bangla">হালকা জ্বর, সাধারণ সর্দি, মৃদু মাথাব্যথা — বিশ্রাম, পানি/ORS ও লক্ষণ পর্যবেক্ষণ।</p>
          </div>
          <div className="rounded-xl bg-amber-50 border border-amber-200 p-4 space-y-1">
            <div className="font-semibold text-amber-900">Level 2 · Consult Doctor</div>
            <p className="text-amber-800 bangla">৩ দিনের বেশি জ্বর, শিশু/গর্ভবতী/বয়স্ক ঝুঁকি — ডাক্তার বা <strong>16263</strong>-এ যোগাযোগ।</p>
          </div>
          <div className="rounded-xl bg-red-50 border border-red-200 p-4 space-y-1">
            <div className="font-semibold text-red-900">Level 3 · Urgent Emergency</div>
            <p className="text-red-800 bangla">বুক ব্যথা, শ্বাসকষ্ট, অজ্ঞান, স্ট্রোক — সাথে সাথে <strong>999 / 16263</strong> ও লাল অ্যালার্ট।</p>
          </div>
        </div>
      </section>
    </div>
  )
}

function StatusRow({ label, ok, detail }: { label: string; ok: boolean; detail: string }) {
  return (
    <div className="flex items-center justify-between gap-2 py-1 border-b border-slate-100 last:border-b-0">
      <span className="flex items-center gap-2 text-slate-700">
        <CheckCircle2 className={`w-4 h-4 ${ok ? 'text-emerald-600' : 'text-slate-300'}`} />
        {label}
      </span>
      <span className={`text-xs font-medium ${ok ? 'text-slate-700' : 'text-amber-700'}`}>{detail}</span>
    </div>
  )
}
