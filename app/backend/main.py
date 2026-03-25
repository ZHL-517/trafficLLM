"""FastAPI app entrypoint."""
from fastapi import FastAPI

from app.backend.api.router import api_router
from app.backend.core.config import get_settings

settings = get_settings()
app = FastAPI(title=settings.app_name)
app.include_router(api_router)
