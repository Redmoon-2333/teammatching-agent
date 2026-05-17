from fastapi import Header, HTTPException


def get_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="缺少或非法的 Authorization 头")
    return authorization.removeprefix("Bearer ").strip()
