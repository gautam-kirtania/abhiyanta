"""The HTTP API."""

import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager, suppress

from abhiyanta_db import create_engine
from fastapi import FastAPI

from abhiyanta_server import __version__
from abhiyanta_server.api import health
from abhiyanta_server.settings import Role, Settings
from abhiyanta_server.worker import run_worker


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        app.state.engine = create_engine(settings.database_url)
        worker = asyncio.create_task(run_worker()) if settings.role is Role.ALL else None
        try:
            yield
        finally:
            if worker:
                worker.cancel()
                with suppress(asyncio.CancelledError):
                    await worker
            await app.state.engine.dispose()

    app = FastAPI(
        title="Abhiyanta",
        version=__version__,
        lifespan=lifespan,
        docs_url="/api/v1/docs",
        openapi_url="/api/v1/openapi.json",
        redoc_url=None,
    )
    app.include_router(health.router)
    return app
