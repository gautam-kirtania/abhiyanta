"""The interface every agent adapter implements."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Literal, Protocol
from uuid import UUID

CredentialMode = Literal["gateway", "sandbox"]
"""``gateway``: the model key stays outside the sandbox. ``sandbox``: it is placed inside."""


@dataclass(frozen=True, slots=True)
class SessionContext:
    session_id: UUID
    workspace: PurePosixPath
    model: str | None = None


@dataclass(frozen=True, slots=True)
class LaunchSpec:
    command: tuple[str, ...]
    env: Mapping[str, str] = field(default_factory=dict[str, str])
    config_files: Mapping[str, str] = field(default_factory=dict[str, str])


class AgentAdapter(Protocol):
    @property
    def id(self) -> str: ...

    @property
    def credential_mode(self) -> CredentialMode: ...

    def launch(self, ctx: SessionContext) -> LaunchSpec: ...
