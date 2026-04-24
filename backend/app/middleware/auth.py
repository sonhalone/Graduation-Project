"""
JWT authentication middleware.

Protected routes require an `Authorization: Bearer <token>` header.
Token validation uses the SECRET_KEY from settings.

For development, set DEBUG=True to bypass authentication on all routes.
Public routes (health check, docs) are always exempt.
"""

import logging

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from backend.app.config import settings

log = logging.getLogger(__name__)

# Routes that do not require authentication
_PUBLIC_PATHS = {
    "/health",
    "/docs",
    "/redoc",
    "/openapi.json",
}


def _is_public(path: str) -> bool:
    return path in _PUBLIC_PATHS or path.startswith("/docs") or path.startswith("/redoc")


def _decode_token(token: str) -> dict | None:
    """Decode and verify a JWT token. Returns payload or None on failure."""
    try:
        from jose import jwt, JWTError

        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"],
        )
        return payload
    except Exception as exc:
        log.debug("JWT validation failed: %s", exc)
        return None


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Starlette middleware that validates Bearer tokens on protected routes.

    In DEBUG mode all routes are public — useful during local development
    before the auth system is wired up.
    """

    async def dispatch(self, request: Request, call_next):
        if settings.DEBUG or _is_public(request.url.path):
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Missing or malformed Authorization header",
                    "error_code": "UNAUTHORIZED",
                },
            )

        token = auth_header.removeprefix("Bearer ").strip()
        payload = _decode_token(token)
        if payload is None:
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Invalid or expired token",
                    "error_code": "UNAUTHORIZED",
                },
            )

        request.state.user = payload
        return await call_next(request)
