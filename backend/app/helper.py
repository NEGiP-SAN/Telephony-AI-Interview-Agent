from datetime import datetime, timezone
from uuid import UUID

from app.database import AsyncSessionLocal
from app.models import InterviewCall, InterviewStatus
from app.services.event_manager import interview_events


async def mark_started(interview_id: UUID) -> InterviewCall | None:
    async with AsyncSessionLocal() as session:
        interview = await session.get(InterviewCall, interview_id)

        if interview:
            interview.status = InterviewStatus.IN_PROGRESS
            interview.started_at = datetime.now(timezone.utc)

            await session.commit()

            interview_events.publish(
                interview_id=interview.id,
                status=interview.status.value,
            )

        return interview


async def mark_ended(interview_id: UUID) -> InterviewCall | None:
    async with AsyncSessionLocal() as session:
        interview = await session.get(InterviewCall, interview_id)

        if interview:
            if not interview.started_at:
                interview.status = InterviewStatus.NO_ANSWER
            else:
                interview.status = InterviewStatus.COMPLETED
                interview.ended_at = datetime.now(timezone.utc)

                duration = (interview.ended_at - interview.started_at).total_seconds()

                interview.duration_seconds = int(duration)

            await session.commit()

            interview_events.publish(
                interview_id=interview.id,
                status=interview.status.value,
            )

        return interview
