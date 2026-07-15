from typing import Annotated

from livekit import api
from livekit.agents import Agent, llm
from livekit.plugins import groq

from src.prompts.instructions import INTERVIEW_PROMPT


class Assistant(Agent):
    def __init__(self, ctx) -> None:
        self.ctx = ctx

        super().__init__(
            llm=groq.LLM(model="meta-llama/llama-4-scout-17b-16e-instruct"),
            instructions=INTERVIEW_PROMPT,
        )

    @llm.function_tool
    async def cut_the_call(self, message: Annotated[str, "Reason to End the Call"]):
        """Ends the call Politely with a closing message without repeating that I'm going to end the call."""
        await self.session.say(
            "Thank you for your time. Now I'm going to end the call. Have a great day. Goodbye!",
            allow_interruptions=True,
        )

        async with api.LiveKitAPI() as lkapi:
            await lkapi.room.delete_room(api.DeleteRoomRequest(room=self.ctx.room.name))

        return f"Okay. Ending the call. {message}"
