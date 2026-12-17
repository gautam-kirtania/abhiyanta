"""Run a role: ``python -m abhiyanta_server`` with ABHIYANTA_ROLE=all|api|worker|gateway."""

import asyncio
import logging
import signal
from contextlib import suppress

import uvicorn

from abhiyanta_server.app import create_app
from abhiyanta_server.gateway import create_gateway_app
from abhiyanta_server.settings import Role, Settings
from abhiyanta_server.worker import run_worker


async def _run_worker_until_signalled() -> None:
    task = asyncio.create_task(run_worker())
    for signum in (signal.SIGINT, signal.SIGTERM):
        asyncio.get_running_loop().add_signal_handler(signum, task.cancel)
    with suppress(asyncio.CancelledError):
        await task


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    settings = Settings()
    match settings.role:
        case Role.WORKER:
            asyncio.run(_run_worker_until_signalled())
        case Role.GATEWAY:
            uvicorn.run(create_gateway_app(), host=settings.host, port=settings.port)
        case Role.ALL | Role.API:
            uvicorn.run(create_app(settings), host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
