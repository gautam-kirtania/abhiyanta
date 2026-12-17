import os
from collections.abc import Iterator

import pytest
from abhiyanta_db.testing import ScratchDatabase, scratch_database
from sqlalchemy.exc import OperationalError


@pytest.fixture(scope="session")
def database() -> Iterator[ScratchDatabase]:
    try:
        with scratch_database() as scratch:
            yield scratch
    except OperationalError as error:
        # Locally, tests that need PostgreSQL are skipped. In CI they must run.
        if os.environ.get("CI"):
            raise
        pytest.skip(f"PostgreSQL is not reachable: {error.orig}")
