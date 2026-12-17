"""Sandboxes on Docker (with gVisor) on one host. Not implemented yet."""

from abhiyanta_drivers.base import SandboxHandle, SandboxSpec, SnapshotRef


class DockerDriver:
    async def create(self, spec: SandboxSpec) -> SandboxHandle:
        raise NotImplementedError

    async def suspend(self, handle: SandboxHandle) -> SnapshotRef:
        raise NotImplementedError

    async def resume(self, ref: SnapshotRef, spec: SandboxSpec) -> SandboxHandle:
        raise NotImplementedError

    async def destroy(self, handle: SandboxHandle) -> None:
        raise NotImplementedError

    async def list_all(self) -> list[SandboxHandle]:
        raise NotImplementedError
