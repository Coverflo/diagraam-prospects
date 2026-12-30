from pydantic import BaseModel, EmailStr, Field


class ProspectCandidate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    email: EmailStr
    source_url: str = Field(min_length=1, max_length=2000, pattern=r"^https?://")


class ProspectBatch(BaseModel):
    prospects: list[ProspectCandidate] = Field(max_length=10)
