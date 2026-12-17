"""One organization must never see or touch another's rows."""

from collections.abc import AsyncIterator
from dataclasses import dataclass
from uuid import UUID, uuid4

import pytest
from abhiyanta_db import (
    AgentSession,
    Base,
    EventRecord,
    Membership,
    Organization,
    Project,
    User,
    bypasses_rls,
    tenant_transaction,
)
from abhiyanta_db.testing import ScratchDatabase
from abhiyanta_protocol import EventType, SessionState
from sqlalchemy import delete, func, select, text, update
from sqlalchemy.exc import DBAPIError, IntegrityError, ProgrammingError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

Sessions = async_sessionmaker[AsyncSession]
TENANT_MODELS: tuple[type[Base], ...] = (
    Organization,
    Membership,
    Project,
    AgentSession,
    EventRecord,
)


@dataclass(frozen=True)
class Tenant:
    org_id: UUID
    user_id: UUID
    project_id: UUID
    session_id: UUID


@pytest.fixture
async def sessions(database: ScratchDatabase) -> AsyncIterator[Sessions]:
    # One pooled connection, so every transaction reuses it.
    engine = create_async_engine(database.app_url, pool_size=1, max_overflow=0)
    yield async_sessionmaker(engine, expire_on_commit=False)
    await engine.dispose()


def new_session(org_id: UUID, project_id: UUID, user_id: UUID) -> AgentSession:
    return AgentSession(
        org_id=org_id,
        project_id=project_id,
        created_by=user_id,
        state=SessionState.QUEUED,
        agent="opencode",
        branch="agent/test",
    )


def new_event(org_id: UUID, session_id: UUID, seq: int) -> EventRecord:
    return EventRecord(
        org_id=org_id,
        session_id=session_id,
        seq=seq,
        epoch=0,
        type=EventType.SESSION_STATE,
        data={"to": "queued"},
    )


async def make_tenant(sessions: Sessions) -> Tenant:
    org = Organization(id=uuid4(), slug=f"org-{uuid4().hex}")
    user = User(email=f"{uuid4().hex}@example.test", display_name="Test user")
    async with tenant_transaction(sessions, org.id) as tx:
        tx.add_all([org, user])
        await tx.flush()
        tx.add(Membership(org_id=org.id, user_id=user.id, role="owner"))
        project = Project(org_id=org.id, name="web")
        tx.add(project)
        await tx.flush()
        run = new_session(org.id, project.id, user.id)
        tx.add(run)
        await tx.flush()
        tx.add(new_event(org.id, run.id, seq=1))
    return Tenant(org.id, user.id, project.id, run.id)


async def count(tx: AsyncSession, model: type[Base]) -> int:
    return await tx.scalar(select(func.count()).select_from(model)) or 0


async def test_each_organization_sees_only_its_own_rows(sessions: Sessions) -> None:
    first = await make_tenant(sessions)
    await make_tenant(sessions)

    async with tenant_transaction(sessions, first.org_id) as tx:
        for model in TENANT_MODELS:
            assert await count(tx, model) == 1, model.__name__


async def test_nothing_is_visible_without_an_organization(sessions: Sessions) -> None:
    await make_tenant(sessions)

    async with sessions.begin() as tx:
        for model in TENANT_MODELS:
            assert await count(tx, model) == 0, model.__name__


async def test_cannot_write_into_another_organization(sessions: Sessions) -> None:
    mine, theirs = await make_tenant(sessions), await make_tenant(sessions)

    with pytest.raises(ProgrammingError, match="row-level security"):
        async with tenant_transaction(sessions, mine.org_id) as tx:
            tx.add(Project(org_id=theirs.org_id, name="intruder"))


async def test_cannot_start_a_session_in_another_organizations_project(
    sessions: Sessions,
) -> None:
    mine, theirs = await make_tenant(sessions), await make_tenant(sessions)

    with pytest.raises(IntegrityError, match="fk_sessions_project_id_org_id_projects"):
        async with tenant_transaction(sessions, mine.org_id) as tx:
            tx.add(new_session(mine.org_id, theirs.project_id, mine.user_id))


async def test_cannot_add_events_to_another_organizations_session(sessions: Sessions) -> None:
    mine, theirs = await make_tenant(sessions), await make_tenant(sessions)

    with pytest.raises(IntegrityError, match="fk_events_session_id_org_id_sessions"):
        async with tenant_transaction(sessions, mine.org_id) as tx:
            tx.add(new_event(mine.org_id, theirs.session_id, seq=2))


