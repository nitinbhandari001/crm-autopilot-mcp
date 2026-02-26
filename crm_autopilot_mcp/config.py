"""Configuration loaded from environment variables."""
from __future__ import annotations
from dataclasses import dataclass, field
import logging
import os
import structlog
from dotenv import load_dotenv

load_dotenv(override=False)


@dataclass(frozen=True)
class Settings:
    hubspot_access_token: str = field(default="")
    groq_api_key: str = field(default="")
    gemini_api_key: str = field(default="")
    openrouter_api_key: str = field(default="")
    ai_provider: str = field(default="groq")
    ai_fallback_enabled: bool = field(default=True)
    log_level: str = field(default="INFO")

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            hubspot_access_token=os.getenv("HUBSPOT_ACCESS_TOKEN", ""),
            groq_api_key=os.getenv("GROQ_API_KEY", ""),
            gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
            openrouter_api_key=os.getenv("OPENROUTER_API_KEY", ""),
            ai_provider=os.getenv("AI_PROVIDER", "groq"),
            ai_fallback_enabled=os.getenv("AI_FALLBACK_ENABLED", "true").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )


_settings: Settings | None = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings.from_env()
    return _settings


def configure_logging(level: str = "INFO") -> None:
    numeric = getattr(logging, level.upper(), logging.INFO)
    structlog.configure(
        wrapper_class=structlog.make_filtering_bound_logger(numeric),
        processors=[
            structlog.stdlib.add_log_level,
            structlog.stdlib.add_logger_name,
            structlog.dev.ConsoleRenderer(),
        ],
    )
