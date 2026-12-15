"""Same-origin protection for cookie-authenticated state-changing requests.

This is a defence-in-depth Origin/Referer check, not a replacement for CSRF
tokens on future cross-origin workflows. Requests without browser origin
metadata remain compatible with server-to-server and legacy API clients.
"""
from __future__ import annotations

import os
from urllib.parse import urlsplit

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


_UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def _origin_tuple(value: str):
    """Return a normalized (scheme, host, effective port) or None."""
    try:
        parsed = urlsplit(value.strip())
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
            return None
        if parsed.username or parsed.password:
            return None
        scheme = parsed.scheme.lower()
        port = parsed.port or (443 if scheme == "https" else 80)
        return scheme, parsed.hostname.lower().rstrip("."), port
    except (TypeError, ValueError):
        return None


def request_origin_allowed(request: Request) -> bool:
    """Validate supplied browser origin metadata against this deployment."""
    origin_values = request.headers.getlist("origin")
    referer_values = request.headers.getlist("referer")
    # Multiple origin assertions are ambiguous and must never be resolved by
    # silently selecting the first header value.
    if len(origin_values) > 1 or len(referer_values) > 1:
        return False
    if origin_values:
        supplied = origin_values[0]
    elif referer_values:
        supplied = referer_values[0]
    else:
        # Preserve non-browser API clients that do not send browser metadata.
        return True

    actual = _origin_tuple(supplied)
    if actual is None:
        return False

    configured = {
        item.strip()
        for item in os.getenv("BHARATLEGAL_TRUSTED_ORIGINS", "").split(",")
        if item.strip()
    }
    expected = {_origin_tuple(str(request.base_url))}
    expected.update(_origin_tuple(item) for item in configured)
    expected.discard(None)
    return actual in expected


class SameOriginCsrfMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        unsafe = request.method.upper() in _UNSAFE_METHODS
        has_session_cookie = bool(request.cookies.get("bharatlegal_session"))
        has_origin_metadata = bool(request.headers.get("origin") or request.headers.get("referer"))
        missing_metadata_for_session = has_session_cookie and not has_origin_metadata
        if unsafe and (missing_metadata_for_session or not request_origin_allowed(request)):
            return JSONResponse(
                status_code=403,
                content={
                    "detail": {
                        "code": "CSRF_ORIGIN_REJECTED",
                        "message": "This request origin is not trusted. Reload BharatLegal AI and try again.",
                    }
                },
            )
        return await call_next(request)
