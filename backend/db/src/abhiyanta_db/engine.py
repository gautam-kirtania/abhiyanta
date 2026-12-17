"""Connections. Application code reaches tenant data through ``tenant_transaction``."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def create_engine(url: str) -> AsyncEngine:
    return create_async_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


@asynccontextmanager
async def tenant_transaction(
    sessions: async_sessionmaker[AsyncSession], org_id: UUID
) -> AsyncGenerator[AsyncSession]:
    """A transaction that can see and change only one organization's rows."""
    async with sessions.begin() as tx:
        # Local to this transaction, so a pooled connection cannot carry it to the next one.
        await tx.execute(
            text("select set_config('app.org_id', :org_id, true)"), {"org_id": str(org_id)}
        )
        yield tx


async def bypasses_rls(engine: AsyncEngine) -> bool:
    """True if the connected role ignores row-level security, which the API must never do."""
    async with engine.connect() as connection:
        result = await connection.execute(
            text("select rolsuper or rolbypassrls from pg_roles where rolname = current_user")
        )
        return bool(result.scalar_one())
