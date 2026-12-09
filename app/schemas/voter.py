from typing import Literal

from pydantic import BaseModel, Field

Lang = Literal["en", "pcm", "ha", "yo", "ig"]


class AskRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)
    language: Lang = "en"
    pu_id: str | None = None


class AskResponse(BaseModel):
    status: Literal["answered", "abstained", "handoff"]
    text: str
    citation: str | None = None
    source_id: str | None = None
    source_date: str | None = None
    language: Lang
    answer_language: str | None = None
    answer_review_status: str | None = None
    abstain_reason: str | None = None
    module: str | None = None
    score: float | None = None
    margin: float | None = None
    rerank_score: float | None = None
    scope_score: float | None = None
    scope_best_topic: str | None = None
    guardrail_passed: bool | None = None
    retrieved_candidates: int | None = None
    advisories: list[dict] = Field(default_factory=list)
    audio_url: str | None = None
    next_page: dict | None = None
