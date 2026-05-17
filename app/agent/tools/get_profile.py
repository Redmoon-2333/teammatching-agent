from __future__ import annotations

from langchain_core.tools import StructuredTool
from pydantic import BaseModel

from app.clients.teammatching import TeamMatchingClient


class GetProfileInput(BaseModel):
    pass


def make_get_profile_tool(*, token: str, base_url: str) -> StructuredTool:
    async def _run() -> str:
        async with TeamMatchingClient(token=token, base_url=base_url) as c:
            d = await c.get_profile()
        if not d:
            return "未获取到用户画像。"
        auth_map = {0: "待审核", 1: "已通过", 2: "已驳回"}
        lines = [
            f"昵称：{d.get('nickname') or '-'}",
            f"专业：{d.get('major') or '-'} / 年级：{d.get('grade') or '-'}",
            f"技术栈：{d.get('techStack') or '-'}",
            f"自我介绍：{(d.get('personalIntro') or '')[:200]}",
            f"获奖经历：{(d.get('awardExperience') or '')[:200]}",
            f"实名认证：{auth_map.get(d.get('authStatus'), '未知')}",
        ]
        return "\n".join(lines)

    return StructuredTool.from_function(
        coroutine=_run,
        name="get_profile",
        description="获取当前用户的画像（昵称/专业/年级/技术栈/自我介绍/认证状态）。",
        args_schema=GetProfileInput,
    )
