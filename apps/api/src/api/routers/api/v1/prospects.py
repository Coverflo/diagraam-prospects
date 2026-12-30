from datetime import datetime
from typing import Annotated
from uuid import UUID

from db.accessors.prospect import list_prospects, set_prospect_status
from db.models.prospect import ProspectStatus
from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, ConfigDict

router = APIRouter(tags=["prospects"])


class ProspectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    company: str
    email: str
    source_url: str
    status: ProspectStatus
    created_at: datetime


class ProspectStatusUpdate(BaseModel):
    status: ProspectStatus


@router.get("", operation_id="list_prospects")
async def read_prospects(
    status: Annotated[ProspectStatus | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[ProspectRead]:
    prospects = await list_prospects(status=status, limit=limit)
    return [ProspectRead.model_validate(prospect) for prospect in prospects]


@router.patch("/{prospect_id}", operation_id="update_prospect_status")
async def update_prospect_status(
    prospect_id: Annotated[UUID, Path()],
    update: ProspectStatusUpdate,
) -> ProspectRead:
    prospect = await set_prospect_status(prospect_id, update.status)
    if prospect is None:
        raise HTTPException(status_code=404, detail="Prospect not found")
    return ProspectRead.model_validate(prospect)
