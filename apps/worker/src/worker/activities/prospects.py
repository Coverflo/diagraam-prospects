from datetime import timedelta

import mistralai.workflows as workflows
from db.accessors.prospect import add_prospects
from db.models.prospect import ProspectCreate
from env.agents import env as agent_env
from mistralai.agents import agents
from utils.mistral import mistral_app_token
from worker.models import ProspectBatch, StoreResult


def _agents_client() -> agents.Client:
    return agents.Client(api_key=mistral_app_token())


@workflows.activity(start_to_close_timeout=timedelta(minutes=12), retry_policy_max_attempts=2)
async def research_prospects(limit: int, run_id: str) -> ProspectBatch:
    prompt = (
        f"Find up to {limit} new prospects for Diagraam in France. "
        "Use public web sources only and return the structured prospect batch."
    )
    async with _agents_client() as client:
        loaded = agents.Agent.load_from(agent_name=agent_env.agent_name, client=client)
        session = await loaded.start_session(idempotency_key=f"prospects-{run_id}")
        try:
            match await session.run(
                prompt,
                output_type=ProspectBatch,
                idempotency_key=f"prospects-turn-{run_id}",
                timeout=600,
            ):
                case agents.Completed(output=ProspectBatch() as batch):
                    return batch.model_copy(update={"prospects": batch.prospects[:limit]})
                case agents.Completed():
                    raise RuntimeError("Agent returned no structured prospects")
                case agents.Running():
                    raise RuntimeError("Agent turn is still running")
                case state:
                    raise RuntimeError(f"Agent turn did not complete: {type(state).__name__}")
        finally:
            await session.cancel()


@workflows.activity(retry_policy_max_attempts=1)
async def store_prospects(batch: ProspectBatch) -> StoreResult:
    candidates = [ProspectCreate.model_validate(item.model_dump()) for item in batch.prospects]
    inserted, duplicates = await add_prospects(candidates)
    return StoreResult(inserted=len(inserted), duplicates=duplicates)
