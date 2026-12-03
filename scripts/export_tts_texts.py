"""Writes static/tts_manifest.json: every approved answer and refusal message that should be pre-rendered to audio."""
import asyncio
import json
from pathlib import Path

from sqlalchemy import select

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc
from app.services.voter_service import ABSTAIN_TEXT


async def main():
    async with SessionLocal() as s:
        rows = (await s.execute(select(CorpusDoc).where(CorpusDoc.answer.is_not(None)))).scalars().all()
    items = [{"file": f"{r.faq_id}_{r.language}.wav", "language": r.language, "text": r.answer} for r in rows]
    items += [{"file": f"abstain_{lang}.wav", "language": lang, "text": t} for lang, t in ABSTAIN_TEXT.items()]
    Path("static/audio").mkdir(parents=True, exist_ok=True)
    Path("static/tts_manifest.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Wrote {len(items)} items to static/tts_manifest.json")
    await engine.dispose()


asyncio.run(main())
