import json
import uuid

from livekit import api

from app.config import settings


def create_room() -> str:
    return f"interview-{uuid.uuid4().hex[:10]}"


async def dispatch_interview_call(
    *,
    interview_id: uuid.UUID,
    candidate_name: str,
    phone_number: str,
    room_name: str,
) -> None:
    """
    Two calls to the LiveKit server, in order:

    1. create_dispatch — tells LiveKit "spin up my agent worker for this room".
       The agent connects to the (empty) room first and is sitting there
       waiting. We hand it interview_id/candidate_name/phone_number as JSON
       job metadata so it knows who it's about to talk to and where to log
       turns, without the agent needing its own DB round trip to look up.

    2. create_sip_participant — places an outbound phone call through your
       LiveKit outbound SIP trunk. When the call is answered, LiveKit bridges
       the PSTN call into the specified room as a SIP participant, enabling
       the AI agent and the candidate to communicate over the phone.

    Doing dispatch before dialing ensures the agent is ready when the candidate
    answers. If the call is placed first and the agent is slow to start, it may
    miss the beginning of the conversation.
    """

    async with api.LiveKitAPI(
        url=settings.livekit_url,
        api_secret=settings.livekit_api_secret,
        api_key=settings.livekit_api_key,
    ) as lkapi:
        metadata = json.dumps(
            {
                "interview_id": str(interview_id),
                "candidate_name": candidate_name,
                "phone_number": phone_number,
            }
        )

        await lkapi.agent_dispatch.create_dispatch(
            api.CreateAgentDispatchRequest(
                agent_name=settings.agent_name,
                room=room_name,
                metadata=metadata,
            )
        )

        await lkapi.sip.create_sip_participant(
            api.CreateSIPParticipantRequest(
                sip_trunk_id=settings.sip_outbound_trunk_id,
                sip_call_to=phone_number,
                room_name=room_name,
                participant_identity=phone_number,
                participant_name=candidate_name,
                # False = initiate the outbound call and return immediately.
                wait_until_answered=False,
            )
        )
