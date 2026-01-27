"""Health check endpoints"""

from fastapi import APIRouter

router = APIRouter(tags=["health"])

@router.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint"""
    return {"status": "healthy", "service": "world-engine-api"}

@router.get("/ready")
async def readiness_check():
    """Readiness check endpoint"""
    return {"ready": True, "service": "world-engine-api"}
