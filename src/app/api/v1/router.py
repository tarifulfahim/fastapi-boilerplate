from __future__ import annotations

from fastapi import APIRouter

from app.core.settings import Settings


def create_api_router(settings: Settings) -> APIRouter:
    router = APIRouter()

    if settings.enable_example_routes and settings.database_enabled:
        from app.api.v1 import example_items

        router.include_router(example_items.router)

    if settings.enable_example_routes and settings.clerk_enabled:
        from app.api.v1 import protected

        router.include_router(protected.router)

    return router
