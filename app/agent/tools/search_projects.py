from __future__ import annotations

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field

from app.clients.teammatching import TeamMatchingClient


class SearchProjectsInput(BaseModel):
    keyword: str = Field(default="", description="项目关键词，如 AI、图像、小程序")
    track: str = Field(default="", description="赛道：大创 / 挑战杯 / 互联网+ / 其他")


def make_search_projects_tool(*, token: str, base_url: str) -> StructuredTool:
    async def _run(keyword: str = "", track: str = "") -> str:
        async with TeamMatchingClient(token=token, base_url=base_url) as c:
            data = await c.search_projects(keyword=keyword, track=track, sort="latest", size=10)
        items = data if isinstance(data, list) else (data.get("list") or data.get("records") or [])
        if not items:
            return "未找到匹配项目。"
        lines = []
        for p in items[:10]:
            name = p.get("name", "(无名)")
            track_v = p.get("belongTrack", "未分类")
            intro = (p.get("projectIntro") or "")[:60]
            deadline = p.get("deadlineRecruit", "")
            lines.append(f"- [{p.get('projectId')}] {name}（{track_v}） 截止 {deadline}\n  {intro}")
        return "找到以下项目：\n" + "\n".join(lines)

    return StructuredTool.from_function(
        coroutine=_run,
        name="search_projects",
        description="按关键词与赛道搜索招募中的项目，返回最多 10 条摘要。",
        args_schema=SearchProjectsInput,
    )
