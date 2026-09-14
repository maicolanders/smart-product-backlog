from fastapi import FastAPI
from src.presentation.api.v1.health import router as health_router

app = FastAPI(
    title="Smart Product Backlog API",
    description="Clean Architecture API built with FastAPI and Python",
    version="0.1.0",
)

# Register routers
app.include_router(health_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "Welcome to Smart Product Backlog API",
        "docs": "/docs",
        "health": "/api/v1/health"
    }
