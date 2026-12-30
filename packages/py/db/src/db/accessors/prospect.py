from datetime import UTC, datetime
from uuid import UUID

from db.engine import get_session_maker
from db.models.prospect import Prospect, ProspectCreate, ProspectStatus
from sqlalchemy import and_, func, or_
from sqlmodel import select


async def list_prospects(status: ProspectStatus | None = None, limit: int = 50) -> list[Prospect]:
    statement = select(Prospect).order_by(Prospect.created_at.desc()).limit(limit)
    if status is not None:
        statement = statement.where(Prospect.status == status)
    async with get_session_maker()() as session:
        result = await session.execute(statement)
        return list(result.scalars().all())


async def add_prospects(candidates: list[ProspectCreate]) -> tuple[list[Prospect], int]:
    inserted: list[Prospect] = []
    duplicates = 0
    seen_emails: set[str] = set()
    seen_people: set[tuple[str, str]] = set()
    async with get_session_maker()() as session:
        for candidate in candidates:
            name = " ".join(candidate.name.split())
            company = " ".join(candidate.company.split())
            email = candidate.email.strip().casefold()
            person = (name.casefold(), company.casefold())
            if email in seen_emails or person in seen_people:
                duplicates += 1
                continue
            existing = await session.execute(
                select(Prospect).where(
                    or_(
                        func.lower(Prospect.email) == email,
                        and_(
                            func.lower(Prospect.name) == person[0],
                            func.lower(Prospect.company) == person[1],
                        ),
                    )
                )
            )
            if existing.scalars().first() is not None:
                duplicates += 1
                continue
            now = datetime.now(UTC)
            prospect = Prospect(
                name=name,
                company=company,
                email=email,
                source_url=candidate.source_url.strip(),
                created_at=now,
                updated_at=now,
            )
            session.add(prospect)
            inserted.append(prospect)
            seen_emails.add(email)
            seen_people.add(person)
        await session.commit()
    return inserted, duplicates


async def set_prospect_status(prospect_id: UUID, status: ProspectStatus) -> Prospect | None:
    async with get_session_maker()() as session:
        prospect = await session.get(Prospect, prospect_id)
        if prospect is None:
            return None
        prospect.status = status
        prospect.updated_at = datetime.now(UTC)
        session.add(prospect)
        await session.commit()
        return prospect
