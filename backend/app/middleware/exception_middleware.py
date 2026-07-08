"""Global exception handler middleware for consistent error responses."""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.exc import SQLAlchemyError
import logging

logger = logging.getLogger("talentinsight")


class ExceptionMiddleware(BaseHTTPMiddleware):
    """Catches all unhandled exceptions and returns a consistent JSON error response."""

    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except SQLAlchemyError as exc:
            logger.exception("Database error on %s %s", request.method, request.url.path)
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": {
                        "code": "DATABASE_ERROR",
                        "message": "数据库操作异常，请稍后重试。",
                    }
                },
            )
        except ValueError as exc:
            logger.warning("Validation error on %s %s: %s", request.method, request.url.path, exc)
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "error": {
                        "code": "VALIDATION_ERROR",
                        "message": str(exc),
                    }
                },
            )
        except Exception as exc:
            logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": {
                        "code": "INTERNAL_ERROR",
                        "message": "服务器内部错误，请联系管理员。",
                    }
                },
            )
