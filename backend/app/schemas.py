from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models import InterviewStatus, Speaker


class InterviewCreate(BaseModel):
    candidate_name: str = Field(min_length=2, max_length=60)
    phone_number: str = Field(
        min_length=8,
        max_length=15,
        description="E.164 format, e.g. +14155551234",
    )


class InterviewCreateResponse(BaseModel):
    id: UUID
    room_name: str
    status: InterviewStatus


class TurnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    speaker: Speaker
    message: str
    created_at: datetime


class InterviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_name: str
    phone_number: str
    room_name: str
    status: InterviewStatus
    created_at: datetime
    started_at: datetime | None
    ended_at: datetime | None
    duration_seconds: int | None
    turns: list[TurnOut] = []
