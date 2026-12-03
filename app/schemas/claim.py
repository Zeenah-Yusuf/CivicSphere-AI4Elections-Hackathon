from pydantic import BaseModel, Field

from app.schemas.voter import Lang


class ClaimRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)
    language: Lang = "en"
    pu_id: str | None = None
    channel: str = Field(default="unknown", max_length=30)
    media_attached: bool = False
    spread_estimate: int = Field(default=0, ge=0, le=100)
