"""Health check and status endpoints."""
from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=dict[str, str])
async def health_check() -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Status dictionary
    """
    return {"status": "healthy", "service": "code-evaluation-api"}
