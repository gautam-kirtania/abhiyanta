import dataclasses
from collections.abc import Awaitable, Callable
from uuid import uuid4

import pytest
from abhiyanta_drivers import (
    DockerDriver,
    KubernetesDriver,
    SandboxDriver,
    SandboxHandle,
    SandboxSpec,
    SnapshotRef,
)

SPEC = SandboxSpec(session_id=uuid4(), org_id=uuid4(), image="abhiyanta/sandbox")
HANDLE = SandboxHandle(driver="test", id="abc")
CALLS: dict[str, Callable[[SandboxDriver], Awaitable[object]]] = {
    "create": lambda d: d.create(SPEC),
    "suspend": lambda d: d.suspend(HANDLE),
    "resume": lambda d: d.resume(SnapshotRef(key="k"), SPEC),
    "destroy": lambda d: d.destroy(HANDLE),
    "list_all": lambda d: d.list_all(),
}


def test_default_resources_match_the_design() -> None:
    assert (SPEC.cpus, SPEC.memory_gb, SPEC.disk_gb) == (2, 4, 20)


def test_values_are_immutable_and_hashable() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        HANDLE.id = "other"  # type: ignore[misc]
    assert len({HANDLE, SandboxHandle(driver="test", id="abc")}) == 1


@pytest.mark.parametrize("driver", [DockerDriver(), KubernetesDriver()], ids=type)
@pytest.mark.parametrize("call", sorted(CALLS))
async def test_unbuilt_drivers_fail_loudly(driver: SandboxDriver, call: str) -> None:
    with pytest.raises(NotImplementedError):
        await CALLS[call](driver)
