from fastapi import APIRouter
from pydantic import BaseModel
from app.security.api_key_manager import generate_api_key

router = APIRouter()

class APIKeyResponse(BaseModel):
    api_key: str
    note: str = "Save this key securely. It will not be shown again."

@router.post("/new", response_model=APIKeyResponse)
async def create_new_api_key(owner: str = "default_user"):
    key = generate_api_key(owner)
    return APIKeyResponse(api_key=key)
