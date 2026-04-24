"""
Global error handler middleware.

Catches unhandled exceptions and returns them in the standard error envelope:
  { "detail": "...", "error_code": "...", "timestamp": "..." }
"""

import logging
from datetime import datetime, timezone

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

log = logging.getLogger(__name__)


def _error_response(status_code: int, detail: str, error_code: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "detail": detail,
            "error_code": error_code,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """
    Catch-all middleware that converts unhandled Python exceptions into
    consistent JSON error responses so clients always receive the standard envelope.
    """

    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except Exception as exc:
            log.exception("Unhandled exception on %s %s", request.method, request.url.path)
            return _error_response(
                status_code=500,
                detail="An unexpected server error occurred.",
                error_code="INTERNAL_ERROR",
            )
