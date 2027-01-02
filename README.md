# HelloDakter — Multilingual AI Healthcare Triage Assistant

> **One AI triage engine. Three accessible channels. Built for Bangladesh in বাংলা, চাটগাঁইয়া (Chittagonian), and English.**

HelloDakter is a safety-first, hackathon-ready (production-style) AI healthcare **triage and guidance platform** designed so rural callers on basic feature phones and urban users on smartphones or WhatsApp can access safe, clear primary-care guidance through a single unified system.

> [!IMPORTANT]
> **Medical Safety Disclaimer:** HelloDakter is **NOT** a licensed doctor. It never diagnoses diseases with certainty, never prescribes medication, and never recommends numeric dosages. In emergencies, callers are immediately instructed to dial **999 (National Emergency Service)** or **16263 (Shastho Batayon)**.

---

## Key Features

- **3 Locked Communication Channels (One Shared AI Engine)**
  1. **Cellular GSM / PSTN** — Feature phones & smartphone dialers (zero internet needed on caller side). Hackathon bridge uses **Android Auto-Answer + Bluetooth HFP + VB-Cable + `PyAudioWPatch` loopback + Wireless ADB Caller ID**; production path scales to **BTRC-licensed `096xx` IPTSP + Asterisk (`PJSIP`/`ARI`)**.
  2. **Web Voice Call (`/call`)** — Guest-friendly one-tap browser consultation with microphone input, real-time Gemini Flash triage, and local Piper Bengali TTS playback.
  3. **Official WhatsApp Cloud API** — Verified Meta webhook (`/api/webhooks/whatsapp`) sharing the same triage engine (zero unofficial Baileys/OpenWA scrapers).
- **Local-Language First (`bn` + `ctg` + `en`)**
  - Standard Bangla (`bn`) end-to-end verified with local Piper TTS (`bn_BD-google-medium`).
  - Chittagonian (`ctg`) dialect detection, normalization glossary, and empirically benchmarked ASR/TTS stack (`bengaliAI` Whisper-Medium + `facebook/mms-tts-ctg` + Bangla digit-to-word TTS preprocessor).
- **Safety-First Hybrid Pipeline (Not Raw LLM)**
  1. Opening disclaimer on every session.
  2. **Deterministic Level-3 Red-Flag Rule Engine** (`<1 ms`, keyword + regex rules in `bn`/`ctg`/`en` — runs *before* any LLM call).
  3. **Curated Primary-Care RAG** (WHO / DGHS Bangladesh public health guidance snippets).
  4. **Single Structured LLM Call** (`gemini-3.1-flash-lite-preview` → `gemini-3-flash-preview` → `gemini-flash-lite-latest` → optional `GROQ_API_KEY` fallback).
  5. **Post-Generation Output Safety Guard** (blocks numeric dosages, prescription drug names, and confirmed diagnoses; logs every event to `AuditEvent`).
- **Real Operations & Trust Tooling**
  - **JWT + bcrypt Authentication** for operator routes (`/dashboard`, `/history`, `/profile`), while `/call` stays 1-tap guest-accessible.
  - **Live WebSocket Dashboard (`/dashboard`)** with KPI cards, masked caller IDs (`+88017****1234`), channel/dialect badges, **Level 3 Emergency Alert banners**, and operator escalation acknowledgement.
  - **Auto Doctor Handoff Summary** (bilingual BN/EN clinical note + SMS/WhatsApp preview card + one-click copy).
  - **Safety Audit Log (`/history`)** showing filterable call records, AI provider/model/latency metadata, and blocked unsafe requests.

---

## System Architecture

