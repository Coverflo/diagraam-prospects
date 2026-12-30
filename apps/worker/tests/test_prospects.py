import asyncio
from datetime import timedelta

import pytest
import mistralai.workflows as workflows
from pydantic import ValidationError
from worker.activities import prospects as prospect_activities
from worker.models import ProspectBatch, StoreResult
from worker.workflows import prospects as prospect_workflow
from mistralai.workflows.testing import create_test_worker


def test_prospect_batch_rejects_an_invalid_email() -> None:
    with pytest.raises(ValidationError):
        ProspectBatch.model_validate(
            {
                "prospects": [
                    {
                        "name": "Alice Martin",
                        "company": "Festival Test",
                        "email": "not-an-email",
                        "source_url": "https://example.com/contact",
                    }
                ]
            }
        )


async def test_store_prospects_maps_the_write_result(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_add_prospects(candidates: list[object]) -> tuple[list[object], int]:
        assert len(candidates) == 1
        return [object()], 2

    monkeypatch.setattr(prospect_activities, "add_prospects", fake_add_prospects)
    batch = ProspectBatch.model_validate(
        {
            "prospects": [
                {
                    "name": "Alice Martin",
                    "company": "Festival Test",
                    "email": "alice@festival-test.fr",
                    "source_url": "https://example.com/contact",
                }
            ]
        }
    )

    result = await prospect_activities.store_prospects(batch)

    assert result == StoreResult(inserted=1, duplicates=2)


async def test_collect_prospects_workflow(
    temporal_env: object,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    @workflows.activity()
    async def research_prospects(limit: int, run_id: str) -> ProspectBatch:
        assert limit == 1
        assert run_id
        return ProspectBatch.model_validate(
            {
                "prospects": [
                    {
                        "name": "Alice Martin",
                        "company": "Festival Test",
                        "email": "alice@festival-test.fr",
                        "source_url": "https://example.com/contact",
                    }
                ]
            }
        )

    @workflows.activity()
    async def store_prospects(batch: ProspectBatch) -> StoreResult:
        assert len(batch.prospects) == 1
        return StoreResult(inserted=1, duplicates=0)

    monkeypatch.setattr(prospect_workflow, "research_prospects", research_prospects)
    monkeypatch.setattr(prospect_workflow, "store_prospects", store_prospects)

    async with create_test_worker(
        temporal_env,
        workflows=[prospect_workflow.CollectProspects],
        activities=[research_prospects, store_prospects],
    ):
        handle = await temporal_env.client.start_workflow(
            "collect-prospects",
            {"limit": 1},
            id="test-collect-prospects",
            task_queue="test-task-queue",
            execution_timeout=timedelta(seconds=10),
        )
        result = await asyncio.wait_for(handle.result(), timeout=15)

    assert result == {"candidates": 1, "inserted": 1, "duplicates": 0}
