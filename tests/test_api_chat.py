import os
import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("TEAMMATCHING_BASE_URL", "http://localhost:8080")
os.environ.setdefault("LLM_API_KEY", "sk-test")

from app.main import create_app


@pytest.fixture
def client():
    return TestClient(create_app())


def test_health(client):
    r = client.get("/agent/health")
    assert r.status_code == 200
    assert r.json()["data"]["status"] == "UP"


def test_chat_requires_authorization(client):
    r = client.post("/agent/chat", json={"message": "hi"})
    assert r.status_code == 401


def test_chat_with_token(client, monkeypatch):
    async def fake_run_agent(*, message: str, token: str) -> str:
        return f"echo: {message}"

    from app.api import routes
    monkeypatch.setattr(routes, "run_agent", fake_run_agent)

    r = client.post("/agent/chat",
                    json={"message": "hello"},
                    headers={"Authorization": "Bearer fake"})
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert body["data"]["reply"] == "echo: hello"
