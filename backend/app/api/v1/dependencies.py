"""
Shared FastAPI dependency callables used across endpoint routers.

Import these with `Depends()` in route handlers.
"""

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db  # re-exported for convenience

__all__ = ["get_db", "get_current_user", "require_auth"]


def get_current_user(request: Request) -> dict | None:
    """
    Return the authenticated user payload injected by AuthMiddleware,
    or None when running in DEBUG mode (auth bypassed).
    """
    return getattr(request.state, "user", None)


def require_auth(user: dict | None = Depends(get_current_user)) -> dict:
    """
    Dependency that raises 401 if no authenticated user is present.

    Use on endpoints that must always be protected even in non-DEBUG mode.
    """
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
