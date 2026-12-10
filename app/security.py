import secrets
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

from app.config import API_KEY
api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)
def verify_api_key(
    api_key: str | None = Security(api_key_header)
):
    if not API_KEY or not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )

    if not secrets.compare_digest(api_key, API_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )

    return True
