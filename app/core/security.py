import time
from collections import defaultdict, deque

from fastapi import Header, HTTPException, Request
from fastapi.responses import JSONResponse

from app.core.config import settings

_hits: dict[str, deque] = defaultdict(deque)


async def rate_limit_middleware(request: Request, call_next):
    if request.method == "POST":
        ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown").split(",")[0].strip()
        now = time.time()
        q = _hits[ip]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= settings.RATE_LIMIT_PER_MIN:
            return JSONResponse({"detail": "rate_limited"}, status_code=429)
        q.append(now)
    return await call_next(request)


def require_admin(x_api_key: str = Header(default="")):
    if not settings.ADMIN_KEY:
        raise HTTPException(503, "admin_key_not_configured")
    if x_api_key != settings.ADMIN_KEY:
        raise HTTPException(401, "invalid_api_key")
