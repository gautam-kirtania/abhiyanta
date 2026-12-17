"""Tables. Every tenant-owned table carries ``org_id``, even where a join could derive it.

Row-level security and grants cannot be expressed here; they live in the migrations.
A reference from one tenant-owned table to another includes ``org_id``, because
PostgreSQL's foreign key checks ignore row-level security.
"""

from datetime import datetime
from typing import Any, ClassVar
from uuid import UUID, uuid4

from abhiyanta_protocol import SessionState
from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    MetaData,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

_STATES = ", ".join(f"'{state.value}'" for state in SessionState)


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    type_annotation_map: ClassVar = {
        str: Text,
        datetime: DateTime(timezone=True),
        dict[str, Any]: JSONB,
    }


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    slug: Mapped[str] = mapped_column(unique=True)
    plan_limits: Mapped[dict[str, Any]] = mapped_column(server_default=text("'{}'::jsonb"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class User(Base):
    """A person. Users are not owned by a tenant: one person can join several."""

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(unique=True)
    display_name: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Membership(Base):
    __tablename__ = "memberships"
    __table_args__ = (
        CheckConstraint("role in ('owner', 'admin', 'member', 'viewer')", name="role"),
    )

    org_id: Mapped[UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    role: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        UniqueConstraint("id", "org_id"),
        UniqueConstraint("org_id", "name"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    org_id: Mapped[UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    name: Mapped[str]
    default_branch: Mapped[str] = mapped_column(server_default="main")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class AgentSession(Base):
    """One task conversation."""

    __tablename__ = "sessions"
    __table_args__ = (
        UniqueConstraint("id", "org_id"),
        ForeignKeyConstraint(
            ["project_id", "org_id"], ["projects.id", "projects.org_id"], ondelete="CASCADE"
        ),
        CheckConstraint(f"state in ({_STATES})", name="state"),
        CheckConstraint("visibility in ('project', 'private')", name="visibility"),
        Index(None, "org_id", "state"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    org_id: Mapped[UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    project_id: Mapped[UUID]
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    state: Mapped[str]
    state_version: Mapped[int] = mapped_column(server_default=text("0"))
    sandbox_epoch: Mapped[int] = mapped_column(server_default=text("0"))
    last_seq: Mapped[int] = mapped_column(BigInteger, server_default=text("0"))
    agent: Mapped[str]
    model: Mapped[str | None]
    branch: Mapped[str]
    visibility: Mapped[str] = mapped_column(server_default="project")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class EventRecord(Base):
    """One row of the append-only event log."""

    __tablename__ = "events"
    __table_args__ = (
        ForeignKeyConstraint(
            ["session_id", "org_id"], ["sessions.id", "sessions.org_id"], ondelete="CASCADE"
        ),
        # A runner resends after a reconnect; this makes the repeat harmless.
        UniqueConstraint("session_id", "epoch", "runner_seq"),
    )

    session_id: Mapped[UUID] = mapped_column(primary_key=True)
    seq: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    org_id: Mapped[UUID]
    turn_id: Mapped[UUID | None]
    epoch: Mapped[int]
    runner_seq: Mapped[int | None] = mapped_column(BigInteger)
    type: Mapped[str]
    data: Mapped[dict[str, Any]]
    at: Mapped[datetime] = mapped_column(server_default=func.now())
