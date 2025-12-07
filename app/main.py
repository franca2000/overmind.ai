from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware

from app.api.v1.research import router as research_router
from app.api.v1.apikey import router as apikey_router
from app.api.v1.usage import router as usage_router
from app.security.api_key_middleware import APIKeyMiddleware
from app.security.rate_limit_middleware import RateLimitMiddleware
from app.core.errors import OvermindError, format_error

app = FastAPI(
    title="Overmind.ai API",
    version="0.1.0",
    description="Deep Research API for AI Agents",
)

# Middlewares
app.add_middleware(APIKeyMiddleware)
app.add_middleware(RateLimitMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rutas v1
app.include_router(apikey_router, prefix="/v1/apikey", tags=["API Keys"])
app.include_router(usage_router, prefix="/v1/usage", tags=["Usage"])
app.include_router(research_router, prefix="/v1/research", tags=["Research"])


# === Manejo global de errores ===

@app.exception_handler(OvermindError)
async def overmind_error_handler(request: Request, exc: OvermindError):
    return JSONResponse(
        status_code=exc.status_code,
        content=format_error(exc.code, exc.message, exc.details),
    )


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    # En producción no exponemos el detalle completo del error
    # Podés loguearlo aparte si querés.
    return JSONResponse(
        status_code=500,
        content=format_error(
            "INTERNAL_SERVER_ERROR",
            "Unexpected server error.",
        ),
    )



