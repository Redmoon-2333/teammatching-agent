from __future__ import annotations

from langchain_core.tools import StructuredTool
from pydantic import BaseModel

from app.clients.teammatching import TeamMatchingClient


class MatchProjectsInput(BaseModel):
    pass


def make_match_projects_tool(*, token: str, base_url: str) -> StructuredTool:
    async def _run() -> str:
        async with TeamMatchingClient(token=token, base_url=base_url) as c:
            data = await c.match_projects()
        items = data if isinstance(data, list) else (data.get("list") or data.get("records") or [])
        if not items:
            return "暂无匹配项目。请完善画像或更换关键词后再试。"
        lines = []
        for p in items[:10]:
            name = p.get("name", "(无名)")
            track = p.get("belongTrack", "未分类")
            intro = (p.get("projectIntro") or "")[:60]
            roles = p.get("roleSummaries") or []
            role_text = "、".join(
                f"{r.get('role')}({r.get('currentMembers', 0)}/{r.get('memberQuota', 0)})"
                for r in roles[:5]
            ) or "未列出角色"
            lines.append(f"- [{p.get('projectId')}] {name}（{track}）\n  {intro}\n  缺口：{role_text}")
        return "为你智能匹配的项目：\n" + "\n".join(lines)

    return StructuredTool.from_function(
        coroutine=_run,
        name="match_projects",
        description="根据用户画像智能推荐项目，返回带角色缺口与摘要的列表。",
        args_schema=MatchProjectsInput,
    )
