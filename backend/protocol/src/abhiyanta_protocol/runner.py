"""Names of the messages on the WebSocket between a runner and the server."""

from enum import StrEnum

PROTOCOL_VERSION = 1


class RunnerToServer(StrEnum):
    HELLO = "hello"
    EVENT = "event"
    HEARTBEAT = "heartbeat"
    SNAPSHOT_DONE = "snapshot.done"
    TERMINAL_DATA = "terminal.data"


class ServerToRunner(StrEnum):
    WELCOME = "welcome"
    PROMPT = "prompt"
    APPROVAL_DECISION = "approval.decision"
    CANCEL = "cancel"
    SNAPSHOT = "snapshot"
    SHUTDOWN = "shutdown"
    TERMINAL_OPEN = "terminal.open"
