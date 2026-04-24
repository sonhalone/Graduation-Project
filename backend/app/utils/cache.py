import functools
import time
from typing import Any

# Simple in-process TTL cache keyed by (function_name, args)
_CACHE: dict[str, tuple[Any, float]] = {}


def ttl_cache(ttl_seconds: int = 300):
    """Decorator — caches return value for `ttl_seconds`."""
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            key = f"{fn.__qualname__}:{args}:{sorted(kwargs.items())}"
            now = time.monotonic()
            if key in _CACHE:
                value, expires_at = _CACHE[key]
                if now < expires_at:
                    return value
            result = fn(*args, **kwargs)
            _CACHE[key] = (result, now + ttl_seconds)
            return result
        return wrapper
    return decorator


def clear_cache():
    _CACHE.clear()
