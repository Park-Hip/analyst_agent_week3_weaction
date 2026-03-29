from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}

    with path.open("r", encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle) or {}

    if not isinstance(loaded, dict):
        return {}
    return loaded


class Settings(BaseSettings):
    environment: str = Field(default="development")
    log_level: str = Field(default="INFO")
    app_name: str = Field(default="Data Analyst Agent")

    groq_api_key: str | None = Field(default=None)
    mem0_api_key: str | None = Field(default=None)

    langfuse_secret_key: str = Field(default="")
    langfuse_public_key: str = Field(default="")
    langfuse_host: str = Field(default="http://localhost:3000")
    langfuse_base_url: str = Field(default="http://localhost:3000")

    qdrant_url: str = Field(default="http://localhost:6333")
    qdrant_api_key: str = Field(default="")

    config_yaml: dict[str, Any] = {}
    prompts_yaml: dict[str, Any] = {}

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


def load_settings() -> Settings:
    loaded = Settings()
    
    loaded.config_yaml = _load_yaml(PROJECT_ROOT / "config" / "settings.yaml")
    loaded.prompts_yaml = _load_yaml(PROJECT_ROOT / "config" / "prompts.yaml")

    return loaded


settings = load_settings()
