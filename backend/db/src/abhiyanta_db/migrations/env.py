import os

from abhiyanta_db.migrate import URL_VARIABLE
from abhiyanta_db.models import Base
from alembic import context
from sqlalchemy import create_engine, pool


def run() -> None:
    url = context.config.attributes.get("url") or os.environ[URL_VARIABLE]
    engine = create_engine(url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()


run()
