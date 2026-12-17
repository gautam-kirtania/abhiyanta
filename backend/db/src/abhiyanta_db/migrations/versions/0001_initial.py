"""Tenants, projects, sessions and the event log, with row-level security.

Revision ID: 0001
Revises:
"""

from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

APP_ROLE = "abhiyanta_app"
# NULL when no organization is set, so that no row matches.
CURRENT_ORG = "nullif(current_setting('app.org_id', true), '')::uuid"
TENANT_TABLES = {
    "organizations": "id",
    "memberships": "org_id",
    "projects": "org_id",
    "sessions": "org_id",
    "events": "org_id",
}
STATES = (
    "'queued', 'starting', 'running', 'idle', 'needs_you', "
    "'suspended', 'failed', 'cancelled', 'archived'"
)


def _uuid(name: str, *, nullable: bool = False) -> sa.Column[Any]:
    return sa.Column(name, sa.Uuid(), nullable=nullable)


def _text(name: str, *, default: str | None = None, nullable: bool = False) -> sa.Column[Any]:
    return sa.Column(name, sa.Text(), nullable=nullable, server_default=default)


def _timestamp(name: str) -> sa.Column[Any]:
    return sa.Column(name, sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now())


def _counter(name: str, kind: type[sa.Integer] = sa.Integer) -> sa.Column[Any]:
    return sa.Column(name, kind(), nullable=False, server_default=sa.text("0"))


def _org_reference(table: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint(
        ["org_id"],
        ["organizations.id"],
        name=f"fk_{table}_org_id_organizations",
        ondelete="CASCADE",
    )


def upgrade() -> None:
    op.execute(
        """
        do $$ begin
          if not exists (select 1 from pg_roles where rolname = 'abhiyanta_app') then
            raise exception 'role abhiyanta_app must exist before migrating';
          end if;
        end $$
        """
    )

    op.create_table(
        "organizations",
        _uuid("id"),
        _text("slug"),
        sa.Column(
            "plan_limits",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        _timestamp("created_at"),
        sa.PrimaryKeyConstraint("id", name="pk_organizations"),
        sa.UniqueConstraint("slug", name="uq_organizations_slug"),
    )
    op.create_table(
        "users",
        _uuid("id"),
        _text("email"),
        _text("display_name"),
        _timestamp("created_at"),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_table(
        "memberships",
        _uuid("org_id"),
        _uuid("user_id"),
        _text("role"),
        _timestamp("created_at"),
        sa.PrimaryKeyConstraint("org_id", "user_id", name="pk_memberships"),
        _org_reference("memberships"),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_memberships_user_id_users", ondelete="CASCADE"
        ),
        sa.CheckConstraint(
            "role in ('owner', 'admin', 'member', 'viewer')", name="ck_memberships_role"
        ),
    )
    op.create_table(
        "projects",
        _uuid("id"),
        _uuid("org_id"),
        _text("name"),
        _text("default_branch", default="main"),
        _timestamp("created_at"),
        sa.PrimaryKeyConstraint("id", name="pk_projects"),
        _org_reference("projects"),
        sa.UniqueConstraint("id", "org_id", name="uq_projects_id_org_id"),
        sa.UniqueConstraint("org_id", "name", name="uq_projects_org_id_name"),
    )
    op.create_table(
        "sessions",
        _uuid("id"),
        _uuid("org_id"),
        _uuid("project_id"),
        _uuid("created_by"),
        _text("state"),
        _counter("state_version"),
        _counter("sandbox_epoch"),
        _counter("last_seq", sa.BigInteger),
        _text("agent"),
        _text("model", nullable=True),
        _text("branch"),
        _text("visibility", default="project"),
        _timestamp("created_at"),
        sa.PrimaryKeyConstraint("id", name="pk_sessions"),
        _org_reference("sessions"),
        sa.ForeignKeyConstraint(
            ["project_id", "org_id"],
            ["projects.id", "projects.org_id"],
            name="fk_sessions_project_id_org_id_projects",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], name="fk_sessions_created_by_users"),
        sa.UniqueConstraint("id", "org_id", name="uq_sessions_id_org_id"),
        sa.CheckConstraint(f"state in ({STATES})", name="ck_sessions_state"),
        sa.CheckConstraint("visibility in ('project', 'private')", name="ck_sessions_visibility"),
    )
    op.create_index("ix_sessions_org_id_state", "sessions", ["org_id", "state"])
    op.create_table(
        "events",
        _uuid("session_id"),
        sa.Column("seq", sa.BigInteger(), autoincrement=False, nullable=False),
        _uuid("org_id"),
        _uuid("turn_id", nullable=True),
        sa.Column("epoch", sa.Integer(), nullable=False),
        sa.Column("runner_seq", sa.BigInteger(), nullable=True),
        _text("type"),
        sa.Column("data", postgresql.JSONB(), nullable=False),
        _timestamp("at"),
        sa.PrimaryKeyConstraint("session_id", "seq", name="pk_events"),
        sa.ForeignKeyConstraint(
            ["session_id", "org_id"],
            ["sessions.id", "sessions.org_id"],
            name="fk_events_session_id_org_id_sessions",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "session_id", "epoch", "runner_seq", name="uq_events_session_id_epoch_runner_seq"
        ),
    )

    for table, column in TENANT_TABLES.items():
        op.execute(f"alter table {table} enable row level security")
        op.execute(f"alter table {table} force row level security")
        op.execute(f"create policy tenant on {table} using ({column} = {CURRENT_ORG})")

    op.execute(
        "grant select, insert, update, delete "
        f"on organizations, users, memberships, projects, sessions to {APP_ROLE}"
    )
    # The event log is append-only for the application.
    op.execute(f"grant select, insert on events to {APP_ROLE}")


def downgrade() -> None:
    for table in ("events", "sessions", "projects", "memberships", "users", "organizations"):
        op.drop_table(table)