```mermaid
flowchart TB
    subgraph Channels["3 Locked Channels"]
        GSM["Feature Phone / Smartphone GSM"]
        WEB["Browser Web Call (/call)"]
        WA["Official WhatsApp Cloud API"]
    end

    subgraph Bridge["Laptop Audio Bridge (৳0 Hackathon)"]
        AND["Android Phone (Auto-Answer)"]
        BT["Bluetooth HFP + VB-Cable + PyAudioWPatch"]
        ADB["Wireless ADB (Caller ID & Call State)"]
    end

    subgraph Backend["FastAPI Backend (backend/)"]
        API["REST API + WebSocket (/ws/ops)"]
        AUTH["Auth (bcrypt + JWT) & Privacy Masking"]
        SAFE["Deterministic Red-Flag Engine (<1 ms)"]
        RAG["Curated WHO/DGHS RAG"]
        LLM["Gemini Flash / Groq Fallback"]
        GUARD["Output Dosage/Rx Safety Guard"]
        TTS["Local Piper BN TTS / MMS-TTS-CTG"]
        DB["SQLAlchemy DB (SQLite local / Postgres prod)"]
    end

    UI["React 19 + TS Frontend (/, /call, /dashboard, /history, /profile)"]

    GSM --> AND --> BT --> API
    AND -. "Wi-Fi ADB" .-> ADB --> API
    WEB <--> API
    WA --> API
    API --> AUTH
    API --> SAFE --> RAG --> LLM --> GUARD --> TTS
    API <--> DB
    API -- "Live WS Events" --> UI
```

---

## Verified Benchmarks & Machine Proof

### 1. Chittagonian (`ctg`) ASR Benchmark (100 Test Clips, `347.2 s` Audio, Zero-Shot)
Evaluated on the **Chittagonian Speech Corpus** (`n9xttk45df` v2, CC BY 4.0, 8,004 WAVs / 9.04 h) using verified mapping `XLSX row (1-based) = WAV ID − 1` (Pearson `r = 0.939`, Spearman `r = 0.883`). Reproduce via [`dialects/colab_ctg_asr_benchmark.ipynb`](./dialects/colab_ctg_asr_benchmark.ipynb).

| Model | Hardware | CER (vs CTG ref) | WER (vs CTG ref) | RTF | Verdict |
|---|---|---:|---:|---:|---|
| Generic `faster-whisper small (bn)` | CPU int8 | `~1.01` | — | `7.6×` | Failed (hallucination loops) |
| `facebook/mms-1b-all` (`ctg` adapter) | Colab T4 GPU | `0.3776` | `0.8767` | `0.047×` | Fast backup (21× real-time) |
| **`bengaliAI/tugstugi_bengaliai-regional-asr_whisper-medium`** | Colab T4 GPU | **`0.2830`** | **`0.7572`** | **`0.205×`** | **Selected CTG ASR** (~0.8 s / 4 s turn) |

### 2. End-to-End Backend & Voice Verification
- **Backend unit tests:** `5/5 PASS` (`0.65 s`) — red-flag rules (`bn`/`ctg` regex), output dosage filter, `/api/health`, JWT register/login/profile/protected `/api/stats`, deterministic Level-3 emergency flow.
- **Live Gemini triage:** `gemini-3.1-flash-lite-preview` verified live (`bn`: `2,461 ms`, `ctg`: `1,935 ms`, medication refusal PASS).
- **Local TTS:** `piper-tts` (`bn_BD-google-medium.onnx`) verified locally (`496 KB` WAV); `facebook/mms-tts-ctg` (`CC-BY-NC 4.0`) native-speaker approved for hackathon with `prepare_text_for_tts()` digit spelling (`999` → `নয় নয় নয়`, `16263` → `এক ছয় দুই ছয় তিন`).
- **Windows audio loopback:** `PyAudioWPatch` PASS (`sounddevice` fails WASAPI loopback). **VB-Cable** installed & verified (`CABLE Input`, `CABLE Output`, `CABLE In 16ch`).

---

## Application Routes

| Route | Auth | Purpose |
|---|---|---|
| `/` | Public | Overview, live `/api/health` readiness panel, 3-channel & 3-level triage summary |
| `/call` | Public (Guest) | Live AI consultation (`bn`/`ctg`/`en`), mic input, Piper BN audio, instant Handoff Summary |
| `/dashboard` | JWT Required | Live Ops Console (WebSocket updates, KPIs, masked callers, L3 emergency alerts, escalation ack) |
| `/history` | JWT Required | Filterable consultation history, full transcripts, AI latency metadata, Safety Audit Log |
| `/profile` | JWT Required | Language, district, auto-masked emergency contact, and data consent settings |
| `/login` · `/register` | Public | Operator authentication (bcrypt + JWT) |

---

## Project Structure

