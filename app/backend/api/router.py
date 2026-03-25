"""Top-level API router registration."""
from fastapi import APIRouter

from app.backend.api.routes.health import router as health_router
from app.backend.api.routes.query import router as query_router
from app.backend.api.routes.simulate import router as simulate_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(query_router)
api_router.include_router(simulate_router)
