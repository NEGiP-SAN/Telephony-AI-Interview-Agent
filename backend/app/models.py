import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class InterviewStatus(str, enum.Enum):
    PENDING = "pending"  # row created, nothing dispatched yet
    DIALING = "dialing"  # agent dispatched, SIP call placed
    IN_PROGRESS = "in_progress"  # candidate picked up, session started
    COMPLETED = "completed"
    FAILED = "failed"
    NO_ANSWER = "no_answer"


class Speaker(str, enum.Enum):
    AGENT = "agent"
    CANDIDATE = "candidate"


class InterviewCall(Base):
    __tablename__ = "interview_calls"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    candidate_name: Mapped[str] = mapped_column(String(60))
    phone_number: Mapped[str] = mapped_column(String(15))
    room_name: Mapped[str] = mapped_column(String(64), unique=True, index=True)

    status: Mapped[InterviewStatus] = mapped_column(
        Enum(InterviewStatus, native_enum=False),
        default=InterviewStatus.PENDING,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)

    turns: Mapped[list["InterviewTurn"]] = relationship(
        back_populates="call",
        cascade="all, delete-orphan",
        order_by="InterviewTurn.created_at",
    )


class InterviewTurn(Base):
    __tablename__ = "interview_turns"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    interview_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("interview_calls.id", ondelete="CASCADE")
    )

    speaker: Mapped[Speaker] = mapped_column(Enum(Speaker, native_enum=False))
    message: Mapped[str] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    call: Mapped["InterviewCall"] = relationship(back_populates="turns")
