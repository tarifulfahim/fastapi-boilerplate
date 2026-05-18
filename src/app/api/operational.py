from __future__ import annotations

from fastapi import APIRouter, Request
from sqlalchemy import text

from app.db.session import create_session_factory

router = APIRouter(tags=["operational"])


@router.get("/", summary="Application root")
async def root(request: Request) -> dict[str, str | None]:
    settings = request.app.state.settings
    return {
        "name": settings.app_name,
        "version": settings.version,
        "environment": settings.environment,
        "docs_url": "/docs" if settings.enable_docs else None,
    }


@router.get("/health", summary="Application health check")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready", summary="Readiness check")
async def readiness_check(request: Request) -> dict[str, str]:
    settings = request.app.state.settings
    if not settings.database_enabled:
        return {"status": "ready", "database": "disabled"}

    session_factory = create_session_factory(settings)
    async with session_factory() as session:
        await session.execute(text("SELECT 1"))
    return {"status": "ready", "database": "connected"}
