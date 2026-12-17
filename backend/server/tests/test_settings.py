import pytest
from abhiyanta_server.settings import Role, Settings
from pydantic import ValidationError


def test_defaults_suit_local_development(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("ABHIYANTA_ROLE", "ABHIYANTA_HOST", "ABHIYANTA_PORT", "ABHIYANTA_DATABASE_URL"):
        monkeypatch.delenv(name, raising=False)
    settings = Settings()
    assert settings.role is Role.ALL
    assert settings.host == "127.0.0.1"
    assert settings.port == 8000
    assert "abhiyanta_app@" in settings.database_url


def test_reads_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ABHIYANTA_ROLE", "worker")
    monkeypatch.setenv("ABHIYANTA_PORT", "9000")
    monkeypatch.setenv("ABHIYANTA_DATABASE_URL", "postgresql+psycopg://u:p@db/x")
    settings = Settings()
    assert (settings.role, settings.port) == (Role.WORKER, 9000)
    assert settings.database_url == "postgresql+psycopg://u:p@db/x"


@pytest.mark.parametrize(("name", "value"), [("ABHIYANTA_ROLE", "admin"), ("ABHIYANTA_PORT", "x")])
def test_rejects_bad_values(monkeypatch: pytest.MonkeyPatch, name: str, value: str) -> None:
    monkeypatch.setenv(name, value)
    with pytest.raises(ValidationError):
        Settings()
