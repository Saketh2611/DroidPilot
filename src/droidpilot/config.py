from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ollama_url: str = Field(default="http://localhost:11434", alias="OLLAMA_URL")
    ollama_model: str = Field(default="qwen2.5:1.5b", alias="OLLAMA_MODEL")
    max_steps: int = Field(default=20, alias="DROIDPILOT_MAX_STEPS")
    screenshot_dir: str = Field(default="./screenshots", alias="DROIDPILOT_SCREENSHOT_DIR")
    device_id: str | None = Field(default=None, alias="DROIDPILOT_DEVICE_ID")
    confirmation_mode: bool = Field(default=True, alias="DROIDPILOT_CONFIRMATION_MODE")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

settings = Settings()


def ensure_dirs() -> None:
    Path(settings.screenshot_dir).mkdir(parents=True, exist_ok=True)
