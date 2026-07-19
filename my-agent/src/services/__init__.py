import json
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
TRANSCRIPT_DIR = BASE_DIR / "Transcripts"
TRANSCRIPT_DIR.mkdir(exist_ok=True)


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


def save_transcript(room_name: str, speaker: str, text: str) -> None:
    # Appends a single transcript entry to a JSONL file.
    transcript_file = TRANSCRIPT_DIR / f"{room_name}.jsonl"

    entry = {
        "speaker": speaker,
        "message": text,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    with transcript_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False))
        f.write("\n")


def load_transcript(room_name: str) -> list[dict]:
    transcript_file = TRANSCRIPT_DIR / f"{room_name}.jsonl"

    if not transcript_file.exists():
        return []

    transcript = []

    with transcript_file.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            transcript.append(json.loads(line))

    return transcript
