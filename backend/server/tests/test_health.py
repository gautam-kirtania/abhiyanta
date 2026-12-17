import pytest
from abhiyanta_db.testing import ScratchDatabase
from abhiyanta_server.api.health import DatabaseStatus, database_status
from abhiyanta_server.app import create_app
from abhiyanta_server.settings import Settings
from fastapi.testclient import TestClient


def test_liveness_needs_no_database() -> None:
    with TestClient(create_app()) as client:
        assert client.get("/healthz").json() == {"status": "ok"}


@pytest.mark.parametrize(
    ("database", "code", "status"),
    [("ok", 200, "ok"), ("unreachable", 503, "unavailable"), ("unsafe_role", 503, "unavailable")],
)
def test_readiness_follows_the_database(database: DatabaseStatus, code: int, status: str) -> None:
    app = create_app()
    app.dependency_overrides[database_status] = lambda: database

    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == code
    assert response.json() == {"status": status, "version": "0.1.0", "database": database}


def test_reports_a_database_that_is_down() -> None:
    settings = Settings(database_url="postgresql+psycopg://nobody:x@127.0.0.1:1/nothing")

    with TestClient(create_app(settings)) as client:
        assert client.get("/api/v1/health").json()["database"] == "unreachable"


def test_ready_with_the_application_role(database: ScratchDatabase) -> None:
    with TestClient(create_app(Settings(database_url=database.app_url))) as client:
        assert client.get("/api/v1/health").json()["database"] == "ok"


def test_not_ready_with_a_superuser(database: ScratchDatabase) -> None:
    with TestClient(create_app(Settings(database_url=database.owner_url))) as client:
        assert client.get("/api/v1/health").json()["database"] == "unsafe_role"


def test_health_answers_unknown_paths_with_404() -> None:
    with TestClient(create_app()) as client:
        assert client.get("/api/v1/nothing-here").status_code == 404


def test_liveness_is_get_only() -> None:
    with TestClient(create_app()) as client:
        assert client.post("/healthz").status_code == 405
