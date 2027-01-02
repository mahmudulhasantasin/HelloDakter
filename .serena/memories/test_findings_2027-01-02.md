# Machine Test Findings — 2027-01-02 (user's Windows 11 laptop)

Verified by actually running tests (not just reading the plan). Temp test dir: `%LOCALAPPDATA%\Temp\opencode\hd-audio-test\` (venv, Piper model, adb copy live there — may be cleaned; treat as scratch, not project deps).

## PASS (proven working on this machine)
- Python 3.14.4 present; FastAPI, uvicorn, onnxruntime, websockets already installed.
- Wheels exist for Python 3.14: `sounddevice`, `piper-tts`, `PyAudioWPatch`, `faster-whisper` (+torch), `silero-vad` — no venv downgrade needed for these.
- Mic recording works (Realtek Microphone Array, WASAPI/MME).
- **Loopback (playback) capture works with PyAudioWPatch** — device appears as `Speakers (Realtek(R) Audio) [Loopback]`, tone captured at RMS 0.144. **sounddevice FAILS loopback** (no loopback param in WasapiSettings; output-as-input = invalid channels). → phone-bridge caller-audio capture MUST use PyAudioWPatch, not sounddevice.
- Piper BN TTS works: `bn_BD-google-medium.onnx` (73 MB) synthesized Bengali speech fine (3.07s @ 22050 Hz test).
- TinyASR `models/bn.tzf.gz` exists on HF (34.2 MB); Gemini/Groq endpoints reachable (401/403 without key = network OK).
- Phone Link app installed; Intel Bluetooth radio OK.
- adb from Google platform-tools downloads and runs (v37.0.3) — copy currently only in temp dir above; install permanently for phone-bridge work.

## FAIL / BLOCKED at test time (current state, expected pre-Phase-0)
- No Android phone Bluetooth-paired → no Hands-Free audio endpoint exists yet. Live HFP call test NOT done. Only stale disconnected headsets (A9 Pro, R1805) in BT list.
- Wireless ADB caller-ID untested — phone not connected (`adb devices` empty).
- VB-Cable NOT installed. MacroDroid auto-answer untested (needs phone).
- TinyASR inference BLOCKED: no prebuilt Windows binary (GitHub releases 404), Rust/cargo NOT installed. Options: install Rust toolkit once, or use Groq Whisper API (free key) / faster-whisper for Phase 1A.
- No Gemini/Groq API keys in env — LLM & Whisper API tests pending free keys.
- `Chittagonian.xlsx` NOT found on machine (Desktop/Downloads/Documents searched).

## Plan risks confirmed by tests (see IDEA_PLAN.md)
1. Bluetooth HFP + VB-Cable routing is the #1 gate: define device routing table (Hands-Free loopback IN via PyAudioWPatch, VB-Cable playback → default comm mic) and pass an echo test in Phase 0 before building anything else.
2. Architecture: run STT/TTS + FastAPI locally on the bridge laptop for demo reliability; Render Free (15-min sleep, 512 MB) only for dashboard/WhatsApp webhook. Audio → Render round-trip adds cold-start/latency risk.
3. Pipeline latency: symptom-extractor LLM call + answer LLM call will likely exceed the <3s turn target. Prefer single LLM call returning structured JSON, or rule-based extractor.
4. Phase order: backend/safety (Phase 2 in plan) is needed before Phase 1A "full pipeline" test — build local MVP (even template answers) first, then bridge.
5. TinyASR RAM is ~120 MiB (plan says ~46 MB) — do not co-host with FastAPI+Piper on Render Free.

## Next physical steps (user must do with phone in hand)
1. Pair Android phone via Bluetooth/Phone Link; confirm Windows Sound shows Hands-Free mic/speaker.
2. Real call button-phone → Android number, answer via Phone Link, verify laptop mic/speaker routing.
3. Enable Wireless Debugging on phone; then `adb` caller-ID (`dumpsys telephony.registry`) test.
