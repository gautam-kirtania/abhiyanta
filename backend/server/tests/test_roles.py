"""Each process role starts the right things and stops cleanly."""

import asyncio
from typing import Any

import abhiyanta_server.__main__ as entry
import abhiyanta_server.app as app_module
import pytest
import uvicorn
from abhiyanta_server.app import create_app
from abhiyanta_server.gateway import create_gateway_app
from abhiyanta_server.settings import Role, Settings
from abhiyanta_server.worker import run_worker
from fastapi import FastAPI
from fastapi.testclient import TestClient


class FakeWorker:
    def __init__(self) -> None:
        self.started = False
        self.cancelled = False

    async def __call__(self) -> None:
        self.started = True
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            self.cancelled = True
            raise


@pytest.mark.parametrize(("role", "runs_worker"), [(Role.ALL, True), (Role.API, False)])
def test_worker_runs_inside_the_api_only_for_role_all(
    monkeypatch: pytest.MonkeyPatch, role: Role, runs_worker: bool
) -> None:
    worker = FakeWorker()
    monkeypatch.setattr(app_module, "run_worker", worker)

    with TestClient(create_app(Settings(role=role))) as client:
        client.get("/healthz")
        assert worker.started is runs_worker

    assert worker.cancelled is runs_worker


async def test_the_worker_waits_until_cancelled() -> None:
    task = asyncio.create_task(run_worker())
    await asyncio.sleep(0.01)
    assert not task.done()
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task


def test_gateway_answers_liveness_and_nothing_else() -> None:
    with TestClient(create_gateway_app()) as client:
        assert client.get("/healthz").json() == {"status": "ok"}
        assert client.get("/api/v1/health").status_code == 404


@pytest.mark.parametrize(
    ("role", "expected"),
    [(Role.ALL, "Abhiyanta"), (Role.API, "Abhiyanta"), (Role.GATEWAY, "Abhiyanta gateway")],
)
def test_main_serves_the_right_app(
    monkeypatch: pytest.MonkeyPatch, role: Role, expected: str
) -> None:
    served: dict[str, Any] = {}

    def fake_run(app: FastAPI, *, host: str, port: int) -> None:
        served.update(title=app.title, host=host, port=port)

    monkeypatch.setenv("ABHIYANTA_ROLE", role.value)
    monkeypatch.setenv("ABHIYANTA_PORT", "8123")
    monkeypatch.setattr(uvicorn, "run", fake_run)
    entry.main()

    assert served == {"title": expected, "host": "127.0.0.1", "port": 8123}


def test_main_runs_the_worker_without_a_web_server(monkeypatch: pytest.MonkeyPatch) -> None:
    ran: list[str] = []

    async def fake_worker() -> None:
        ran.append("worker")

    def fake_serve(*args: object, **kwargs: object) -> None:
        ran.append("uvicorn")

    monkeypatch.setenv("ABHIYANTA_ROLE", "worker")
    monkeypatch.setattr(entry, "run_worker", fake_worker)
    monkeypatch.setattr(uvicorn, "run", fake_serve)
    entry.main()

    assert ran == ["worker"]
