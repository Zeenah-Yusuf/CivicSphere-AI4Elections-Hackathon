from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.voter import Lang


class LawSearchRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)
    language: Lang = "en"


class LawSection(BaseModel):
    doc: str
    section: int
    title: str
    part: str | None = None
    page: int | None = None
    text: str
    matched: str
    score: float


class LawSearchResponse(BaseModel):
    status: Literal["found", "none", "refused", "unavailable"]
    results: list[LawSection] = Field(default_factory=list)
    pdf_url: str
    reason: str | None = None
    top_score: float | None = None
