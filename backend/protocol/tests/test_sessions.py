from itertools import pairwise

import pytest
from abhiyanta_protocol import TRANSITIONS, SessionState, can_transition

S = SessionState
QUIET = {S.QUEUED, S.IDLE, S.NEEDS_YOU, S.SUSPENDED, S.FAILED}
BUSY = {S.STARTING, S.RUNNING}


def test_every_state_has_a_rule() -> None:
    assert set(TRANSITIONS) == set(SessionState)


def test_every_target_is_a_known_state() -> None:
    for targets in TRANSITIONS.values():
        assert targets <= set(SessionState)


def test_no_state_moves_to_itself() -> None:
    for state, targets in TRANSITIONS.items():
        assert state not in targets


def test_state_values_are_stable() -> None:
    # Stored in the database and sent to the web app, so renaming one is a breaking change.
    assert [s.value for s in SessionState] == [
        "queued",
        "starting",
        "running",
        "idle",
        "needs_you",
        "suspended",
        "failed",
        "cancelled",
        "archived",
    ]


@pytest.mark.parametrize(
    "path",
    [
        pytest.param([S.QUEUED, S.STARTING, S.RUNNING, S.IDLE, S.RUNNING], id="follow-up"),
        pytest.param([S.RUNNING, S.NEEDS_YOU, S.RUNNING], id="answered-in-time"),
        pytest.param([S.NEEDS_YOU, S.SUSPENDED, S.STARTING, S.RUNNING], id="late-answer"),
        pytest.param([S.IDLE, S.SUSPENDED, S.STARTING], id="resume-after-quiet"),
        pytest.param([S.STARTING, S.FAILED, S.STARTING], id="retry-failed-start"),
        pytest.param([S.RUNNING, S.FAILED, S.STARTING], id="retry-lost-sandbox"),
        pytest.param([S.IDLE, S.CANCELLED, S.ARCHIVED], id="cancel-then-archive"),
    ],
)
def test_allowed_paths(path: list[SessionState]) -> None:
    for current, new in pairwise(path):
        assert can_transition(current, new), f"{current} -> {new}"


@pytest.mark.parametrize("state", sorted(QUIET))
def test_quiet_sessions_can_be_cancelled_or_archived(state: SessionState) -> None:
    assert can_transition(state, S.CANCELLED)
    assert can_transition(state, S.ARCHIVED)


@pytest.mark.parametrize("state", sorted(BUSY))
def test_busy_sessions_cannot_be_closed_directly(state: SessionState) -> None:
    assert not can_transition(state, S.CANCELLED)
    assert not can_transition(state, S.ARCHIVED)


def test_archived_is_final() -> None:
    assert TRANSITIONS[S.ARCHIVED] == frozenset()


def test_cancelled_can_only_be_archived() -> None:
    assert TRANSITIONS[S.CANCELLED] == {S.ARCHIVED}


@pytest.mark.parametrize(
    ("current", "new"),
    [
        (S.QUEUED, S.RUNNING),
        (S.QUEUED, S.IDLE),
        (S.STARTING, S.IDLE),
        (S.RUNNING, S.SUSPENDED),
        (S.SUSPENDED, S.RUNNING),
        (S.FAILED, S.RUNNING),
        (S.RUNNING, S.ARCHIVED),
        (S.ARCHIVED, S.STARTING),
        (S.CANCELLED, S.STARTING),
    ],
)
def test_forbidden_moves(current: SessionState, new: SessionState) -> None:
    assert not can_transition(current, new)


def test_every_state_is_reachable_from_queued() -> None:
    seen = {S.QUEUED}
    frontier = [S.QUEUED]
    while frontier:
        for target in TRANSITIONS[frontier.pop()]:
            if target not in seen:
                seen.add(target)
                frontier.append(target)
    assert seen == set(SessionState)


def test_rules_cannot_be_changed_at_runtime() -> None:
    with pytest.raises(AttributeError):
        TRANSITIONS[S.QUEUED].add(S.RUNNING)  # type: ignore[attr-defined]
