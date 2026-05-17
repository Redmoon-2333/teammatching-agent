class BusinessAPIError(Exception):
    """Java 返回 success=false"""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"[{code}] {message}")


class UnauthorizedError(BusinessAPIError):
    """401 / Token 失效"""


class ForbiddenError(BusinessAPIError):
    """403 / 权限不足"""


class UpstreamUnavailable(Exception):
    """5xx / 网络异常 / 重试耗尽"""

    def __init__(self, message: str, *, last_status: int | None = None):
        self.last_status = last_status
        super().__init__(message)
