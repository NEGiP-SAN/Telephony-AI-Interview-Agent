import asyncio
import json
import logging
from typing import Annotated
from uuid import UUID

from fastapi import (
    Depends,
    FastAPI,
    HTTPException,
    Request,
    status,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.database import get_db
from app.helper import mark_ended, mark_started
from app.models import (
    InterviewCall,
    InterviewStatus,
    InterviewTurn,
)
from app.schemas import (
    InterviewCreate,
    InterviewCreateResponse,
    InterviewOut,
    TurnOut,
)
from app.services.event_manager import interview_events
from app.services.livekit_services import (
    create_room,
    dispatch_interview_call,
)

logger = logging.getLogger("backend")

app = FastAPI(title="Interview Dispatch API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post(
    "/interviews",
    response_model=InterviewCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_interview(
    payload: InterviewCreate,
    db: AsyncSession = Depends(get_db),
):
    room_name = create_room()

    interview = InterviewCall(
        candidate_name=payload.candidate_name,
        phone_number=payload.phone_number,
        room_name=room_name,
        status=InterviewStatus.PENDING,
    )

    db.add(interview)

    await db.commit()
    await db.refresh(interview)

    interview.status = InterviewStatus.DIALING
    await db.commit()

    interview_events.publish(
        interview_id=interview.id,
        status=interview.status.value,
    )

    try:
        await dispatch_interview_call(
            interview_id=interview.id,
            candidate_name=interview.candidate_name,
            phone_number=interview.phone_number,
            room_name=room_name,
        )

    except Exception:
        interview.status = InterviewStatus.FAILED
        await db.commit()

        interview_events.publish(
            interview_id=interview.id,
            status=interview.status.value,
        )

        logger.exception(
            "Failed to dispatch interview %s",
            interview.id,
        )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to place the call",
        )

    return InterviewCreateResponse(
        id=interview.id,
        room_name=room_name,
        status=interview.status,
    )


@app.post("/interviews/{interview_id}/start")
async def start_interview(interview_id: UUID):
    interview = await mark_started(interview_id)

    if interview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found",
        )

    interview_events.publish(
        interview_id=interview.id,
        status=interview.status.value,
    )

    return {"message": "Interview started"}


@app.post("/interviews/{interview_id}/complete")
async def complete_interview(interview_id: UUID):
    interview = await mark_ended(interview_id)

    if interview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found",
        )

    interview_events.publish(
        interview_id=interview.id,
        status=interview.status.value,
    )

    return {"message": "Interview completed"}


@app.post(
    "/interviews/{interview_id}/transcripts",
    response_model=list[TurnOut],
    status_code=status.HTTP_201_CREATED,
)
async def add_transcripts(
    interview_id: UUID,
    transcripts: list[TurnOut],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    saved_transcriptions = [
        InterviewTurn(
            interview_id=interview_id,
            speaker=log.speaker,
            message=log.message,
            created_at=log.created_at,
        )
        for log in transcripts
    ]

    db.add_all(saved_transcriptions)

    try:
        await db.commit()

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("Failed to save transcriptions")

        raise

    return saved_transcriptions


@app.get(
    "/interviews/{interview_id}",
    response_model=InterviewOut,
)
async def get_interview(
    interview_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(InterviewCall)
        .where(InterviewCall.id == interview_id)
        .options(selectinload(InterviewCall.turns))
    )

    interview = result.scalar_one_or_none()

    if interview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found",
        )

    return interview


@app.get("/interviews/{interview_id}/events")
async def interview_status_events(
    interview_id: UUID,
    request: Request,
):
    queue, latest_event = interview_events.subscribe(
        interview_id=interview_id,
    )

    async def event_generator():
        try:
            # Send the latest known status immediately
            if latest_event is not None:
                # SSE messages follow a predefined format:
                # data: <message data>\n\n
                # The blank line (\n\n) marks the end of an event
                yield f"data: {json.dumps(latest_event)}\n\n"

            while not await request.is_disconnected():
                try:
                    event = await asyncio.wait_for(
                        queue.get(),
                        timeout=10,
                    )

                    yield f"data: {json.dumps(event)}\n\n"

                except asyncio.TimeoutError:
                    # Keep the SSE connection alive
                    yield ": keep-alive\n\n"

        finally:
            interview_events.unsubscribe(
                interview_id=interview_id,
                queue=queue,
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
