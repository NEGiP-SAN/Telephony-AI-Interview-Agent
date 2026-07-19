import asyncio
import json
import logging
import os

from dotenv import load_dotenv
from httpx import AsyncClient
from livekit.agents import (
    AgentServer,
    AgentSession,
    ConversationItemAddedEvent,
    JobContext,
    PreemptiveGenerationOptions,
    TurnHandlingOptions,
    cli,
    inference,
    room_io,
)
from livekit.plugins import ai_coustics
from livekit.rtc import RemoteParticipant

from agents.assistant import Assistant
from pipelines import stt, tts
from src.services import extract_text, load_transcript, save_transcript

logger = logging.getLogger("agent")

load_dotenv()

server = AgentServer()


@server.rtc_session(agent_name="my-agent")
async def my_agent(ctx: JobContext):
    # ctx.job.metadata is the JSON string we passed in dispatch_interview_call()
    try:
        job_metadata = json.loads(ctx.job.metadata)
    except json.JSONDecodeError:
        logger.warning("Job metadata was not valid JSON: %r", ctx.job.metadata)
        job_metadata = {}

    interview_id = job_metadata.get("interview_id")
    candidate_name = job_metadata.get("candidate_name")

    ctx.log_context_fields = {
        "room": ctx.room.name,
        # "interview_id": interview_id,
    }

    session = AgentSession(
        stt=stt.create_stt(),
        tts=tts.create_tts(),
        turn_handling=TurnHandlingOptions(
            turn_detection=inference.TurnDetector(),
            interruption={"mode": "adaptive"},
            preemptive_generation=PreemptiveGenerationOptions(enabled=True),
        ),
    )

    if interview_id is not None:
        # Save the transcript after every conversation turn
        # so that previously captured transcriptions are not lost if an error occurs
        @session.on("conversation_item_added")
        def _on_turn(event: ConversationItemAddedEvent):
            message = event.item
            attr = hasattr(message, "role")
            roles = ("user", "assistant")
            if not attr or message.role not in roles:
                return
            speaker = "candidate" if message.role == "user" else "agent"
            text = extract_text(message.content)

            asyncio.create_task(  # noqa: RUF006
                asyncio.to_thread(
                    save_transcript,
                    ctx.room.name,
                    speaker,
                    text,
                )
            )

        async def notify_started():
            async with AsyncClient() as client:
                await client.post(
                    f"{os.getenv('FRONTEND_URL')}/interviews/{interview_id}/start"
                )

        @ctx.room.on("participant_attributes_changed")
        def _on_attributes_changed(
            changed_attrs: dict,
            _participant: RemoteParticipant,
        ):
            call_status = changed_attrs.get("sip.callStatus")
            if call_status == "active":
                # logger.info(f"Call Status: {call_status}")
                asyncio.create_task(notify_started())  # noqa: RUF006

        async def mark_complete(client: AsyncClient):
            await client.post(
                f"{os.getenv('FRONTEND_URL')}/interviews/{interview_id}/complete"
            )

        async def upload_transcripts(client: AsyncClient):
            transcript = await asyncio.to_thread(load_transcript, ctx.room.name)
            await client.post(
                f"{os.getenv('FRONTEND_URL')}/interviews/{interview_id}/transcripts",
                json=transcript,
            )

        async def cleanup():
            async with AsyncClient() as client:
                await mark_complete(client)
                await upload_transcripts(client)

        ctx.add_shutdown_callback(cleanup)

    await session.start(
        agent=Assistant(ctx=ctx, candidate_name=candidate_name),
        room=ctx.room,
        room_options=room_io.RoomOptions(
            delete_room_on_close=True,
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=ai_coustics.audio_enhancement(
                    model=ai_coustics.EnhancerModel.QUAIL_VF_S
                ),
            ),
        ),
    )


if __name__ == "__main__":
    cli.run_app(server)
