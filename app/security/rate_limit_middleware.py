from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.security.rate_limiter import rate_limiter
from app.core.errors import format_error


class RateLimitMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):
        public_paths = [
            "/v1/research/health",
            "/v1/apikey/new",
            "/docs",
            "/openapi.json",
        ]

        if any(request.url.path.startswith(p) for p in public_paths):
            return await call_next(request)

        api_key = getattr(request.state, "api_key", None)
        if not api_key:
            return JSONResponse(
                format_error("AUTH_MISSING_API_KEY", "Missing API Key"),
                status_code=401,
            )

        allowed, window, retry_after, entry = rate_limiter.check(api_key)

        if not allowed:
            detail_msg = "Rate limit exceeded"
            code = "RATE_LIMIT_EXCEEDED"
            if window == "minute":
                detail_msg = "Too many requests per minute"
                code = "RATE_LIMIT_MINUTE"
            elif window == "day":
                detail_msg = "Daily request limit exceeded"
                code = "RATE_LIMIT_DAILY"

            headers = {
                "X-RateLimit-Limit-Minute": str(rate_limiter.max_per_minute),
                "X-RateLimit-Limit-Day": str(rate_limiter.max_per_day),
                "X-RateLimit-Remaining-Minute": "0",
                "X-RateLimit-Remaining-Day": "0",
            }
            if retry_after is not None:
                headers["Retry-After"] = str(retry_after)

            return JSONResponse(
                format_error(code, detail_msg),
                status_code=429,
                headers=headers,
            )

        response = await call_next(request)

        remaining_minute = max(0, rate_limiter.max_per_minute - entry["minute_count"])
        remaining_day = max(0, rate_limiter.max_per_day - entry["day_count"])

        response.headers["X-RateLimit-Limit-Minute"] = str(rate_limiter.max_per_minute)
        response.headers["X-RateLimit-Limit-Day"] = str(rate_limiter.max_per_day)
        response.headers["X-RateLimit-Remaining-Minute"] = str(remaining_minute)
        response.headers["X-RateLimit-Remaining-Day"] = str(remaining_day)

        return response

