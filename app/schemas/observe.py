from pydantic import BaseModel, Field


class ReportOp(BaseModel):
    operation_id: str = Field(min_length=8, max_length=64)
    pu_id: str
    category: str = Field(min_length=1, max_length=60)
    description: str = Field(min_length=1, max_length=1000)
    severity_hint: int | None = Field(default=None, ge=0, le=4)
    has_photo_evidence: bool = False
    client_timestamp: str | None = None


class SyncRequest(BaseModel):
    client_id: str = Field(min_length=4, max_length=64)
    operations: list[ReportOp] = Field(max_length=100)


class DeleteRequest(BaseModel):
    receipt: str = Field(min_length=6, max_length=30)
    delete_code: str = Field(min_length=4, max_length=20)
