from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    """Payload for creating a new user."""

    name: str
    email: str


class UserResponse(BaseModel):
    """User as returned from the API (ORM-compatible)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    created_at: datetime


class EventCreate(BaseModel):
    """Payload for creating a new event log entry."""

    user_id: int
    event_type: str
    description: str | None = None


class EventResponse(BaseModel):
    """Event as returned from the API (ORM-compatible)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_type: str
    description: str | None
    created_at: datetime


class UserSummaryResponse(BaseModel):
    """User name, total event count, and latest event (null if none)."""

    name: str
    total_events: int
    most_recent_event: EventResponse | None
