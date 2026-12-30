from pydantic import BaseModel, Field


class ProspectCandidate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    email: str = Field(min_length=3, max_length=320, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    source_url: str = Field(min_length=1, max_length=2000, pattern=r"^https?://")


class ProspectBatch(BaseModel):
    prospects: list[ProspectCandidate] = Field(max_length=10)


class CollectProspectsInput(BaseModel):
    limit: int = Field(default=10, ge=1, le=10)


class StoreResult(BaseModel):
    inserted: int
    duplicates: int


class CollectProspectsOutput(BaseModel):
    candidates: int
    inserted: int
    duplicates: int
