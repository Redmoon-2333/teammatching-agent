from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    teammatching_base_url: str = Field(...)
    teammatching_timeout_seconds: float = Field(default=30.0)

    llm_provider: str = Field(default="deepseek")
    llm_base_url: str = Field(default="https://api.deepseek.com/v1")
    llm_api_key: str = Field(...)
    llm_model: str = Field(default="deepseek-chat")
    llm_temperature: float = Field(default=0.3)
    llm_max_tokens: int = Field(default=2048)

    app_host: str = Field(default="0.0.0.0")
    app_port: int = Field(default=8000)
    log_level: str = Field(default="INFO")

    @field_validator("teammatching_base_url")
    @classmethod
    def _strip_trailing_slash(cls, v: str) -> str:
        return v.rstrip("/")


@lru_cache
def get_settings() -> Settings:
    return Settings()
