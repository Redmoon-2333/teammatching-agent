import httpx
import pytest
import respx

from app.agent.tools.match_projects import make_match_projects_tool


@pytest.mark.asyncio
async def test_match_projects_with_explanations():
    with respx.mock(base_url="http://java:8080") as mock:
        mock.get("/project/match").mock(
            return_value=httpx.Response(
                200,
                json={
                    "success": True, "code": 200, "message": "ok",
                    "data": [
                        {"projectId": 7, "name": "推荐系统", "belongTrack": "大创",
                         "projectIntro": "做电商推荐", "roleSummaries": [
                             {"role": "后端", "memberQuota": 2, "currentMembers": 0}]},
                    ],
                },
            )
        )
        tool = make_match_projects_tool(token="t", base_url="http://java:8080")
        result = await tool.ainvoke({})
        assert "推荐系统" in result
        assert "后端" in result


@pytest.mark.asyncio
async def test_match_projects_empty():
    with respx.mock(base_url="http://java:8080") as mock:
        mock.get("/project/match").mock(
            return_value=httpx.Response(
                200, json={"success": True, "code": 200, "message": "ok", "data": []}
            )
        )
        tool = make_match_projects_tool(token="t", base_url="http://java:8080")
        result = await tool.ainvoke({})
        assert "暂无" in result or "未匹配" in result
