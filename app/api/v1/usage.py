from fastapi import APIRouter, Request
from pydantic import BaseModel
from app.services.usage_service import get_usage_summary
from app.core.errors import OvermindError

router = APIRouter()


class UsageResponse(BaseModel):
    api_key: str
    total_requests: int
    total_cost_usd: float
    requests_today: int
    cost_today_usd: float


@router.get("/", response_model=UsageResponse)
async def get_my_usage(request: Request):
    api_key = getattr(request.state, "api_key", None)
    if not api_key:
        # En teoría no debería pasar porque ya lo maneja el middleware
        raise OvermindError(
            code="AUTH_MISSING_API_KEY",
            message="Missing API Key",
            status_code=401,
        )

    summary = get_usage_summary(api_key)
    return UsageResponse(**summary)

