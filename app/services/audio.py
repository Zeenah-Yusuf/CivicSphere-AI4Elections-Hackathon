from pathlib import Path

from app.core.config import settings


def audio_url(res: dict) -> str | None:
    if res["status"] == "answered":
        name = f"{res['source_id']}_{res['answer_language']}.wav"
    elif res["status"] == "abstained":
        name = f"abstain_{res['language']}.wav"
    else:
        return None
    return f"/audio/{name}" if (Path(settings.AUDIO_DIR) / name).exists() else None
