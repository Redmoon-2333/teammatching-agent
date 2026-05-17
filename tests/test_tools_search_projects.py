import httpx
import pytest
import respx

from app.agent.tools.search_projects import make_search_projects_tool


@pytest.mark.asyncio
async def test_search_projects_tool_returns_summary():
    with respx.mock(base_url="http://java:8080") as mock:
        mock.get("/project/list").mock(
            return_value=httpx.Response(
                200,
                json={
                    "success": True, "code": 200, "message": "ok",
                    "data": [
                        {"projectId": 1, "name": "AI 校园助手", "belongTrack": "大创",
                         "projectIntro": "用 LLM 做校园问答", "deadlineRecruit": "2026-12-31T00:00:00.000Z"},
                        {"projectId": 2, "name": "图像分割", "belongTrack": "挑战杯",
                         "projectIntro": "医学图像分割", "deadlineRecruit": "2026-08-01T00:00:00.000Z"},
                    ],
                },
            )
        )
        tool = make_search_projects_tool(token="t", base_url="http://java:8080")
        result = await tool.ainvoke({"keyword": "ai", "track": ""})
        assert "AI 校园助手" in result
        assert "图像分割" in result
        assert "大创" in result


@pytest.mark.asyncio
async def test_search_projects_tool_empty():
    with respx.mock(base_url="http://java:8080") as mock:
        mock.get("/project/list").mock(
            return_value=httpx.Response(
                200, json={"success": True, "code": 200, "message": "ok", "data": []}
            )
        )
        tool = make_search_projects_tool(token="t", base_url="http://java:8080")
        result = await tool.ainvoke({"keyword": "不存在", "track": ""})
        assert "未找到" in result
