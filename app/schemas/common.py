from typing import Literal

from pydantic import BaseModel, Field


class ResolveRequest(BaseModel):
    decision: Literal["confirmed", "dismissed", "needs_followup"]
    note: str = Field(default="", max_length=500)
