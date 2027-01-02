# Suggested Commands (HelloDakter)

No project code exists yet — build/test commands will be added here as the codebase lands. Environment facts below are verified on the dev laptop (2027-01-02, see `mem:test_findings_2027-01-02`).

## Environment
- Windows 11, Python 3.14.4 (`C:\Users\tasin\AppData\Local\Programs\Python\Python314\python.exe`)
- Prompt/shell: PowerShell 7 (`pwsh`). Use `python -m pip ...`, packages land in Python314 Scripts (already on PATH).
- Serena MCP: configured in repo `opencode.json`; binary at `C:\Users\tasin\.local\bin\serena.exe` (uv tool, Python 3.13 managed by uv). Installed via `uv tool install -p 3.13 "serena-agent @ git+https://github.com/oraios/serena"` — PyPI stable 2.1.0 lacks the `opencode` context, git main (2.1.1.dev0) has it. uv itself installed via `pip install uv`.

## Audio (phone bridge — proven libraries for Python 3.14)
- Capture: **PyAudioWPatch** (WASAPI loopback; WASAPI devices are native-rate only — open streams at device defaultSampleRate, e.g. 48000, not 16000).
- Playback/mic: `sounddevice` is fine for plain record/play, NOT loopback.
- TTS BN: `piper-tts` + voice `bn_BD-google-medium.onnx` from `rhasspy/piper-voices` (`bn/bn_BD/google/medium/`).
- Scratch test venv used during verification: `%LOCALAPPDATA%\Temp\opencode\hd-audio-test\` (contains sounddevice, PyAudioWPatch, piper-tts, adb copy, piper-bn model) — recreate in project venv for real work, don't depend on temp.

## Not yet installed (Phase 0 tasks)
- VB-Cable (free VB-Audio) — admin install.
- Android platform-tools (`adb`) permanently — download from Google, add to PATH or project `phone-bridge/`.
- Rust/cargo — only if building TinyASR locally; alternative STT: Groq Whisper API (needs free `GROQ_API_KEY`) or `faster-whisper` pip package.

## To be defined when code lands
- Backend: `uvicorn` run command, requirements pinned install command.
- Phone bridge: `phone-bridge/` run commands (adb watcher + audio bridge).
- Tests/lint/format commands.
- Render deploy command (`render.yaml` per plan folder structure).

## Datasets (local)
- Chittagonian corpus already downloaded+extracted: `data/chittagonian-corpus/extracted/Dataset/` (`Speech/{training,validation,test}` + `Chittagonian_translated.xlsx`) — gitignored, do not commit. Re-download if needed with browser User-Agent curl (Mendeley Cloudflare blocks plain curl): details in `mem:datasets`.
- BanglaMix on HF is 15.58 GB total — fetch only needed dialect subset (datasets-server rows filter), don't pull whole archive blindly.

When adding code, update this memory with the exact working commands (verify by running them).
