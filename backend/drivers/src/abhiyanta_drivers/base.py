"""The interface every sandbox driver implements."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True, slots=True)
class SandboxSpec:
    session_id: UUID
    org_id: UUID
    image: str
    cpus: int = 2
    memory_gb: int = 4
    disk_gb: int = 20


@dataclass(frozen=True, slots=True)
class SandboxHandle:
    driver: str
    id: str


@dataclass(frozen=True, slots=True)
class SnapshotRef:
    key: str


class SandboxDriver(Protocol):
    async def create(self, spec: SandboxSpec) -> SandboxHandle: ...
    async def suspend(self, handle: SandboxHandle) -> SnapshotRef: ...
    async def resume(self, ref: SnapshotRef, spec: SandboxSpec) -> SandboxHandle: ...
    async def destroy(self, handle: SandboxHandle) -> None: ...
    async def list_all(self) -> list[SandboxHandle]:
        """Every sandbox that exists, so the reconciler can remove orphans."""
        ...
