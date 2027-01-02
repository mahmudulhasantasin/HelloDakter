from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]
DEFAULT_ENV_FILE = ROOT_DIR / ".env"


class Settings(BaseSettings):
    app_name: str = "HelloDakter API"
    app_env: str = "development"
    secret_key: str = "dev-only-change-in-production-hellodakter-secret-key"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 720

    database_url: str = f"sqlite:///{(ROOT_DIR / 'hellodakter.db').as_posix()}"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.1-flash-lite-preview"
    gemini_fallback_model: str = "gemini-3-flash-preview"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    ai_timeout_seconds: float = 20.0

    piper_model_path: str = str(ROOT_DIR / "data" / "models" / "piper-bn" / "bn_BD-google-medium.onnx")

    whatsapp_verify_token: str = "hellodakter-verify-token"
    whatsapp_access_token: str = ""
    whatsapp_phone_number_id: str = ""

    model_config = SettingsConfigDict(
        env_file=str(DEFAULT_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def resolved_piper_model_path(self) -> Path:
        p = Path(self.piper_model_path)
        if not p.is_absolute():
            p = (ROOT_DIR / "backend" / p).resolve()
        return p


@lru_cache
def get_settings() -> Settings:
    return Settings()
