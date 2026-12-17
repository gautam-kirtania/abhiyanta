"""The worker role: queue, session state machine and sandbox lifecycle. Not built yet."""

import asyncio
import logging

logger = logging.getLogger(__name__)


async def run_worker() -> None:
    logger.info("worker started; no jobs are implemented yet")
    await asyncio.Event().wait()
