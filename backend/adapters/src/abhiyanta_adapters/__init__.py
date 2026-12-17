"""One adapter per coding agent. The runner talks to all of them over ACP."""

from abhiyanta_adapters.base import AgentAdapter, CredentialMode, LaunchSpec, SessionContext
from abhiyanta_adapters.opencode import OpenCodeAdapter

__all__ = [
    "AgentAdapter",
    "CredentialMode",
    "LaunchSpec",
    "OpenCodeAdapter",
    "SessionContext",
]

# Lets the type checker confirm that each adapter matches the interface.
_ADAPTERS: tuple[AgentAdapter, ...] = (OpenCodeAdapter(),)
