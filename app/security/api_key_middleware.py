from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.security.api_key_manager import validate_api_key
from app.core.errors import format_error


class APIKeyMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):
        public_paths = [
            "/v1/research/health",
            "/v1/apikey/new",
            "/docs",
            "/openapi.json",
        ]

        if any(request.url.path.startswith(p) for p in public_paths):
            return await call_next(request)

        api_key = request.headers.get("X-API-Key")

        if not api_key:
            return JSONResponse(
                format_error("AUTH_MISSING_API_KEY", "Missing API Key"),
                status_code=401,
            )

        if not validate_api_key(api_key):
            return JSONResponse(
                format_error("AUTH_INVALID_API_KEY", "Invalid API Key"),
                status_code=403,
            )

        request.state.api_key = api_key
        return await call_next(request)

