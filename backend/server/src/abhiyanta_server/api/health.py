"""Liveness and readiness."""

from typing import Annotated, Literal

from abhiyanta_db import bypasses_rls
from fastapi import APIRouter, Depends, Request, Response, status
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from abhiyanta_server import __version__

router = APIRouter()

DatabaseStatus = Literal["ok", "unreachable", "unsafe_role"]


class Health(BaseModel):
    status: Literal["ok", "unavailable"]
    version: str
    database: DatabaseStatus


async def database_status(request: Request) -> DatabaseStatus:
    try:
        unsafe = await bypasses_rls(request.app.state.engine)
    except (SQLAlchemyError, OSError):
        return "unreachable"
    # A superuser would see every tenant's data, so refuse to report ready.
    return "unsafe_role" if unsafe else "ok"


@router.get("/healthz", include_in_schema=False)
async def live() -> dict[str, str]:
    """The process is up. Says nothing about its dependencies."""
    return {"status": "ok"}


@router.get("/api/v1/health", responses={503: {"model": Health}}, operation_id="getHealth")
async def health(
    response: Response, database: Annotated[DatabaseStatus, Depends(database_status)]
) -> Health:
    ready = database == "ok"
    if not ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return Health(status="ok" if ready else "unavailable", version=__version__, database=database)
