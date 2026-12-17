import dataclasses
from pathlib import PurePosixPath
from uuid import uuid4

import pytest
from abhiyanta_adapters import AgentAdapter, LaunchSpec, OpenCodeAdapter, SessionContext


def context(model: str | None = None) -> SessionContext:
    return SessionContext(session_id=uuid4(), workspace=PurePosixPath("/workspace"), model=model)


def test_identity() -> None:
    adapter: AgentAdapter = OpenCodeAdapter()
    assert adapter.id == "opencode"
    assert adapter.credential_mode == "gateway"


def test_opencode_runs_as_an_acp_server() -> None:
    spec = OpenCodeAdapter().launch(context())

    assert spec.command == ("opencode", "acp")
    assert spec.env == {}
    assert spec.config_files == {}


def test_gateway_mode_puts_no_key_in_the_environment() -> None:
    spec = OpenCodeAdapter().launch(context(model="some-model"))
    assert not any("KEY" in name or "TOKEN" in name for name in spec.env)


def test_launch_specs_do_not_share_defaults() -> None:
    first, second = LaunchSpec(command=("a",)), LaunchSpec(command=("b",))
    assert first.env is not second.env


def test_values_are_immutable() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        context().model = "other"  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        LaunchSpec(command=("a",)).command = ("b",)  # type: ignore[misc]
