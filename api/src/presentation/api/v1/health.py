from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["Health"])

@router.get("")
async def check_health():
    return {
        "status": "healthy",
        "service": "api",
        "architecture": "health check up and ready to use."
    }
