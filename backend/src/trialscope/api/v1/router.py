from fastapi import APIRouter
from trialscope.api.v1.routes import health, literature, studies

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(studies.router, prefix="/studies", tags=["studies"])
api_router.include_router(literature.router, prefix="/literature", tags=["literature"])
