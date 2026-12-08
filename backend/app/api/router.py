from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import audit, auth, exports, health, leads, search, settings, users

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(search.router)
api_router.include_router(leads.router)
api_router.include_router(exports.router)
api_router.include_router(audit.router)
api_router.include_router(settings.router)
