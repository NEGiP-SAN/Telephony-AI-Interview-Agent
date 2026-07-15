from livekit.plugins import sarvam


def create_tts():
    return sarvam.TTS(
        target_language_code="en-IN",
        speaker="priya",
        pace=1.03,
    )
