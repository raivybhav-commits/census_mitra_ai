from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from typing import Deque, Dict

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import get_settings
from app.core.security import hash_client_identifier

settings = get_settings()

AI_PATHS = (
    "/api/v1/assistant/ask",
    "/api/v1/voice/",
    "/api/v1/myths/check",
    "/api/v1/simplify",
    "/api/v1/translate",
)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Lightweight sliding-window rate limiter with hashed client keys."""

    def __init__(self, app):  # type: ignore[no-untyped-def]
        super().__init__(app)
        self._lock = threading.Lock()
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()

    async def dispatch(self, request: Request, call_next):  # type: ignore[no-untyped-def]
        path = request.url.path
        if path in ("/health", "/api/v1/health", "/docs", "/openapi.json", "/redoc"):
            return await call_next(request)

        # Respect test override headers disabled; always use client IP hashed
        client_ip = request.client.host if request.client else "unknown"
        client_key = hash_client_identifier(client_ip)
        is_ai = any(path.startswith(p) for p in AI_PATHS)
        limit = (
            settings.rate_limit_ai_requests_per_minute
            if is_ai
            else settings.rate_limit_requests_per_minute
        )
        bucket_key = f"{client_key}:{'ai' if is_ai else 'std'}"
        now = time.monotonic()
        window = 60.0

        with self._lock:
            q = self._buckets[bucket_key]
            while q and now - q[0] > window:
                q.popleft()
            if len(q) >= limit:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Rate limit exceeded. Please wait a moment and try again.",
                        "retry_after_seconds": 60,
                    },
                    headers={"Retry-After": "60"},
                )
            q.append(now)

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response
