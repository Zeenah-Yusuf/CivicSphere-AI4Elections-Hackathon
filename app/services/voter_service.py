import asyncio
import json
from pathlib import Path

import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.dependencies.database import SessionLocal
from app.ml.embeddings import encode, encode_query, get_model
from app.repositories.corpus import CorpusRepository
from app.services import translate_service

_index: dict = {"matrix": None, "candidates": []}
_scope: dict = {"matrix": None}

ABSTAIN_TEXT = {  # non-English versions are drafts pending native review
    "en": "I can't answer that reliably. Please check INEC's official channels.",
    "pcm": "I no fit answer this one well. Abeg check INEC official channels.",
    "ha": "Ba zan iya ba da amsa mai inganci ba. Don Allah duba hanyoyin INEC na hukuma.",
    "yo": "Mi ò lè dáhùn èyí ní ìdánilójú. Jọ̀wọ́ ṣàyẹ̀wò àwọn ọ̀nà ìbánisọ̀rọ̀ àṣẹ INEC.",
    "ig": "Enweghị m ike ịza nke a n'ụzọ a pụrụ ịtụkwasị obi. Biko lelee ụzọ INEC kwadoro.",
}

# Reviewed refusal messages (written by scripts/import_review.py) override the drafts above.
_msgs = Path("data/ui_messages.json")
if _msgs.exists():
    for _m in json.loads(_msgs.read_text(encoding="utf-8")):
        if _m["key"] == "abstain":
            ABSTAIN_TEXT[_m["language"]] = _m["text"]

SCOPE_TOPICS = {
    "voter_registration": "voter registration, checking registration status, transferring registration",
    "polling_unit_lookup": "finding your polling unit, where to vote, polling unit location",
    "voting_procedure": "how to vote, voting steps, ballot paper, voting cubicle, accreditation, indelible ink",
    "bvas": "BVAS, voter accreditation, fingerprint verification, facial recognition, device failure",
    "pvc": "Permanent Voter Card, PVC, collecting, losing or replacing a PVC",
    "election_results": "election results, IReV results viewing portal, how results are announced",
    "accessibility": "voting with a disability, assistance to vote, help for elderly or low-vision voters",
}


def _rank(qs: list[np.ndarray]) -> list[tuple[str, float]]:
    """Best score per answer topic over one or more query vectors (original question, and its English
    translation when translate-first is on), highest first."""
    best: dict[str, float] = {}
    for q in qs:
        sims = _index["matrix"] @ q
        for c, s in zip(_index["candidates"], sims):
            key = c.faq_id.split("#")[0]
            if float(s) > best.get(key, -1.0):
                best[key] = float(s)
    return sorted(best.items(), key=lambda kv: kv[1], reverse=True)


async def _query_vectors(text: str, language: str, translate: bool | None) -> tuple[list[np.ndarray], bool]:
    """The question's vector, plus its English translation's when translate-first applies.
    translate: None follows settings; True forces it on (comparison script); False turns it off."""
    q = await asyncio.to_thread(encode_query, text)
    if translate is False:
        return [q], False
    en = await translate_service.to_english(text, language, force=bool(translate))
    if not en:
        return [q], False
    return [q, await asyncio.to_thread(encode_query, en)], True


async def load_index() -> None:
    await asyncio.to_thread(get_model)
    async with SessionLocal() as s:
        cands = await CorpusRepository(s).candidates()
    if cands:
        _index["matrix"] = np.array([c.embedding for c in cands], dtype=np.float32)
        _index["candidates"] = cands


def abstain(reason: str, language: str, score: float | None = None, margin: float | None = None, **diag) -> dict:
    return {"status": "abstained", "text": ABSTAIN_TEXT.get(language, ABSTAIN_TEXT["en"]), "abstain_reason": reason,
            "source_id": None, "source": None, "source_date": None, "review_status": None,
            "answer_review_status": None, "answer_language": None, "score": score, "margin": margin,
            "scope_score": diag.get("scope_score"), "scope_best_topic": diag.get("scope_best_topic"),
            "guardrail_passed": diag.get("guardrail_passed"), "retrieved_candidates": diag.get("retrieved_candidates", 0)}


def _scope_check(q: np.ndarray) -> tuple[bool, float, str]:
    if _scope["matrix"] is None:
        _scope["matrix"] = encode(list(SCOPE_TOPICS.values()))
    sims = _scope["matrix"] @ q
    i = int(np.argmax(sims))
    return float(sims[i]) >= settings.SCOPE_THRESHOLD, float(sims[i]), list(SCOPE_TOPICS)[i]


async def answer(db: AsyncSession, text: str, language: str, translate: bool | None = None) -> dict:
    """translate: None follows settings; True or False forces translate-first on or off (comparison script)."""
    if _index["matrix"] is None:
        await load_index()
    if _index["matrix"] is None:
        return abstain("index_empty", language)

    qs, _translated = await _query_vectors(text, language, translate)
    q = qs[0]
    diag: dict = {}
    if settings.USE_SCOPE_GUARD:
        ok, sc, topic = _scope_check(q)
        diag = {"scope_score": round(sc, 3), "scope_best_topic": topic, "guardrail_passed": ok}
        if not ok:
            return abstain("off_topic", language, **diag)

    ranked = _rank(qs)
    top_id, top = ranked[0]
    diag["retrieved_candidates"] = len(ranked)

    if top_id.startswith("OOS-"):
        return abstain("out_of_scope", language, round(top, 3), None, **diag)

    real = [kv for kv in ranked if not kv[0].startswith("OOS-")]
    margin = top - (real[1][1] if len(real) > 1 else 0.0)
    if top < settings.SIM_THRESHOLD:
        return abstain("low_similarity", language, round(top, 3), round(margin, 3), **diag)
    if margin < settings.MIN_MARGIN:
        return abstain("ambiguous", language, round(top, 3), round(margin, 3), **diag)

    row, ans_lang = await CorpusRepository(db).fetch_answer(top_id, language)
    if row is None or not row.answer or not row.source:
        return abstain("not_approved", language, round(top, 3), round(margin, 3), **diag)

    return {"status": "answered", "text": row.answer, "source": row.source, "source_date": row.source_date,
            "source_id": top_id, "review_status": row.review_status, "answer_review_status": row.review_status,
            "answer_language": ans_lang, "abstain_reason": None, "score": round(top, 3), "margin": round(margin, 3),
            "scope_score": diag.get("scope_score"), "scope_best_topic": diag.get("scope_best_topic"),
            "guardrail_passed": diag.get("guardrail_passed"), "retrieved_candidates": diag["retrieved_candidates"]}


async def score_query(text: str, language: str = "en", translate: bool | None = None) -> dict:
    """Retrieval scores only, no decision. Used by the threshold sweep."""
    if _index["matrix"] is None:
        await load_index()
    qs, _ = await _query_vectors(text, language, translate)
    ranked = _rank(qs)
    real = [kv for kv in ranked if not kv[0].startswith("OOS-")]
    top_id, top = ranked[0]
    return {"top_id": top_id, "top": top, "margin": top - (real[1][1] if len(real) > 1 else 0.0)}
