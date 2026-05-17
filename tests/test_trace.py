import os
import httpx
import pytest
import respx
from fastapi.testclient import TestClient

os.environ.setdefault("TEAMMATCHING_BASE_URL", "http://localhost:8080")
os.environ.setdefault("LLM_API_KEY", "sk-test")

from app.main import create_app


def test_request_id_response_header_when_missing():
    client = TestClient(create_app())
    r = client.get("/agent/health")
    assert "x-request-id" in {k.lower() for k in r.headers.keys()}
    assert len(r.headers["x-request-id"]) >= 16


def test_request_id_passes_through():
    client = TestClient(create_app())
    r = client.get("/agent/health", headers={"X-Request-Id": "trace-abc-123"})
    assert r.headers["x-request-id"] == "trace-abc-123"


@pytest.mark.asyncio
async def test_client_propagates_request_id_from_contextvar():
    from app.clients.teammatching import TeamMatchingClient
    from app.core.trace import set_request_id
    set_request_id("trace-xyz")
    with respx.mock(base_url="http://java:8080") as mock:
        route = mock.get("/user/profile").mock(
            return_value=httpx.Response(
                200, json={"success": True, "code": 200, "message": "ok", "data": {}}
            )
        )
        async with TeamMatchingClient(token="t", base_url="http://java:8080") as c:
            await c.get_profile()
        assert route.calls.last.request.headers["x-request-id"] == "trace-xyz"
