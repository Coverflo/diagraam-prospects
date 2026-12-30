from datetime import timedelta

import mistralai.workflows as workflows
from db.accessors.prospect import add_prospects
from db.models.prospect import ProspectCreate
from mistralai.agents import agents
from worker.models import ProspectBatch, StoreResult


@workflows.activity(start_to_close_timeout=timedelta(minutes=12), retry_policy_max_attempts=2)
async def research_prospects(limit: int, run_id: str) -> ProspectBatch:
    from agent.main import agent as prospect_agent

    prompt = (
        f"Find up to {limit} new prospects for Diagraam in France. "
        "Use public web sources only and return the structured prospect batch."
    )
    match await prospect_agent.run(
        prompt,
        output_type=ProspectBatch,
        idempotency_key=f"prospects-{run_id}",
        timeout=600,
    ):
        case agents.Completed(output=ProspectBatch() as batch):
            return batch.model_copy(update={"prospects": batch.prospects[:limit]})
        case agents.Completed():
            raise RuntimeError("Agent returned no structured prospects")
        case agents.Failed(error=error):
            raise RuntimeError(f"Agent failed: {error.message}")
        case agents.Busy():
            raise RuntimeError("Agent is busy")
        case state:
            raise RuntimeError(f"Agent turn did not complete: {type(state).__name__}")


@workflows.activity(retry_policy_max_attempts=1)
async def store_prospects(batch: ProspectBatch) -> StoreResult:
    candidates = [ProspectCreate.model_validate(item.model_dump()) for item in batch.prospects]
    inserted, duplicates = await add_prospects(candidates)
    return StoreResult(inserted=len(inserted), duplicates=duplicates)
