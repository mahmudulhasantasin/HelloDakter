# HelloDakter — Agent Instructions (auto-loaded by OpenCode)

## Project context
- Full plan: `IDEA_PLAN.md` (source of truth). Core memory `.serena/memories/core.md` is auto-loaded via `instructions` in `opencode.json`.
- Never diagnose or prescribe medicine/dosage. This is a triage & guidance assistant, not a doctor (see core memory safety section).

## Auto Serena workflow (do this at the start of coding tasks)
1. Call Serena `initial_instructions`, take the session id from it.
2. Via `serena_repl` (`s` facades): read `mem:test_findings_2027-01-02` and `mem:suggested_commands` when relevant to the task.
3. Prefer Serena semantic tools for code (`s.fs` find/list/read, `s.lsp` symbol search/overview/references, `s.edit` symbol edits) over raw grep/full-file reads.
4. After significant decisions, findings, or completed setup steps: persist them with `s.mem.write_memory` / `s.mem.edit_memory` (or edit the `.md` file directly). Update `mem:core` status instead of duplicating facts elsewhere.
5. If Serena is unavailable on this machine (tool missing/error), do not block: continue with built-in tools; core memory is still in context via `instructions`.

## Key environment facts
- Windows 11 + PowerShell 7, Python 3.14.4. Audio loopback capture: PyAudioWPatch (sounddevice cannot loopback) — details in `mem:test_findings_2027-01-02`.
- Serena binary: `C:\Users\tasin\.local\bin\serena.exe` (see `opencode.json`).
