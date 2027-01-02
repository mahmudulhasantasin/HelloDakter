import json
import re
import time
from dataclasses import dataclass

import httpx

from app.core.config import get_settings
from app.core.logging import logger


@dataclass
class LLMResult:
    data: dict
    provider: str
    model: str
    latency_ms: float


def _parse_json_response(raw_text: str) -> dict:
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)


async def call_gemini(system_prompt: str, user_prompt: str, model_override: str | None = None) -> LLMResult:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    model = model_override or settings.gemini_model
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 1500,
            "responseMimeType": "application/json",
        },
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": settings.gemini_api_key,
    }

    t0 = time.perf_counter()
    async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        body = resp.json()

    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    text = body["candidates"][0]["content"]["parts"][0]["text"]
    parsed = _parse_json_response(text)
    return LLMResult(data=parsed, provider="gemini", model=model, latency_ms=latency_ms)


async def call_groq(system_prompt: str, user_prompt: str) -> LLMResult:
    settings = get_settings()
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured")

    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = {
        "model": settings.groq_model,
        "temperature": 0.2,
        "max_tokens": 600,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.groq_api_key}",
    }

    t0 = time.perf_counter()
    async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        body = resp.json()

    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    text = body["choices"][0]["message"]["content"]
    parsed = _parse_json_response(text)
    return LLMResult(data=parsed, provider="groq", model=settings.groq_model, latency_ms=latency_ms)


async def generate_structured_triage(system_prompt: str, user_prompt: str) -> LLMResult:
    """Try primary Gemini Flash provider, then Groq fallback. Never return fake AI output."""
    errors: list[str] = []
    settings = get_settings()

    if settings.gemini_api_key:
        candidates = list(
            dict.fromkeys(
                [
                    settings.gemini_model,
                    settings.gemini_fallback_model,
                    "gemini-flash-lite-latest",
                ]
            )
        )
        candidates = [c for c in candidates if c]
        for model in candidates:
            try:
                return await call_gemini(system_prompt, user_prompt, model_override=model)
            except Exception as exc:
                logger.warning(f"Gemini call failed ({model}): {type(exc).__name__}: {exc}")
                errors.append(f"gemini({model}): {type(exc).__name__}")

    if settings.groq_api_key:
        try:
            return await call_groq(system_prompt, user_prompt)
        except Exception as exc:
            logger.warning(f"Groq fallback failed: {type(exc).__name__}: {exc}")
            errors.append(f"groq: {type(exc).__name__}")

    raise RuntimeError(f"All configured AI providers failed ({'; '.join(errors) or 'no API keys configured'})")
