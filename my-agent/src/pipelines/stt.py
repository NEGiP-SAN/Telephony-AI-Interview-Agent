from livekit.agents.stt import MultiSpeakerAdapter
from livekit.plugins import deepgram


def create_stt():
    # Create the base Speech-to-Text (STT) engine using Deepgram
    # "enable_diarization=True" detects and separates different speakers in the conversation
    base_stt = deepgram.STT(
        model="nova-2-phonecall",
        language="en-IN",
        enable_diarization=True,
        smart_format=True,
    )

    # Wrap the STT engine with MultiSpeakerAdapter to help manage and organize transcripts from multiple speakers
    # "suppress_background_speaker=True" Ignores/minimizes background or unclear voices
    # so only the main active speaker is processed
    return MultiSpeakerAdapter(stt=base_stt, suppress_background_speaker=True)
