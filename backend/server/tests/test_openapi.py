import json
import runpy

import pytest
from abhiyanta_server.app import create_app
from fastapi.testclient import TestClient


def test_schema_describes_the_health_endpoint() -> None:
    schema = create_app().openapi()
    operation = schema["paths"]["/api/v1/health"]["get"]
    assert operation["operationId"] == "getHealth"
    assert set(operation["responses"]) == {"200", "503"}


def test_internal_routes_are_not_in_the_schema() -> None:
    assert "/healthz" not in create_app().openapi()["paths"]


def test_every_public_path_is_versioned() -> None:
    for path in create_app().openapi()["paths"]:
        assert path.startswith("/api/v1/"), path


def test_docs_are_served_under_the_api_prefix() -> None:
    with TestClient(create_app()) as client:
        assert client.get("/api/v1/docs").status_code == 200
        assert client.get("/api/v1/openapi.json").json()["info"]["title"] == "Abhiyanta"
        assert client.get("/docs").status_code == 404
        assert client.get("/redoc").status_code == 404


def test_the_export_script_prints_the_schema(capsys: pytest.CaptureFixture[str]) -> None:
    runpy.run_module("abhiyanta_server.openapi", run_name="__main__")
    assert json.loads(capsys.readouterr().out) == create_app().openapi()
