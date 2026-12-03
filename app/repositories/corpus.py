from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models import CorpusDoc


@dataclass
class Candidate:
    faq_id: str
    language: str
    question: str
    is_answerable: bool
    embedding: list[float]


class CorpusRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def candidates(self) -> list[Candidate]:
        """Every embedded row: real entries, paraphrase variants and decoys all take part in retrieval."""
        rows = (await self.db.execute(select(CorpusDoc))).scalars().all()
        return [Candidate(r.faq_id, r.language, r.question, bool(r.answer), r.embedding)
                for r in rows if isinstance(r.embedding, list)]

    async def fetch_answer(self, faq_id: str, language: str):
        allowed = {"approved"} | ({"draft_needs_review"} if settings.ALLOW_DRAFT_TRANSLATIONS else set())
        if language != "en":
            r = (await self.db.execute(select(CorpusDoc).where(
                CorpusDoc.faq_id == faq_id, CorpusDoc.language == language))).scalar_one_or_none()
            if r and r.answer and r.source and r.review_status in allowed:
                return r, language
        r = (await self.db.execute(select(CorpusDoc).where(
            CorpusDoc.faq_id == faq_id, CorpusDoc.language == "en"))).scalar_one_or_none()
        if r is None or r.review_status not in allowed:
            return None, "en"
        return r, "en"
