"""Rules the database enforces on its own, whatever the application does."""

from collections.abc import AsyncIterator
from typing import Any
from uuid import UUID, uuid4

import pytest
from abhiyanta_db import (
    AgentSession,
    EventRecord,
    Membership,
    Organization,
    Project,
    User,
    tenant_transaction,
)
from abhiyanta_db.testing import ScratchDatabase
from abhiyanta_protocol import EventType, SessionState
from sqlalchemy import select, text, update
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

Sessions = async_sessionmaker[AsyncSession]


@pytest.fixture
async def sessions(database: ScratchDatabase) -> AsyncIterator[Sessions]:
    engine = create_async_engine(database.app_url)
    yield async_sessionmaker(engine, expire_on_commit=False)
    await engine.dispose()


async def new_org(sessions: Sessions) -> tuple[UUID, UUID, UUID, UUID]:
    """An organization with a user, a project and a session. Returns their ids."""
    org = Organization(id=uuid4(), slug=f"org-{uuid4().hex}")
    user = User(email=f"{uuid4().hex}@example.test", display_name="Test user")
    async with tenant_transaction(sessions, org.id) as tx:
        tx.add_all([org, user])
        await tx.flush()
        project = Project(org_id=org.id, name="web")
        tx.add(project)
        await tx.flush()
        run = AgentSession(
            org_id=org.id,
            project_id=project.id,
            created_by=user.id,
            state=SessionState.QUEUED,
            agent="opencode",
            branch="agent/test",
        )
        tx.add(run)
        await tx.flush()
        return org.id, user.id, project.id, run.id


def event(org_id: UUID, session_id: UUID, seq: int, runner_seq: int | None = None) -> EventRecord:
    return EventRecord(
        org_id=org_id,
        session_id=session_id,
        seq=seq,
        epoch=1,
        runner_seq=runner_seq,
        type=EventType.MESSAGE_FINAL,
        data={},
    )


async def test_defaults_for_a_new_session(sessions: Sessions) -> None:
    org_id, _, _, session_id = await new_org(sessions)
    async with tenant_transaction(sessions, org_id) as tx:
        run = await tx.get_one(AgentSession, session_id)
        assert (run.state_version, run.sandbox_epoch, run.last_seq) == (0, 0, 0)
        assert run.visibility == "project"
        assert run.created_at is not None


async def test_rejects_an_unknown_state(sessions: Sessions) -> None:
    org_id, *_ = await new_org(sessions)
    with pytest.raises(IntegrityError, match="ck_sessions_state"):
        async with tenant_transaction(sessions, org_id) as tx:
            await tx.execute(update(AgentSession).values(state="paused"))


async def test_rejects_an_unknown_visibility(sessions: Sessions) -> None:
    org_id, *_ = await new_org(sessions)
    with pytest.raises(IntegrityError, match="ck_sessions_visibility"):
        async with tenant_transaction(sessions, org_id) as tx:
            await tx.execute(update(AgentSession).values(visibility="public"))


@pytest.mark.parametrize("role", ["owner", "admin", "member", "viewer"])
async def test_accepts_the_four_roles(sessions: Sessions, role: str) -> None:
    org_id, user_id, *_ = await new_org(sessions)
    async with tenant_transaction(sessions, org_id) as tx:
        tx.add(Membership(org_id=org_id, user_id=user_id, role=role))


async def test_rejects_an_unknown_role(sessions: Sessions) -> None:
    org_id, user_id, *_ = await new_org(sessions)
    with pytest.raises(IntegrityError, match="ck_memberships_role"):
        async with tenant_transaction(sessions, org_id) as tx:
            tx.add(Membership(org_id=org_id, user_id=user_id, role="superuser"))


async def test_a_person_joins_an_organization_once(sessions: Sessions) -> None:
    org_id, user_id, *_ = await new_org(sessions)
    async with tenant_transaction(sessions, org_id) as tx:
        tx.add(Membership(org_id=org_id, user_id=user_id, role="member"))
    with pytest.raises(IntegrityError, match="pk_memberships"):
        async with tenant_transaction(sessions, org_id) as tx:
            tx.add(Membership(org_id=org_id, user_id=user_id, role="admin"))


