from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.core.guardrails import check_input, check_output
from app.core.privacy import keyed_hash
from app.core.config import settings
from app.pipeline.langdetect import pick_language
from app.pipeline.router import looks_like_question, route, suggest_page
from app.services import voter_service
from app.services.climate_service import advisories_for

HANDOFF_TEXT = {
    "claim": "That looks like a rumour check. The Claim Desk will handle it; no answer is given here.",
    "observe": "That looks like an incident report. Please use the reporting form so it reaches a reviewer.",
}


def _diag(src: dict | None = None) -> dict:
    src = src or {}
    return {
        "score": src.get("score"),
        "margin": src.get("margin"),
        "rerank_score": src.get("rerank_score"),
        "scope_score": src.get("scope_score"),
        "scope_best_topic": src.get("scope_best_topic"),
        "guardrail_passed": src.get("guardrail_passed"),
        "retrieved_candidates": src.get("retrieved_candidates", 0),
    }


async def _rule_answer(db: AsyncSession, text: str, language: str) -> dict | None:
    """A question about a rule (e.g. 'Is vote buying legal?', 'What if I am still in the queue at closing time?')
    uses report words but asks for an answer. Show the approved answer only when the message reads like a
    question and matches strongly; anything that reads like a report goes to the Report screen."""
    topics = {t.strip() for t in settings.REPORT_OVERRIDE_TOPICS.split(",") if t.strip()}
    if not topics or not looks_like_question(text):
        return None
    res = await voter_service.answer(db, text, language)
    if (res["status"] == "answered" and res.get("source_id") in topics
            and (res.get("score") or 0) >= settings.REPORT_OVERRIDE_SCORE and check_output(res)):
        return res
    return None


async def handle(db: AsyncSession, text: str, language: str, mode: str = "voter", pu_id: str | None = None) -> dict:
    chk = check_input(text, language)
    qhash = keyed_hash(chk.text)
    requested = language
    if chk.ok and settings.AUTO_LANGUAGE:
        language = pick_language(chk.text, language)

    if not chk.ok:
        result = voter_service.abstain(chk.reason or "invalid_input", language)
    else:
        module = route(chk.text, mode)
        override = None
        if module == "observe" and mode == "voter":
            override = await _rule_answer(db, chk.text, language)
        if override is not None:
            result = override
        elif module != "voter":
            result = {"status": "handoff", "text": HANDOFF_TEXT[module], "module": module, "abstain_reason": None,
                      "source_id": None, "source": None, "source_date": None, "answer_language": None,
                      "answer_review_status": None, **_diag()}
        else:
            result = await voter_service.answer(db, chk.text, language)
            if result["status"] == "answered" and not check_output(result):
                result = voter_service.abstain("output_guardrail", language)

    advisories = await advisories_for(db, pu_id) if pu_id else []
    await audit.append(db, "voter_pipeline", result["status"], {
        "query_hash": qhash, "language": language,
        "reason": result.get("abstain_reason") or "", "source_id": result.get("source_id") or "",
        "score_milli": int((result.get("score") or 0) * 1000)})
    await db.commit()

    return {"status": result["status"], "text": result["text"], "citation": result.get("source"),
            "source_id": result.get("source_id"), "source_date": result.get("source_date"), "language": language, "requested_language": requested,
            "answer_language": result.get("answer_language"),
            "answer_review_status": result.get("answer_review_status"),
            "abstain_reason": result.get("abstain_reason"), "module": result.get("module"),
            "advisories": advisories,
            "next_page": suggest_page(chk.text or text, result["status"],
                                      "observe" if override is not None else result.get("module"), result.get("source_id")),
            **_diag(result)}
