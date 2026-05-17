import os
import pytest
from pydantic import ValidationError


def test_settings_loads_from_env(monkeypatch):
    monkeypatch.setenv("TEAMMATCHING_BASE_URL", "http://java:8080")
    monkeypatch.setenv("LLM_API_KEY", "sk-test")
    monkeypatch.setenv("LLM_BASE_URL", "https://api.deepseek.com/v1")
    monkeypatch.setenv("LLM_MODEL", "deepseek-chat")

    from app.config import Settings
    s = Settings()

    assert s.teammatching_base_url == "http://java:8080"
    assert s.llm_api_key == "sk-test"
    assert s.llm_base_url == "https://api.deepseek.com/v1"
    assert s.llm_model == "deepseek-chat"
    assert s.llm_temperature == 0.3
    assert s.app_port == 8000


def test_settings_strips_trailing_slash(monkeypatch):
    monkeypatch.setenv("TEAMMATCHING_BASE_URL", "http://java:8080/")
    monkeypatch.setenv("LLM_API_KEY", "sk-test")

    from app.config import Settings
    s = Settings()
    assert s.teammatching_base_url == "http://java:8080"


def test_settings_missing_llm_api_key_raises(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    from app.config import Settings
    with pytest.raises(ValidationError):
        Settings()
