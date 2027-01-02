"""Look up the law: finds the sections of the Electoral Act 2026 that best match a question and returns them
word for word. Nothing is written or summarised by AI; below LAW_MIN_SCORE nothing is shown.
Each section is split into chunks of a few subsections for matching; a result is the whole section, plus the
chunk that matched best so the page can point to it."""
import asyncio
import logging
import re

import numpy as np
from sqlalchemy import select

from app.core.config import settings
from app.dependencies.database import SessionLocal
from app.models import LawChunk, LawSection
from app.services import translate_service

log = logging.getLogger(__name__)
_index: dict = {"matrix": None, "chunks": [], "sections": {}}
CHUNK_WORDS = 120
SUB = re.compile(r"^\((\d+|[a-z]{1,4})\)")


def chunk_section(section: int, title: str, text: str, max_words: int = CHUNK_WORDS) -> list[str]:
    """Groups a section's paragraphs into chunks of about max_words. Each chunk starts with the section
    number and title, so a chunk about '(3) ... offence' still knows it is about 'Offences on election day'."""
    head = f"Section {section}: {title}."
    paras = [p for p in text.split("\n") if p.strip()]
    chunks, cur, n = [], [], 0
    for p in paras:
        w = len(p.split())
        if cur and n + w > max_words:
            chunks.append(" ".join(cur)); cur, n = [], 0
        cur.append(p); n += w
    if cur:
        chunks.append(" ".join(cur))
    return [f"{head} {c}" for c in chunks] or [head]


async def load_index() -> None:
    try:
        async with SessionLocal() as s:
            secs = {r.id: r for r in (await s.execute(select(LawSection))).scalars().all()}
            chunks = [c for c in (await s.execute(select(LawChunk))).scalars().all() if isinstance(c.embedding, list)]
    except Exception:  # tables not created yet: python -m scripts.load_law
        log.warning("law index not loaded (run python -m scripts.load_law)")
        return
    if chunks:
        _index["matrix"] = np.array([c.embedding for c in chunks], dtype=np.float32)
        _index["chunks"] = [(c.section_id, c.text) for c in chunks]
        _index["sections"] = {k: dict(doc=v.doc, section=v.section, title=v.title, part=v.part, page=v.page,
                                      text=v.text) for k, v in secs.items()}


def rank(qs: list[np.ndarray], matrix: np.ndarray, chunks: list[tuple[int, str]]) -> list[tuple[int, float, str]]:
    """Best score per section over the query vectors, with the chunk that scored it; highest first."""
    best: dict[int, tuple[float, str]] = {}
    for q in qs:
        for (sid, text), s in zip(chunks, matrix @ q):
            if float(s) > best.get(sid, (-1.0, ""))[0]:
                best[sid] = (float(s), text)
    return sorted(((sid, sc, t) for sid, (sc, t) in best.items()), key=lambda x: x[1], reverse=True)


async def search(text: str, language: str = "en") -> dict:
    if _index["matrix"] is None:
        await load_index()
    if _index["matrix"] is None:
        return {"status": "unavailable", "results": [], "pdf_url": settings.LAW_PDF_URL, "top_score": None}
    from app.ml.embeddings import encode_query  # imported here so unit tests need no model
    qs = [await asyncio.to_thread(encode_query, text)]
    en = await translate_service.to_english(text, language)
    if en:
        qs.append(await asyncio.to_thread(encode_query, en))
    ranked = rank(qs, _index["matrix"], _index["chunks"])
    results = []
    for sid, score, chunk in ranked[: settings.LAW_MAX_RESULTS]:
        if score < settings.LAW_MIN_SCORE:
            break
        sec = _index["sections"][sid]
        excerpt = chunk.split(". ", 1)[1] if chunk.startswith("Section ") and ". " in chunk else chunk
        results.append({**sec, "score": round(score, 3), "matched": excerpt})
    return {"status": "found" if results else "none", "results": results, "pdf_url": settings.LAW_PDF_URL,
            "top_score": round(ranked[0][1], 3) if ranked else None}
