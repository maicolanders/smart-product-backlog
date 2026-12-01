from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.infrastructure.config import settings
from src.presentation.api.v1.agent_configs import router as agent_configs_router
from src.presentation.api.v1.auth import router as auth_router
from src.presentation.api.v1.backlog import router as backlog_router
from src.presentation.api.v1.estimation import router as estimation_router
from src.presentation.api.v1.health import router as health_router
from src.presentation.api.v1.history import router as history_router
from src.presentation.api.v1.insights import router as insights_router
from src.presentation.api.v1.prioritization import router as prioritization_router
from src.presentation.api.v1.projects import router as projects_router
from src.presentation.api.v1.scrum import router as scrum_router
from src.presentation.api.v1.smart_backlog import router as smart_backlog_router
from src.presentation.api.v1.teams import router as teams_router
from src.presentation.api.v1.users import router as users_router

app = FastAPI(
    title="Smart Product Backlog API",
    description="Clean Architecture API built with FastAPI and Python",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(projects_router, prefix="/api/v1")
app.include_router(teams_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(agent_configs_router, prefix="/api/v1")
app.include_router(backlog_router, prefix="/api/v1")
app.include_router(estimation_router, prefix="/api/v1")
app.include_router(prioritization_router, prefix="/api/v1")
app.include_router(smart_backlog_router, prefix="/api/v1")
app.include_router(history_router, prefix="/api/v1")
app.include_router(insights_router, prefix="/api/v1")
app.include_router(scrum_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "Welcome to Smart Product Backlog API",
        "docs": "/docs",
        "health": "/api/v1/health"
    }
