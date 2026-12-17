"""The session event log: everything a user sees is rebuilt from it."""

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class EventType(StrEnum):
    SESSION_STATE = "session.state"
    TURN_STARTED = "turn.started"
    TURN_FINISHED = "turn.finished"
    MESSAGE_FINAL = "message.final"
    PLAN_UPDATED = "plan.updated"
    TOOL_STARTED = "tool.started"
    TOOL_OUTPUT = "tool.output"
    TOOL_FINISHED = "tool.finished"
    APPROVAL_REQUESTED = "approval.requested"
    APPROVAL_RESOLVED = "approval.resolved"
    DIFF_UPDATED = "diff.updated"
    USAGE_REPORTED = "usage.reported"


class SessionEvent(BaseModel):
    """One stored event. ``seq`` is unique and increasing within a session."""

    session_id: UUID
    seq: int = Field(ge=1)
    type: EventType
    data: dict[str, Any]
    turn_id: UUID | None = None
    at: datetime
