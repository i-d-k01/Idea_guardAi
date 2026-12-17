import time
from collections import defaultdict, deque
from fastapi import HTTPException, Request, status

_buckets: dict[str, deque] = defaultdict(deque)


def enforce_rate_limit(key: str, max_requests: int = 120, window_seconds: int = 60) -> None:
    now = time.monotonic()
    bucket = _buckets[key]
    while bucket and (now - bucket[0]) > window_seconds:
        bucket.popleft()
    if len(bucket) >= max_requests:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please wait before retrying.",
        )
    bucket.append(now)


async def rate_limit_dependency(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(f"ip:{client_ip}:{request.url.path}")


async def ai_rate_limit_dependency(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(f"ai:{client_ip}:{request.url.path}", max_requests=20, window_seconds=60)
