from datetime import UTC, datetime
from uuid import uuid4

import pytest
from abhiyanta_protocol import EventType, SessionEvent
from pydantic import ValidationError

NOW = datetime(2026, 12, 17, 10, 0, tzinfo=UTC)


def event(**changes: object) -> SessionEvent:
    fields: dict[str, object] = {
        "session_id": uuid4(),
        "seq": 1,
        "type": "message.final",
        "data": {"text": "done"},
        "at": NOW,
    }
    fields.update(changes)
    return SessionEvent.model_validate(fields)


def test_event_type_names_are_stable() -> None:
    assert {t.value for t in EventType} == {
        "session.state",
        "turn.started",
        "turn.finished",
        "message.final",
        "plan.updated",
        "tool.started",
        "tool.output",
        "tool.finished",
        "approval.requested",
        "approval.resolved",
        "diff.updated",
        "usage.reported",
    }


def test_parses_a_valid_event() -> None:
    parsed = event()
    assert parsed.type is EventType.MESSAGE_FINAL
    assert parsed.turn_id is None


@pytest.mark.parametrize("seq", [0, -1])
def test_seq_starts_at_one(seq: int) -> None:
    with pytest.raises(ValidationError, match="seq"):
        event(seq=seq)


def test_rejects_an_unknown_type() -> None:
    with pytest.raises(ValidationError, match="type"):
        event(type="message.partial")


@pytest.mark.parametrize("field", ["session_id", "seq", "type", "data", "at"])
def test_required_fields(field: str) -> None:
    fields = event().model_dump()
    del fields[field]
    with pytest.raises(ValidationError, match=field):
        SessionEvent.model_validate(fields)


def test_round_trips_through_json() -> None:
    original = event(turn_id=uuid4(), data={"nested": {"list": [1, 2]}})
    assert SessionEvent.model_validate_json(original.model_dump_json()) == original


def test_serialises_type_as_its_name() -> None:
    assert event().model_dump(mode="json")["type"] == "message.final"
