from fastapi import APIRouter, Depends

from app.agent.graph import run_agent
from app.api.deps import get_token
from app.core.exceptions import BusinessAPIError, ForbiddenError, UnauthorizedError, UpstreamUnavailable
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix="/agent")


@router.get("/health")
async def health() -> dict:
    return {"success": True, "code": 200, "message": "ok", "data": {"status": "UP"}}


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, token: str = Depends(get_token)) -> ChatResponse:
    try:
        reply = await run_agent(message=req.message, token=token)
        return ChatResponse(success=True, code=200, message="ok",
                            data={"reply": reply, "session_id": req.session_id})
    except UnauthorizedError as e:
        return ChatResponse(success=False, code=401, message=e.message)
    except ForbiddenError as e:
        return ChatResponse(success=False, code=403, message=e.message)
    except BusinessAPIError as e:
        return ChatResponse(success=False, code=e.code, message=e.message)
    except UpstreamUnavailable as e:
        return ChatResponse(success=False, code=503, message=f"后端暂时不可用：{e}")
