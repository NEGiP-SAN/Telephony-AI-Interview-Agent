from typing import Annotated

from livekit import api
from livekit.agents import Agent, llm
from livekit.plugins import groq

from src.prompts.instructions import get_interview_prompt


class Assistant(Agent):
    def __init__(self, ctx, candidate_name) -> None:
        self.ctx = ctx
        self.candidate_name = candidate_name

        super().__init__(
            llm=groq.LLM(model="llama-3.3-70b-versatile"),
            instructions=get_interview_prompt(self.candidate_name),
        )

    @llm.function_tool
    async def cut_the_call(self, message: Annotated[str, "Reason to End the Call"]):
        """Ends the call Politely with a closing message."""
        await self.session.say(
            "Thank you for your time. Now I'm going to end the call. Have a great day. Goodbye!",
            allow_interruptions=True,
        )

        async with api.LiveKitAPI() as lkapi:
            await lkapi.room.delete_room(api.DeleteRoomRequest(room=self.ctx.room.name))

        return f"Okay. Ending the call. {message}"
