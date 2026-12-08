"""FastAPI application assembly.

This module wires routers, middleware and static files together. It must stay
assembly-only: no business logic, no SQL (ARCHITECTURE.md section 8).

Run it with:
    .venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

The interactive documentation pages are disabled because FastAPI loads them
from a CDN, which an offline application must not do (DEC-036). The OpenAPI
document itself is still served locally at /api/v1/openapi.json.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import analyze, health, rewrite
from app.config import PROJECT_ROOT, settings
from app.errors import register_error_handlers
from app.logging_config import configure_logging
from app.middleware import LocalRequestPolicy


def create_app(*, serve_frontend: bool = True) -> FastAPI:
    """Build the application.

    ``serve_frontend`` is False in tests: it skips the catch-all static mount so
    a test can register its own probe routes without them being shadowed.
    """
    configure_logging(settings.log_dir)

    application = FastAPI(
        title=settings.app_name,
        version=settings.version,
        description="Local, offline-first English writing assistant.",
        docs_url=None,
        redoc_url=None,
        openapi_url="/api/v1/openapi.json",
    )

    register_error_handlers(application)
    application.add_middleware(LocalRequestPolicy)
    application.include_router(health.router, prefix="/api/v1")
    application.include_router(analyze.router, prefix="/api/v1")
    application.include_router(rewrite.router, prefix="/api/v1")

    if serve_frontend:
        frontend_dir = PROJECT_ROOT / "frontend"
        if frontend_dir.is_dir():
            # Unmatched paths fall through to frontend/. There is no index.html
            # yet, so "/" returns 404 until build step 6 creates the interface.
            application.mount(
                "/",
                StaticFiles(directory=frontend_dir, html=True),
                name="frontend",
            )

    return application


app = create_app()
