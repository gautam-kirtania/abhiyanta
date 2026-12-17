"""A throwaway database for tests."""

import os
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass

from sqlalchemy import create_engine, make_url, text

from abhiyanta_db.migrate import upgrade

APP_ROLE = "abhiyanta_app"
NAME = "abhiyanta_test"


@dataclass(frozen=True, slots=True)
class ScratchDatabase:
    owner_url: str
    app_url: str


@contextmanager
def scratch_database() -> Generator[ScratchDatabase]:
    """Create, migrate and finally drop the ``abhiyanta_test`` database."""
    admin_url = os.environ.get(
        "ABHIYANTA_TEST_DATABASE_URL",
        "postgresql+psycopg://abhiyanta:abhiyanta@localhost:5432/abhiyanta",
    )
    password = os.environ.get("ABHIYANTA_TEST_APP_PASSWORD", APP_ROLE)
    admin = create_engine(
        admin_url, isolation_level="AUTOCOMMIT", connect_args={"connect_timeout": 3}
    )
    drop = text(f"drop database if exists {NAME} with (force)")

    with admin.connect() as connection:
        connection.execute(drop)
        connection.execute(text(f"create database {NAME}"))
        role = text("select 1 from pg_roles where rolname = :name")
        if not connection.scalar(role, {"name": APP_ROLE}):
            connection.execute(text(f"create role {APP_ROLE} login password '{password}'"))

    url = make_url(admin_url).set(database=NAME)
    owner_url = url.render_as_string(hide_password=False)
    app_url = url.set(username=APP_ROLE, password=password).render_as_string(hide_password=False)
    try:
        upgrade(owner_url)
        yield ScratchDatabase(owner_url, app_url)
    finally:
        with admin.connect() as connection:
            connection.execute(drop)
        admin.dispose()
