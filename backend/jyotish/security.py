"""Lightweight security helpers: sliding-window rate limiting and key masking."""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from typing import Deque, Dict


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding-window rate limiter keyed by (bucket, client_ip)."""

    def __init__(self) -> None:
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str, limit: int, window_seconds: int) -> tuple[bool, int]:
        """Return (allowed, retry_after_seconds)."""
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= limit:
                retry = max(1, int(q[0] + window_seconds - now))
                return False, retry
            q.append(now)
            # Periodic cleanup to bound memory
            if len(self._hits) > 4096:
                stale = [k for k, v in self._hits.items() if not v or v[-1] <= cutoff]
                for k in stale:
                    del self._hits[k]
            return True, 0

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


rate_limiter = SlidingWindowRateLimiter()


def mask_api_key(key: str | None) -> str:
    """Mask API key so raw secrets are never echoed or logged."""
    k = (key or "").strip()
    if not k:
        return ""
    if len(k) <= 8:
        return "••••"
    prefix = k[:6] if k.startswith(("sk-or-", "sk-")) else k[:4]
    return f"{prefix}…{k[-4:]}"
