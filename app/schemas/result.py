from pydantic import BaseModel, Field


class RecordCheck(BaseModel):
    registered_voters: int = Field(ge=0)
    accredited_voters: int = Field(ge=0)
    votes_a: int = Field(ge=0)
    votes_b: int = Field(ge=0)
    votes_c: int = Field(ge=0)
    votes_d: int = Field(ge=0)
    votes_e: int = Field(ge=0)
    rejected_votes: int = Field(ge=0)
