from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.prompts import SYSTEM_PROMPT
from app.agent.state import AgentState
from app.agent.tools.get_profile import make_get_profile_tool
from app.agent.tools.match_projects import make_match_projects_tool
from app.agent.tools.search_projects import make_search_projects_tool
from app.clients.llm import build_llm
from app.config import get_settings


def _build_graph(token: str):
    s = get_settings()
    tools = [
        make_search_projects_tool(token=token, base_url=s.teammatching_base_url),
        make_match_projects_tool(token=token, base_url=s.teammatching_base_url),
        make_get_profile_tool(token=token, base_url=s.teammatching_base_url),
    ]
    llm = build_llm().bind_tools(tools)

    async def agent_node(state: AgentState) -> dict:
        msgs = state["messages"]
        if not msgs or not isinstance(msgs[0], SystemMessage):
            msgs = [SystemMessage(content=SYSTEM_PROMPT), *msgs]
        resp = await llm.ainvoke(msgs)
        return {"messages": [resp]}

    g = StateGraph(AgentState)
    g.add_node("agent", agent_node)
    g.add_node("tools", ToolNode(tools))
    g.set_entry_point("agent")
    g.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    g.add_edge("tools", "agent")
    return g.compile()


async def run_agent(*, message: str, token: str) -> str:
    graph = _build_graph(token)
    final = await graph.ainvoke({"messages": [HumanMessage(content=message)]},
                                config={"recursion_limit": 12})
    return final["messages"][-1].content
