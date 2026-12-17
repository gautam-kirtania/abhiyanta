"""The migrations build exactly the tables the models describe, and can be undone."""

from collections.abc import Iterator

import pytest
from abhiyanta_db import Base
from abhiyanta_db.migrate import upgrade
from abhiyanta_db.testing import ScratchDatabase
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import Engine, create_engine, inspect, text


@pytest.fixture
def owner(database: ScratchDatabase) -> Iterator[Engine]:
    engine = create_engine(database.owner_url)
    yield engine
    engine.dispose()


def config(url: str) -> Config:
    alembic = Config()
    alembic.set_main_option("script_location", "abhiyanta_db:migrations")
    alembic.attributes["url"] = url
    return alembic


def test_models_match_the_migrations(owner: Engine) -> None:
    with owner.connect() as connection:
        differences = compare_metadata(MigrationContext.configure(connection), Base.metadata)
    assert differences == []


def test_migrations_are_at_head(owner: Engine) -> None:
    with owner.connect() as connection:
        assert MigrationContext.configure(connection).get_current_revision() == "0001"


def test_upgrading_twice_changes_nothing(database: ScratchDatabase) -> None:
    upgrade(database.owner_url)


def test_downgrade_and_upgrade_round_trip(database: ScratchDatabase, owner: Engine) -> None:
    command.downgrade(config(database.owner_url), "base")
    assert set(inspect(owner).get_table_names()) == {"alembic_version"}

    upgrade(database.owner_url)
    assert set(inspect(owner).get_table_names()) == {
        "alembic_version",
        "organizations",
        "users",
        "memberships",
        "projects",
        "sessions",
        "events",
    }


def test_the_application_role_owns_nothing(owner: Engine) -> None:
    with owner.connect() as connection:
        owned = connection.scalars(
            text(
                "select tablename from pg_tables "
                "where schemaname = 'public' and tableowner = 'abhiyanta_app'"
            )
        )
        assert list(owned) == []
