# HelloDakter (ShasthoBondhu AI)

A safety-first, multilingual AI healthcare triage & guidance platform for Bangladesh supporting **Standard Bangla (`bn`)**, **Chittagonian (`ctg`, beta)**, and **English (`en`)** across three locked channels: **Cellular GSM/PSTN**, **Web Voice (`/call`)**, and **Official Meta WhatsApp Cloud API**.

> **Medical Safety Disclaimer:** HelloDakter is NOT a licensed doctor. It never diagnoses diseases or prescribes medication/dosages. For emergencies, call **999** or **16263 (Shastho Batayon)** immediately.

- **Architecture & Research Plan:** [IDEA_PLAN.md](./IDEA_PLAN.md)
- **Backend Docs (Swagger):** `http://127.0.0.1:8000/docs`

---

## Project Structure

```text
HelloDakter/
├── backend/                  # Python FastAPI REST + WebSocket API
│   ├── app/
│   │   ├── ai/               # Independent AI layer (safety, RAG, prompts, Gemini/Groq, Piper TTS)
│   │   ├── api/routes/       # health, auth, consultations, whatsapp webhook
│   │   ├── core/             # config (pydantic-settings), security (bcrypt + JWT), logging/PII mask
│   │   ├── db/               # SQLAlchemy models (SQLite local, PostgreSQL-ready DATABASE_URL)
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   └── services/         # WebSocket manager & consultation persistence
│   ├── tests/test_backend.py # Automated safety, auth, DB & emergency flow tests
│   ├── requirements.txt
│   └── render.yaml
├── frontend/                 # React 19 + TypeScript + Vite + Tailwind CSS
│   └── src/
│       ├── pages/            # Landing (/), AI Call (/call), Dashboard (/dashboard), History (/history), Profile (/profile), Login, Register
│       ├── components/       # Layout, TriageBadge, ChannelBadge, HandoffSummaryCard, StateBlocks
│       └── lib/              # Typed API client & AuthContext
├── data/                     # Gitignored datasets & local Piper BN voice model
└── .env.example              # Copy to .env and configure API keys
```

---

## Quick Start (Local)

### 1. Environment Variables
Copy `.env.example` to `.env` (repo root) and set at minimum:
- `GEMINI_API_KEY` (verified working models: `gemini-3.1-flash-lite-preview` with fallback `gemini-3-flash-preview`)
- Optional: `GROQ_API_KEY` (fallback LLM)
- Optional: `SECRET_KEY` (change in production)

### 2. Run Backend (FastAPI)
```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Run Frontend (React + TypeScript + Vite)
```powershell
cd frontend
npm install
npm run dev
```
Open **`http://localhost:5173`** (API requests `/api` and WebSockets `/ws` proxy automatically to port `8000`).

### 4. Run Automated Tests
```powershell
cd backend
python -m unittest tests/test_backend.py -v
```

---

## Known Limitations (Honest Scope)
- **Live GSM Cellular Bridge (`phone-bridge/`):** Pending Bluetooth HFP phone pairing, VB-Cable installation, and Wireless ADB setup on the host laptop.
- **Chittagonian ASR (`ctg`):** Generic Whisper `small (bn)` failed local benchmark (CER ≈ 1.01). Next step is Colab GPU benchmarking of `facebook/mms-1b-all (ctg)` vs `bengaliAI` Whisper against the verified 8,004-clip corpus (`data/chittagonian-corpus/`).
- **WhatsApp Calling API:** Inbound calling is free from Meta but requires a ≥2,000 daily messaging-tier WABA; currently implemented via official Cloud API webhook for text triage.
- **Emergency Numbers:** `999` and `16263` have no public APIs — Level 3 alerts advise immediate manual dialing and raise live operator dashboard alerts.
