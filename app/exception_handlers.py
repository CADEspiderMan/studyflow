from fastapi import Request
from fastapi.responses import JSONResponse

from app.exceptions import (
    AIError,
    AIConfigError,
    AIValidationError,
    AITimeoutError,
    AIRequestError,
    AIResponseError,
    AITruncatedError
)

async def ai_exception_handler(
        request : Request,
        exc : AIError
):
    if isinstance(exc , AIValidationError):
        status_code = 422
        detail = str(exc)

    elif isinstance(exc , AIConfigError):
        status_code = 503
        detail = "AI服务暂时不可用"
    elif isinstance(exc , AITimeoutError):
        status_code = 504
        detail = "AI服务请求超时,请稍后重试"

    elif isinstance(exc , AITruncatedError):
        status_code = 502
        detail = "AI生成内容不完整"

    elif isinstance(exc , AIRequestError):
        status_code = 502
        detail = "AI服务请求失败"

    elif isinstance(exc , AIResponseError):
        status_code = 502
        detail = "AI服务响应异常"

    else:
        status_code = 500
        detail = "AI服务发生未知错误"

    return JSONResponse(
        status_code = status_code,
        content = {
           "detail" : detail
        }
    )