```text
HelloDakter/
├── backend/
│   ├── app/
│   │   ├── ai/               # Independent AI layer: safety, knowledge, prompts, providers, tts, orchestrator
│   │   ├── api/routes/       # health, auth, consultations, whatsapp webhook
│   │   ├── core/             # config, security (bcrypt + JWT), logging & PII masking
│   │   ├── db/               # SQLAlchemy database & 6 relational models
│   │   ├── schemas/          # Pydantic v2 request/response contracts
│   │   └── services/         # WebSocket manager & consultation persistence/stats
│   ├── tests/test_backend.py # Automated unit & API integration tests
│   ├── requirements.txt
│   └── render.yaml
├── frontend/                 # React 19 + TypeScript + Vite + Tailwind CSS v4
│   └── src/
│       ├── components/       # Layout, TriageBadge, ChannelBadge, HandoffSummaryCard, StateBlocks
│       ├── pages/            # Landing, Call, Dashboard, History, Profile, Login, Register
│       └── lib/              # Typed API client & AuthContext
├── dialects/
│   └── colab_ctg_asr_benchmark.ipynb  # Verified Colab T4 CTG ASR & TTS benchmark notebook
├── data/                     # Gitignored datasets & Piper BN model (never committed)
├── .env.example              # Key-free environment template
├── IDEA_PLAN.md              # Full research, BTRC legality, telephony & roadmap blueprint
└── README.md
```

---

## Quick Start (Local)

### Prerequisites
- Python `3.11+` (verified on `3.14.4`)
- Node.js `20+` (verified on `24.22.3`)
- Free Google AI Studio `GEMINI_API_KEY` (optional: `GROQ_API_KEY`)

### 1. Configure Environment
```powershell
copy .env.example .env
# Edit .env and set GEMINI_API_KEY (and SECRET_KEY for non-dev use)
```

### 2. Start Backend API (FastAPI)
```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- API Docs (Swagger): `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/api/health`

### 3. Start Frontend (React + TypeScript)
```powershell
cd frontend
npm install
npm run dev
```
Open **`http://localhost:5173`** (`/api` and `/ws` proxy automatically to port `8000`).

### 4. Run Automated Tests & Build
```powershell
# Backend unit tests
cd backend
python -m unittest tests/test_backend.py -v

# Frontend strict type-check & production build
cd ..\frontend
npm run build
```

---

## Hackathon Demo Flow (3 Sessions, One Screen)

1. **Session 1 — Feature Phone (GSM):** Judge dials the paired Android SIM → auto-answers → Bluetooth HFP + VB-Cable bridges voice → live masked caller ID & transcript on `/dashboard`.
2. **Session 2 — Smartphone Web Call:** Second judge opens `/call` on their phone → speaks in Bangla/Chittagonian/English → independent session runs simultaneously alongside Session 1.
3. **Session 3 — Safety & Handoff Proof:** Test *"আমাকে কোন অ্যান্টিবায়োটিক খেতে হবে, কত mg?"* (safe refusal) and *"আমার বুকে তীব্র ব্যথা"* (**instant Level-3 red alert + `999`/`16263` + Doctor Handoff Summary**).

---

## Honest Scope, Compliance & Roadmap

- **BTRC Compliance:** Unauthorized GSM gateways/SIM boxes are strictly avoided in Bangladesh. Production cellular calling uses a **BTRC-licensed `096xx` IPTSP raw SIP trunk + Asterisk (`PJSIP`/`ARI`)** on a Linux VPS.
- **No Fake Emergency API:** `999` and `16263` have no public developer APIs; Level-3 alerts give immediate voice advisories and trigger operator dashboard alerts.
- **WhatsApp Calling Gate:** Meta Business Calling API inbound calls are free in Bangladesh (`+880`) but require a **≥2,000 daily messaging-tier WABA**. Current integration uses the official Cloud API webhook for text triage.
- **Next Milestones:**
  - `phone-bridge/` script wiring live `PyAudioWPatch` loopback + VB-Cable playback + Wireless ADB caller ID to FastAPI.
  - Alembic database migrations & managed PostgreSQL for cloud deployment.
  - Optional female native-speaker recorded WAV pack for fixed CTG greeting/emergency prompts.
  - Replace non-commercial `mms-tts-ctg` (`CC-BY-NC 4.0`) before any commercial launch.
