import httpx
import pytest
import respx

from app.agent.tools.get_profile import make_get_profile_tool


@pytest.mark.asyncio
async def test_get_profile_summary():
    with respx.mock(base_url="http://java:8080") as mock:
        mock.get("/user/profile").mock(
            return_value=httpx.Response(
                200,
                json={
                    "success": True, "code": 200, "message": "ok",
                    "data": {
                        "userId": 1, "nickname": "Mira", "major": "软件工程",
                        "grade": "大二", "techStack": "Java,Spring,React",
                        "personalIntro": "热爱后端开发", "authStatus": 1,
                    },
                },
            )
        )
        tool = make_get_profile_tool(token="t", base_url="http://java:8080")
        result = await tool.ainvoke({})
        assert "Mira" in result
        assert "软件工程" in result
        assert "Java" in result