async def test_organization_slugs_are_unique(sessions: Sessions) -> None:
    slug = f"org-{uuid4().hex}"
    first, second = uuid4(), uuid4()
    async with tenant_transaction(sessions, first) as tx:
        tx.add(Organization(id=first, slug=slug))
    with pytest.raises(IntegrityError, match="uq_organizations_slug"):
        async with tenant_transaction(sessions, second) as tx:
            tx.add(Organization(id=second, slug=slug))


async def test_project_names_are_unique_within_an_organization(sessions: Sessions) -> None:
    org_id, *_ = await new_org(sessions)
    with pytest.raises(IntegrityError, match="uq_projects_org_id_name"):
        async with tenant_transaction(sessions, org_id) as tx:
            tx.add(Project(org_id=org_id, name="web"))


async def test_two_organizations_can_use_the_same_project_name(sessions: Sessions) -> None:
    await new_org(sessions)
    await new_org(sessions)  # both have a project called "web"


async def test_event_numbers_are_unique_within_a_session(sessions: Sessions) -> None:
    org_id, _, _, session_id = await new_org(sessions)
    async with tenant_transaction(sessions, org_id) as tx:
        tx.add(event(org_id, session_id, seq=1))
    with pytest.raises(IntegrityError, match="pk_events"):
        async with tenant_transaction(sessions, org_id) as tx:
            tx.add(event(org_id, session_id, seq=1))


async def test_a_resent_runner_event_is_rejected(sessions: Sessions) -> None:
    """After a reconnect the runner resends; the same (epoch, runner_seq) must not repeat."""
    org_id, _, _, session_id = await new_org(sessions)
    async with tenant_transaction(sessions, org_id) as tx:
        tx.add(event(org_id, session_id, seq=1, runner_seq=7))
    with pytest.raises(IntegrityError, match="uq_events_session_id_epoch_runner_seq"):
        async with tenant_transaction(sessions, org_id) as tx:
            tx.add(event(org_id, session_id, seq=2, runner_seq=7))


async def test_events_without_a_runner_number_do_not_collide(sessions: Sessions) -> None:
    org_id, _, _, session_id = await new_org(sessions)
    async with tenant_transaction(sessions, org_id) as tx:
        tx.add_all([event(org_id, session_id, seq=1), event(org_id, session_id, seq=2)])


async def test_a_session_needs_an_existing_user(sessions: Sessions) -> None:
    org_id, _, project_id, _ = await new_org(sessions)
    with pytest.raises(IntegrityError, match="fk_sessions_created_by_users"):
        async with tenant_transaction(sessions, org_id) as tx:
            tx.add(
                AgentSession(
                    org_id=org_id,
                    project_id=project_id,
                    created_by=uuid4(),
                    state=SessionState.QUEUED,
                    agent="opencode",
                    branch="agent/x",
                )
            )


async def test_event_data_keeps_its_structure(sessions: Sessions) -> None:
    org_id, _, _, session_id = await new_org(sessions)
    data: dict[str, Any] = {
        "text": "naïve café ✓",
        "items": [1, 2.5, None, True],
        "nested": {"a": {}},
    }
    async with tenant_transaction(sessions, org_id) as tx:
        tx.add(
            EventRecord(org_id=org_id, session_id=session_id, seq=1, epoch=0, type="x", data=data)
        )
    async with tenant_transaction(sessions, org_id) as tx:
        assert await tx.scalar(select(EventRecord.data)) == data


@pytest.mark.parametrize(
    "statement",
    [
        "create table intruder (id int)",
        "alter table sessions disable row level security",
        "drop policy tenant on sessions",
        "truncate events",
        "set row_security = off; select 1",
    ],
)
async def test_the_application_role_cannot_change_the_schema(
    sessions: Sessions, statement: str
) -> None:
    with pytest.raises(DBAPIError):
        async with sessions.begin() as tx:
            await tx.execute(text(statement))
            # With row_security off, PostgreSQL refuses any query that a policy would filter.
            await tx.execute(select(AgentSession))
