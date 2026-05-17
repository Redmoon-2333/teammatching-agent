import httpx
import pytest
import respx
from langchain_core.messages import AIMessage

from app.config import get_settings


class _FakeLLM:
    def __init__(self, responses: list):
        self._responses = list(responses)

    def bind_tools(self, _tools):
        return self

    async def ainvoke(self, _msgs):
        return self._responses.pop(0)


class _FakeSettings:
    teammatching_base_url = "http://java:8080"
    llm_base_url = "https://api.deepseek.com/v1"
    llm_api_key = "sk-test"
    llm_model = "deepseek-chat"
    llm_temperature = 0.3
    llm_max_tokens = 2048


@pytest.mark.asyncio
async def test_run_agent_calls_search_then_replies(monkeypatch):
    from app.agent import graph as graph_module
    from app.config import get_settings

    monkeypatch.setattr("app.agent.graph.get_settings", lambda: _FakeSettings())
    monkeypatch.setattr(graph_module, "build_llm", lambda: _FakeLLM([
        AIMessage(content="", tool_calls=[
            {"name": "search_projects", "args": {"keyword": "ai", "track": ""}, "id": "1"}
        ]),
        AIMessage(content="为你找到以下项目..."),
    ]))

    with respx.mock(base_url="http://java:8080") as mock:
        mock.get("/project/list").mock(
            return_value=httpx.Response(
                200,
                json={"success": True, "code": 200, "message": "ok", "data": [
                    {"projectId": 1, "name": "AI 校园助手", "belongTrack": "大创"},
                ]},
            )
        )
        reply = await graph_module.run_agent(message="找 AI 项目", token="t")
    assert "为你找到" in reply
