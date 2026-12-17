"""Session states and the moves allowed between them.

Only the orchestrator changes a session's state.
"""

from enum import StrEnum


class SessionState(StrEnum):
    QUEUED = "queued"
    STARTING = "starting"
    RUNNING = "running"
    IDLE = "idle"
    NEEDS_YOU = "needs_you"
    SUSPENDED = "suspended"
    FAILED = "failed"
    CANCELLED = "cancelled"
    ARCHIVED = "archived"


S = SessionState

# A session that is not starting or running can be cancelled or archived.
_CLOSE = frozenset({S.CANCELLED, S.ARCHIVED})

TRANSITIONS: dict[SessionState, frozenset[SessionState]] = {
    S.QUEUED: frozenset({S.STARTING}) | _CLOSE,
    S.STARTING: frozenset({S.RUNNING, S.FAILED}),
    # RUNNING -> FAILED covers a lost sandbox.
    S.RUNNING: frozenset({S.IDLE, S.NEEDS_YOU, S.FAILED}),
    S.IDLE: frozenset({S.RUNNING, S.SUSPENDED}) | _CLOSE,
    S.NEEDS_YOU: frozenset({S.RUNNING, S.SUSPENDED}) | _CLOSE,
    S.SUSPENDED: frozenset({S.STARTING}) | _CLOSE,
    # FAILED -> STARTING is a retry.
    S.FAILED: frozenset({S.STARTING}) | _CLOSE,
    S.CANCELLED: frozenset({S.ARCHIVED}),
    S.ARCHIVED: frozenset(),
}


def can_transition(current: SessionState, new: SessionState) -> bool:
    return new in TRANSITIONS[current]
