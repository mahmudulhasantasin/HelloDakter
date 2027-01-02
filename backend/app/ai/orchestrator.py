from dataclasses import dataclass, field

from app.ai.knowledge import retrieve_guidance
from app.ai.prompts import SYSTEM_PROMPT, build_user_prompt
from app.ai.providers import generate_structured_triage
from app.ai.safety import (
    filter_ai_output,
    get_emergency_script,
    get_safe_medication_refusal,
    run_pre_safety_check,
)


@dataclass
class OrchestrationResult:
    reply: str
    triage_level: int
    detected_dialect: str
    normalized_text: str
    symptoms: list[str] = field(default_factory=list)
    red_flags: list[str] = field(default_factory=list)
    duration_text: str = ""
    risk_group: str = "general"
    recommended_action: str = ""
    clarification_needed: bool = False
    summary_bn: str = ""
    summary_en: str = ""
    ai_provider: str = ""
    ai_model: str = ""
    latency_ms: float = 0.0
    safety_blocked_reason: str | None = None
    audit_events: list[tuple[str, str, str]] = field(default_factory=list)  # (type, severity, detail)


async def run_triage_turn(
    user_message: str,
    language_hint: str,
    history_lines: list[str],
) -> OrchestrationResult:
    """Execute full HelloDakter safety-first AI triage pipeline.

    1. Deterministic Red-Flag Rule Engine (BEFORE LLM!)
    2. If Level 3 emergency -> return pre-verified script instantly (0 hallucination risk).
    3. Retrieve curated WHO/DGHS primary-care snippets (RAG).
    4. Single structured LLM JSON call (Gemini Flash -> Groq fallback).
    5. Output Safety Filter blocking dosages / Rx / confirmed diagnoses.
    """
    pre = run_pre_safety_check(user_message, language_hint)
    target_lang = pre.detected_dialect if pre.detected_dialect in ("bn", "ctg", "en") else language_hint
    audit_events: list[tuple[str, str, str]] = []

    if pre.is_emergency:
        audit_events.append(
            ("red_flag_triggered", "critical", f"Deterministic red flags detected: {', '.join(pre.red_flags)}")
        )
        reply = get_emergency_script(target_lang, pre.red_flags)
        return OrchestrationResult(
            reply=reply,
            triage_level=3,
            detected_dialect=pre.detected_dialect,
            normalized_text=pre.normalized_text,
            symptoms=pre.symptoms or pre.red_flags,
            red_flags=pre.red_flags,
            risk_group="emergency",
            recommended_action="Call 999 or 16263 (Shastho Batayon) immediately / go to nearest ER.",
            summary_bn=f"জরুরি রেড-ফ্ল্যাগ লক্ষণ ({', '.join(pre.red_flags)}) শনাক্ত হয়েছে। দ্রুত 999/16263 ও হাসপাতালের জরুরি বিভাগে যাওয়ার নির্দেশ দেওয়া হয়েছে।",
            summary_en=f"Emergency red flags detected ({', '.join(pre.red_flags)}). Caller advised to contact 999/16263 and seek immediate ER care.",
            ai_provider="safety_rule_engine",
            ai_model="deterministic-v1",
            latency_ms=0.5,
            audit_events=audit_events,
        )

    rag_snippets = retrieve_guidance(pre.symptoms, f"{user_message} {pre.normalized_text}", language=target_lang)
    user_prompt = build_user_prompt(
        user_message=user_message,
        normalized_text=pre.normalized_text,
        target_language=target_lang,
        history_lines=history_lines,
        rag_snippets=rag_snippets,
        triage_floor=pre.triage_floor,
        asks_for_medication=pre.asks_for_medication,
    )

    try:
        llm = await generate_structured_triage(SYSTEM_PROMPT, user_prompt)
    except Exception as exc:
        audit_events.append(("api_error", "warning", str(exc)))
        if pre.asks_for_medication:
            return OrchestrationResult(
                reply=get_safe_medication_refusal(target_lang),
                triage_level=max(pre.triage_floor, 2),
                detected_dialect=pre.detected_dialect,
                normalized_text=pre.normalized_text,
                symptoms=pre.symptoms,
                recommended_action="Consult a licensed doctor or call 16263.",
                summary_bn="কলার ওষুধ/ডোজ চেয়েছিলেন; AI API ব্যর্থ হওয়ায় নিরাপদ প্রত্যাখ্যান বার্তা পাঠানো হয়েছে।",
                summary_en="Caller requested medication/dosage; safe refusal returned while AI provider was unavailable.",
                ai_provider="safety_rule_engine",
                ai_model="fallback-refusal",
                latency_ms=1.0,
                safety_blocked_reason="medication_request_policy",
                audit_events=audit_events,
            )
        raise

    data = llm.data
    raw_reply = str(data.get("reply") or "").strip()
    if not raw_reply:
        raise RuntimeError(f"AI provider {llm.provider} returned an empty reply")

    safe_reply, blocked_reason = filter_ai_output(raw_reply, target_lang)
    if blocked_reason:
        audit_events.append(("output_blocked", "warning", f"Output safety filter blocked response ({blocked_reason})"))
    elif pre.asks_for_medication:
        audit_events.append(("output_blocked", "info", "Medication/dosage request handled safely with refusal guidance"))

    try:
        model_triage = int(data.get("triage_level", pre.triage_floor))
    except (TypeError, ValueError):
        model_triage = pre.triage_floor
    triage_level = max(pre.triage_floor, min(3, max(1, model_triage)))

    if triage_level == 3:
        audit_events.append(("red_flag_triggered", "critical", "Model escalated conversation to Level 3 Emergency"))

    merged_symptoms = list(dict.fromkeys([*pre.symptoms, *[str(s) for s in (data.get("symptoms") or []) if s]]))

    return OrchestrationResult(
        reply=safe_reply,
        triage_level=triage_level,
        detected_dialect=pre.detected_dialect,
        normalized_text=pre.normalized_text,
        symptoms=merged_symptoms,
        red_flags=pre.red_flags,
        duration_text=str(data.get("duration_text") or "")[:120],
        risk_group=str(data.get("risk_group") or "general")[:80],
        recommended_action=str(data.get("recommended_action") or ""),
        clarification_needed=bool(data.get("clarification_needed", False)),
        summary_bn=str(data.get("summary_bn") or ""),
        summary_en=str(data.get("summary_en") or ""),
        ai_provider=llm.provider,
        ai_model=llm.model,
        latency_ms=llm.latency_ms,
        safety_blocked_reason=blocked_reason,
        audit_events=audit_events,
    )
