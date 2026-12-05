"""FastAPI application factory.

Run locally with ``make run`` (uvicorn ``--factory app.main:create_app``).
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import Settings
from app.db.engine import build_engine, database_is_ready

# How long /ready waits for the database before reporting "not ready".
READY_TIMEOUT_SECONDS = 2.0


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the application. Tests pass their own ``Settings``."""
    settings = settings or Settings()
    logging.basicConfig(level=settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        """Create the database engine on start-up and dispose of it on shutdown."""
        engine = build_engine(settings.database_url) if settings.database_url else None
        app.state.engine = engine
        yield
        if engine is not None:
            await engine.dispose()

    app = FastAPI(title="TeachDesk", lifespan=lifespan)

    @app.get("/health")
    def health() -> dict[str, str]:
        """Liveness check: the process is up and serving requests."""
        return {"status": "ok"}

    @app.get("/ready")
    async def ready(request: Request) -> JSONResponse:
        """Readiness check: the database answers (ADR-0006)."""
        engine = request.app.state.engine
        if engine is not None and await database_is_ready(
            engine, READY_TIMEOUT_SECONDS
        ):
            return JSONResponse({"status": "ready"})
        return JSONResponse({"status": "not ready"}, status_code=503)

    return app
