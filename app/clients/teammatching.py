from __future__ import annotations

import asyncio
from typing import Any

import httpx

from app.core.exceptions import BusinessAPIError, ForbiddenError, UnauthorizedError, UpstreamUnavailable
from app.core.trace import get_request_id

_RETRY_BACKOFFS = (0.5, 1.5)


class TeamMatchingClient:
    def __init__(self, *, token: str | None, base_url: str, timeout: float = 30.0,
                 request_id: str | None = None) -> None:
        self._base_url = base_url.rstrip("/")
        headers: dict[str, str] = {"Accept": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if not request_id:
            request_id = get_request_id()
        if request_id:
            headers["X-Request-Id"] = request_id
        self._client = httpx.AsyncClient(base_url=self._base_url, headers=headers, timeout=timeout)

    async def __aenter__(self) -> "TeamMatchingClient":
        return self

    async def __aexit__(self, *exc_info: Any) -> None:
        await self._client.aclose()

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        last_status: int | None = None
        for attempt, backoff in enumerate((0.0,) + _RETRY_BACKOFFS):
            if backoff:
                await asyncio.sleep(backoff)
            try:
                resp = await self._client.request(method, path, **kwargs)
            except httpx.TransportError:
                if attempt == len(_RETRY_BACKOFFS):
                    raise UpstreamUnavailable("后端连接失败")
                continue
            last_status = resp.status_code
            if resp.status_code == 401:
                raise UnauthorizedError(401, _safe_json(resp).get("message", "未授权"))
            if resp.status_code == 403:
                raise ForbiddenError(403, _safe_json(resp).get("message", "权限不足"))
            if 500 <= resp.status_code < 600:
                if attempt == len(_RETRY_BACKOFFS):
                    raise UpstreamUnavailable(f"后端返回 {resp.status_code}", last_status=resp.status_code)
                continue
            body = _safe_json(resp)
            if not body.get("success", False):
                raise BusinessAPIError(int(body.get("code") or resp.status_code), body.get("message") or "业务错误")
            return body.get("data") or {}
        raise UpstreamUnavailable("重试耗尽", last_status=last_status)

    async def get_profile(self) -> dict[str, Any]:
        return await self._request("GET", "/user/profile")

    async def match_projects(self) -> list[dict[str, Any]] | dict[str, Any]:
        return await self._request("GET", "/project/match")

    async def search_projects(self, *, keyword: str = "", track: str = "", role: str = "",
                              sort: str = "latest", page: int = 1, size: int = 10) -> Any:
        params = {k: v for k, v in {
            "keyword": keyword, "track": track, "role": role,
            "sort": sort, "page": page, "size": size,
        }.items() if v not in ("", None)}
        return await self._request("GET", "/project/list", params=params)


def _safe_json(resp: httpx.Response) -> dict[str, Any]:
    try:
        return resp.json()
    except Exception:
        return {}
