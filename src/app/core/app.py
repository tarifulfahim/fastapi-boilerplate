from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import operational
from app.api.v1.router import create_api_router
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.core.settings import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()
    configure_logging()

    docs_url = "/docs" if app_settings.enable_docs else None
    redoc_url = "/redoc" if app_settings.enable_docs else None
    openapi_url = f"{app_settings.api_v1_prefix}/openapi.json" if app_settings.enable_docs else None

    app = FastAPI(
        title=app_settings.app_name,
        version=app_settings.version,
        docs_url=docs_url,
        redoc_url=redoc_url,
        openapi_url=openapi_url,
    )
    app.state.settings = app_settings

    if app_settings.backend_cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=app_settings.backend_cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    register_exception_handlers(app)
    app.include_router(operational.router)
    app.include_router(create_api_router(app_settings), prefix=app_settings.api_v1_prefix)
    return app