@pytest.mark.parametrize("statement", [update(EventRecord).values(data={}), delete(EventRecord)])
async def test_the_event_log_is_append_only(sessions: Sessions, statement: object) -> None:
    tenant = await make_tenant(sessions)

    with pytest.raises(ProgrammingError, match="permission denied"):
        async with tenant_transaction(sessions, tenant.org_id) as tx:
            await tx.execute(statement)  # pyright: ignore[reportCallIssue, reportArgumentType]


async def test_the_database_accepts_every_session_state(sessions: Sessions) -> None:
    tenant = await make_tenant(sessions)

    async with tenant_transaction(sessions, tenant.org_id) as tx:
        for state in SessionState:
            await tx.execute(update(AgentSession).values(state=state))


async def test_deleting_an_organization_removes_its_rows(sessions: Sessions) -> None:
    doomed, kept = await make_tenant(sessions), await make_tenant(sessions)

    async with tenant_transaction(sessions, doomed.org_id) as tx:
        await tx.execute(delete(Organization))

    async with tenant_transaction(sessions, doomed.org_id) as tx:
        for model in TENANT_MODELS:
            assert await count(tx, model) == 0, model.__name__
    async with tenant_transaction(sessions, kept.org_id) as tx:
        assert await count(tx, EventRecord) == 1


async def test_every_table_with_org_id_is_protected(sessions: Sessions) -> None:
    """Catches a new tenant table whose migration forgets row-level security."""
    query = text(
        """
        select c.relname
        from pg_class c
        join pg_attribute a on a.attrelid = c.oid and a.attname = 'org_id'
        where c.relkind in ('r', 'p') and c.relnamespace = 'public'::regnamespace
          and not (c.relrowsecurity and c.relforcerowsecurity
                   and exists (select 1 from pg_policy p where p.polrelid = c.oid))
        """
    )
    async with sessions.begin() as tx:
        assert list(await tx.scalars(query)) == []


async def test_the_application_role_cannot_bypass_row_level_security(
    database: ScratchDatabase,
) -> None:
    engine = create_async_engine(database.app_url)
    try:
        assert not await bypasses_rls(engine)
    finally:
        await engine.dispose()


async def test_cannot_move_a_row_into_another_organization(sessions: Sessions) -> None:
    mine, theirs = await make_tenant(sessions), await make_tenant(sessions)

    with pytest.raises(ProgrammingError, match="row-level security"):
        async with tenant_transaction(sessions, mine.org_id) as tx:
            await tx.execute(update(Project).values(org_id=theirs.org_id))


async def test_changes_aimed_at_another_organization_touch_nothing(sessions: Sessions) -> None:
    mine, theirs = await make_tenant(sessions), await make_tenant(sessions)

    async with tenant_transaction(sessions, mine.org_id) as tx:
        renamed = await tx.execute(
            update(Project).where(Project.id == theirs.project_id).values(name="hijacked")
        )
        removed = await tx.execute(delete(AgentSession).where(AgentSession.id == theirs.session_id))
        assert (renamed.rowcount, removed.rowcount) == (0, 0)  # type: ignore[attr-defined]

    async with tenant_transaction(sessions, theirs.org_id) as tx:
        assert (await tx.get_one(Project, theirs.project_id)).name == "web"
        assert await count(tx, AgentSession) == 1


async def test_the_organization_setting_ends_with_the_transaction(sessions: Sessions) -> None:
    tenant = await make_tenant(sessions)

    async with tenant_transaction(sessions, tenant.org_id) as tx:
        assert await count(tx, Project) == 1
    async with sessions.begin() as tx:
        setting = await tx.scalar(text("select current_setting('app.org_id', true)"))
        assert not setting
        assert await count(tx, Project) == 0


async def test_an_unknown_organization_sees_nothing(sessions: Sessions) -> None:
    await make_tenant(sessions)

    async with tenant_transaction(sessions, uuid4()) as tx:
        for model in TENANT_MODELS:
            assert await count(tx, model) == 0, model.__name__


async def test_a_malformed_organization_id_is_an_error(sessions: Sessions) -> None:
    with pytest.raises(DBAPIError, match="uuid"):
        async with sessions.begin() as tx:
            await tx.execute(text("select set_config('app.org_id', 'not-a-uuid', true)"))
            await tx.execute(select(Project))


async def test_people_are_shared_across_organizations(sessions: Sessions) -> None:
    """Users are not tenant-owned (decision record 1); the API must filter them itself."""
    mine, theirs = await make_tenant(sessions), await make_tenant(sessions)

    async with tenant_transaction(sessions, mine.org_id) as tx:
        assert await tx.get(User, theirs.user_id) is not None
