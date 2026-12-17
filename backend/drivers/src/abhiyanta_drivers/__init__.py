"""Sandbox drivers. A sandbox is disposable and never the source of truth."""

from abhiyanta_drivers.base import SandboxDriver, SandboxHandle, SandboxSpec, SnapshotRef
from abhiyanta_drivers.docker import DockerDriver
from abhiyanta_drivers.kubernetes import KubernetesDriver

__all__ = [
    "DockerDriver",
    "KubernetesDriver",
    "SandboxDriver",
    "SandboxHandle",
    "SandboxSpec",
    "SnapshotRef",
]

# Lets the type checker confirm that each driver matches the interface.
_DRIVERS: tuple[type[SandboxDriver], ...] = (DockerDriver, KubernetesDriver)
