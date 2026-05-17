import httpx
import pytest
import respx

from app.clients.teammatching import TeamMatchingClient
from app.core.exceptions import BusinessAPIError, UnauthorizedError, UpstreamUnavailable


@pytest.fixture
def base_url():
    return "http://java:8080"


@pytest.mark.asyncio
async def test_get_data_returns_data_field(base_url):
    with respx.mock(base_url=base_url) as mock:
        mock.get("/user/profile").mock(
            return_value=httpx.Response(
                200,
                json={"success": True, "code": 200, "message": "ok", "data": {"userId": 42, "nickname": "Mira"}},
            )
        )
        async with TeamMatchingClient(token="t", base_url=base_url) as c:
            data = await c.get_profile()
        assert data == {"userId": 42, "nickname": "Mira"}


@pytest.mark.asyncio
async def test_business_failure_raises(base_url):
    with respx.mock(base_url=base_url) as mock:
        mock.get("/project/match").mock(
            return_value=httpx.Response(
                200,
                json={"success": False, "code": 30001, "message": "未完成画像", "data": None},
            )
        )
        async with TeamMatchingClient(token="t", base_url=base_url) as c:
            with pytest.raises(BusinessAPIError) as e:
                await c.match_projects()
        assert e.value.code == 30001


@pytest.mark.asyncio
async def test_401_raises_unauthorized(base_url):
    with respx.mock(base_url=base_url) as mock:
        mock.get("/user/profile").mock(
            return_value=httpx.Response(
                401,
                json={"success": False, "code": 401, "message": "令牌已失效，请重新登录"},
            )
        )
        async with TeamMatchingClient(token="t", base_url=base_url) as c:
            with pytest.raises(UnauthorizedError):
                await c.get_profile()


@pytest.mark.asyncio
async def test_5xx_retried_then_fails(base_url):
    with respx.mock(base_url=base_url) as mock:
        route = mock.get("/project/list").mock(return_value=httpx.Response(503))
        async with TeamMatchingClient(token="t", base_url=base_url) as c:
            with pytest.raises(UpstreamUnavailable):
                await c.search_projects(keyword="ai")
        assert route.call_count == 3  # 原始 1 次 + 重试 2 次


@pytest.mark.asyncio
async def test_search_projects_passes_query_params(base_url):
    with respx.mock(base_url=base_url) as mock:
        route = mock.get("/project/list").mock(
            return_value=httpx.Response(
                200,
                json={"success": True, "code": 200, "message": "ok", "data": []},
            )
        )
        async with TeamMatchingClient(token="t", base_url=base_url) as c:
            await c.search_projects(keyword="ai", track="大创", sort="latest", page=1, size=10)
        sent = route.calls.last.request
        assert sent.url.params["keyword"] == "ai"
        assert sent.url.params["track"] == "大创"
        assert sent.url.params["sort"] == "latest"


@pytest.mark.asyncio
async def test_authorization_header_attached(base_url):
    with respx.mock(base_url=base_url) as mock:
        route = mock.get("/user/profile").mock(
            return_value=httpx.Response(
                200, json={"success": True, "code": 200, "message": "ok", "data": {}}
            )
        )
        async with TeamMatchingClient(token="abc.def.ghi", base_url=base_url) as c:
            await c.get_profile()
        assert route.calls.last.request.headers["authorization"] == "Bearer abc.def.ghi"
