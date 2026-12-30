from datetime import UTC, datetime
from enum import Enum
from uuid import UUID, uuid4

from sqlalchemy import Column, DateTime
from sqlmodel import Field, SQLModel


def _utc_now() -> datetime:
    return datetime.now(UTC)


class ProspectStatus(str, Enum):
    PENDING = "pending"
    VALID = "valid"
    REVIEW = "review"


class ProspectCreate(SQLModel):
    name: str
    company: str
    email: str
    source_url: str


class Prospect(ProspectCreate, table=True):
    __tablename__ = "prospects"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(max_length=200)
    company: str = Field(max_length=200)
    email: str = Field(max_length=320, unique=True, index=True)
    source_url: str = Field(max_length=2000)
    status: ProspectStatus = Field(default=ProspectStatus.PENDING, index=True)
    created_at: datetime = Field(default_factory=_utc_now, sa_column=Column(DateTime(timezone=True), nullable=False))
    updated_at: datetime = Field(default_factory=_utc_now, sa_column=Column(DateTime(timezone=True), nullable=False))
