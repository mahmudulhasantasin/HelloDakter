# HelloDakter — Core Memory

## What this project is
- AI Healthcare Triage & Guidance Assistant for Bangladesh — NOT a doctor. Never diagnose or prescribe medicine/dosage.
- Target users: rural/urban people, incl. feature-phone users with zero internet on their side.
- Full plan: `IDEA_PLAN.md` (repo root) — read it before major work; this memory is a summary, the plan is the source of truth.

## Locked scope — exactly 3 communication channels
1. Cellular PSTN/GSM call (feature phone + smartphone dialer, same network)
2. Web Call (browser, `/call` page)
3. WhatsApp (official Meta Cloud API only)
Out of scope: native VoIP app, Telegram/Messenger/IMO, unofficial WhatsApp bots, SIM-box/GoIP (illegal in BD under BTRC/NTMC — never use).

## Language focus (USP)
- Phase 1A: standard Bangla (`bn`) end-to-end first.
- Phase 1B: Chittagonian (`ctg`) understand + reply in same dialect.
- English is secondary. Dialect detection must normalize CTG symptoms to bn/en clinical terms BEFORE the safety engine.

## Safety architecture (non-negotiable)
- First 3 seconds of every call: disclaimer "আমি ডাক্তার নই, ওষুধ প্রেসক্রাইব করি না" (in caller's dialect).
- Pipeline order: deterministic Red-Flag Rule Engine (BEFORE any LLM) → symptom extraction → curated WHO/DGHS RAG → constrained LLM (max 1–2 short sentences) → output safety filter (block medicine names/dosages).
- Triage levels: L1 primary advice (green), L2 see doctor / 16263 Shastho Batayon (yellow), L3 emergency → tell caller to dial 999 / 16263 immediately (red alert + sound + callback queue).
- No public API exists for 999/16263 — never claim auto-dispatch; voice advisory + dashboard alert only.
- Level 3 in CTG: use pre-verified native-speaker recorded scripts, not LLM-generated text.

## Tech stack decisions (hackathon = ৳0 free)
- STT bn: TinyASR (`bn.tzf.gz`, ~120 MiB RAM) — needs Rust build on Windows (no prebuilt binary).
- STT ctg: benchmark MMS-1b-all (ctg adapter) vs bengaliAI Whisper-medium vs FastConformer on 20–30 real 8kHz clips. Heavy models run on laptop/Colab, NEVER Render Free.
- LLM: Gemini Flash free → Groq free fallback. Never send real patient PII to free APIs.
- TTS bn: Piper `bn_BD-google-medium` (MIT engine). TTS ctg: `facebook/mms-tts-ctg` (CC-BY-NC 4.0 — hackathon/research only).
- Backend: FastAPI + WebSocket. Render Free = 512 MB RAM, 0.1 CPU, sleeps after 15 min, no UDP — cannot host Asterisk/SIP/heavy models. See test_findings memory: prefer local laptop backend for demo, Render only for dashboard/WhatsApp webhook.
- Production path (post-hackathon): BTRC-licensed 096xx IPTSP + Asterisk (PJSIP/ARI) on Linux VPS; WhatsApp Business Calling API needs WABA ≥2000 unique/day tier — not available to new accounts, sandbox text/voice-note demo only for now.

## Hackathon demo (3 sessions on one dashboard)
1. Feature phone → Android phone SIM (auto-answer) → Bluetooth HFP + VB-Cable bridge → laptop Python → AI
2. Judge smartphone browser → `/call` web voice (same time, separate session)
3. WhatsApp test number text/voice note → Meta webhook (judges' numbers must be whitelisted as test recipients beforehand)

## Current status (2027-01-02 — Full-Stack MVP Built & Verified!)
- **Backend (`backend/`):** Modular FastAPI + SQLAlchemy (SQLite local, Postgres-ready) + bcrypt/JWT auth + WebSocket `/ws/ops` + independent AI layer (`safety.py`, `knowledge.py`, `prompts.py`, `providers.py`, `tts.py`, `orchestrator.py`) + official Meta WhatsApp Cloud API webhook. `5/5` unit tests PASS.
- **AI verified live:** `GEMINI_API_KEY` in `.env` (gitignored). Note `gemini-2.5-flash` returned 404 for this key; default set to **`gemini-3.1-flash-lite-preview`** (fallback `gemini-3-flash-preview` → `gemini-flash-lite-latest`). Live E2E PASS: BN `2461 ms`, CTG `1935.5 ms`, medication refusal PASS.
- **Local TTS verified:** `bn_BD-google-medium.onnx` copied to `data/models/piper-bn/` (gitignored), `piper-tts` installed in Python 3.14; synthesized 496 KB WAV.
- **Frontend (`frontend/`):** React 19 + TypeScript + Vite + Tailwind CSS v4 (`/` Landing, `/call` guest Web Voice+Text+Piper TTS, `/dashboard` protected live Ops WS, `/history` audit & transcript, `/profile`, `/login`, `/register`). `tsc -b && vite build` PASS (0 errors).
- **CTG voice stack verified (2027-01-02, Colab T4 + native speaker!):**
  - ASR WINNER: **`bengaliAI/tugstugi_bengaliai-regional-asr_whisper-medium`** (`CER = 0.2830`, `RTF = 0.205×`) beats `facebook/mms-1b-all (ctg)` (`CER = 0.3776`, `RTF = 0.047×`) and generic `faster-whisper small (bn)` (`CER ≈ 1.01`).
  - TTS APPROVED: **`facebook/mms-tts-ctg`** (CC-BY-NC 4.0) — native-ear approved when digits/acronyms are spelled out in Bangla (`prepare_text_for_tts()`).
  - Notebook saved in `dialects/colab_ctg_asr_benchmark.ipynb`.
- **VB-Cable INSTALLED & VERIFIED (2027-01-02):** `CABLE Input`, `CABLE Output`, `CABLE In 16ch` all `OK` alongside `Realtek(R) Audio`. Ready for wireless Bluetooth HFP phone bridge.
- **Still pending (next session):** Pair Android phone via Bluetooth + Phone Link & enable Wireless Debugging (`adb`), build `phone-bridge/` (`PyAudioWPatch` + `adb` watcher), live demo test of backend+frontend, Meta WABA ≥2000 tier for live WA calling.
- Auto context setup: `AGENTS.md` + `opencode.json` + `.serena/memories/`. Dataset strategy & caveats: `mem:datasets`.
