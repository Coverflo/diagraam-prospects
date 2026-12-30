import os
from collections.abc import AsyncIterator

import pytest
from db import engine
from db.accessors.prospect import add_prospects, list_prospects, set_prospect_status
from db.models.prospect import Prospect, ProspectCreate, ProspectStatus
from env.db import Env

pytestmark = pytest.mark.skipif(not os.getenv("RUN_PG_CONTRACT"), reason="RUN_PG_CONTRACT is not set")


@pytest.fixture
async def prospects_table(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[None]:
    monkeypatch.setattr(engine, "env", Env(database_url=os.environ["DATABASE_URL"], _env_file=None))
    monkeypatch.setattr(engine, "_engine", None)
    monkeypatch.setattr(engine, "_session_maker", None)
    async with engine.get_engine().begin() as connection:
        await connection.run_sync(Prospect.__table__.create, checkfirst=True)
    yield
    async with engine.get_engine().begin() as connection:
        await connection.run_sync(Prospect.__table__.drop, checkfirst=True)
    await engine.dispose_engine()


async def test_prospect_deduplication_and_status(prospects_table: None) -> None:
    candidate = ProspectCreate(
        name="Alice Martin",
        company="Festival Test",
        email="Alice@Festival-Test.fr",
        source_url="https://example.com/contact",
    )
    same_person = candidate.model_copy(update={"email": "other@festival-test.fr"})

    inserted, duplicates = await add_prospects([candidate, same_person])

    assert len(inserted) == 1
    assert duplicates == 1
    assert inserted[0].email == "alice@festival-test.fr"

    inserted_again, duplicates_again = await add_prospects([candidate])

    assert inserted_again == []
    assert duplicates_again == 1

    prospects = await list_prospects()
    assert len(prospects) == 1

    updated = await set_prospect_status(prospects[0].id, ProspectStatus.VALID)
    assert updated is not None
    assert updated.status == ProspectStatus.VALID
