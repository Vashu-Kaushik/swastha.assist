from __future__ import annotations

import threading
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request, status


class SlidingWindowRateLimiter:
    """Thread-safe in-memory rate limiter for dev/single-instance deployments.
    Swap with Redis-backed limiter for horizontally scaled production clusters.
    """

    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= self.max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please wait a moment and try again.",
                )
            q.append(now)


auth_limiter = SlidingWindowRateLimiter(max_requests=30, window_seconds=60)
ai_limiter = SlidingWindowRateLimiter(max_requests=25, window_seconds=60)


def rate_limit_auth(request: Request) -> None:
    client = request.client.host if request.client else "unknown"
    auth_limiter.check(f"auth:{client}")


def rate_limit_ai(request: Request) -> None:
    client = request.client.host if request.client else "unknown"
    ai_limiter.check(f"ai:{client}")
