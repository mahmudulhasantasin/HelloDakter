import io
import wave
from threading import Lock

from app.core.config import get_settings
from app.core.logging import logger

_voice_lock = Lock()
_piper_voice = None
_load_error: str | None = None


def _load_piper():
    global _piper_voice, _load_error
    if _piper_voice is not None:
        return _piper_voice
    if _load_error is not None:
        return None

    with _voice_lock:
        if _piper_voice is not None:
            return _piper_voice
        settings = get_settings()
        model_path = settings.resolved_piper_model_path
        if not model_path.exists():
            _load_error = f"Piper model not found at {model_path}"
            logger.warning(_load_error)
            return None
        try:
            try:
                from piper_tts import PiperVoice  # type: ignore
            except ImportError:
                from piper import PiperVoice  # type: ignore

            _piper_voice = PiperVoice.load(str(model_path))
            logger.info(f"Loaded Piper BN TTS model from {model_path}")
            return _piper_voice
        except Exception as exc:
            _load_error = f"Failed to load Piper voice: {exc}"
            logger.warning(_load_error)
            return None


def is_tts_available() -> bool:
    settings = get_settings()
    return settings.resolved_piper_model_path.exists()


def synthesize_wav(text: str) -> bytes:
    """Synthesize spoken Bengali audio locally using Piper bn_BD-google-medium."""
    voice = _load_piper()
    if voice is None:
        raise RuntimeError(_load_error or "Piper TTS model unavailable")

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav_file:
        if hasattr(voice, "synthesize_wav"):
            voice.synthesize_wav(text, wav_file)
        else:
            voice.synthesize(text, wav_file)
    return buf.getvalue()
