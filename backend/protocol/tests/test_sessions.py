from itertools import pairwise

import pytest
from abhiyanta_protocol import TRANSITIONS, SessionState, can_transition

S = SessionState


def test_every_state_has_a_rule() -> None:
    assert set(TRANSITIONS) == set(SessionState)


@pytest.mark.parametrize(
    "path",
    [
        [S.QUEUED, S.STARTING, S.RUNNING, S.IDLE, S.RUNNING],
        [S.RUNNING, S.NEEDS_YOU, S.RUNNING],
        [S.NEEDS_YOU, S.SUSPENDED, S.STARTING],
        [S.STARTING, S.FAILED, S.STARTING],
        [S.IDLE, S.CANCELLED, S.ARCHIVED],
    ],
)
def test_allowed_paths(path: list[SessionState]) -> None:
    for current, new in pairwise(path):
        assert can_transition(current, new), f"{current} -> {new}"


@pytest.mark.parametrize(
    ("current", "new"),
    [(S.QUEUED, S.RUNNING), (S.RUNNING, S.ARCHIVED), (S.ARCHIVED, S.STARTING)],
)
def test_forbidden_moves(current: SessionState, new: SessionState) -> None:
    assert not can_transition(current, new)
