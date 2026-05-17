from fastapi import FastAPI, Request

from app.api.routes import router
from app.core.logging import configure_logging
from app.core.trace import new_request_id, set_request_id


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title="TeamMatching Agent", version="0.1.0")

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        rid = request.headers.get("X-Request-Id") or new_request_id()
        set_request_id(rid)
        response = await call_next(request)
        response.headers["X-Request-Id"] = rid
        return response

    app.include_router(router)
    return app


if __name__ == "__main__":
    import uvicorn
    from app.config import get_settings
    s = get_settings()
    uvicorn.run("app.main:create_app", host=s.app_host, port=s.app_port, reload=False, factory=True)
