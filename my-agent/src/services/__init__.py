import json
from datetime import datetime, timezone
from pathlib import Path


def extract_text(content) -> str:
    """
    message.content from 'conversation_item_added' is sometimes a plain string
    and sometimes a list of content parts (e.g. [{"type": "text", "text": "..."}]).
    This normalizes both to a plain string instead of letting an
    AttributeError take down the handler mid-call.
    """
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and "text" in item:
                parts.append(item.get("text"))
            elif hasattr(item, "text"):
                parts.append(item.text)
        return " ".join(p for p in parts if p)
    return str(content)


TRANSCRIPT_FILE = Path("transcript.json")


def save_transcript(speaker: str, text: str):
    entry = {
        "speaker": speaker,
        "message": text,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    # Load existing transcript if it exists
    if TRANSCRIPT_FILE.exists():
        with open(TRANSCRIPT_FILE, encoding="utf-8") as f:
            transcript = json.load(f)
    else:
        transcript = []

    # Add the new message
    transcript.append(entry)

    # Save it back
    with open(TRANSCRIPT_FILE, "w", encoding="utf-8") as f:
        json.dump(transcript, f, ensure_ascii=False)


def load_transcript():
    with open(TRANSCRIPT_FILE, encoding="utf-8") as f:
        transcript = json.load(f)

    with open(TRANSCRIPT_FILE, "w", encoding="utf-8") as f:
        json.dump([], f, indent=4)

    return transcript
