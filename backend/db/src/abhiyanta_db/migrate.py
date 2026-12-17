"""Apply migrations: ``python -m abhiyanta_db.migrate``.

Connects as the owner of the tables (ABHIYANTA_MIGRATION_DATABASE_URL), not as the
application role.
"""

import os

from alembic import command
from alembic.config import Config

URL_VARIABLE = "ABHIYANTA_MIGRATION_DATABASE_URL"


def upgrade(url: str, revision: str = "head") -> None:
    config = Config()
    config.set_main_option("script_location", "abhiyanta_db:migrations")
    config.attributes["url"] = url
    command.upgrade(config, revision)


if __name__ == "__main__":
    upgrade(os.environ[URL_VARIABLE])
