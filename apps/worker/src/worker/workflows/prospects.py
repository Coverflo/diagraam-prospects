from datetime import timedelta

import mistralai.workflows as workflows

with workflows.workflow.unsafe.imports_passed_through():
    from worker.activities.prospects import research_prospects, store_prospects
    from worker.models import CollectProspectsInput, CollectProspectsOutput


@workflows.workflow.define(name="collect-prospects", execution_timeout=timedelta(minutes=15))
class CollectProspects:
    @workflows.workflow.entrypoint
    async def run(self, input: CollectProspectsInput) -> CollectProspectsOutput:
        run_id = str(workflows.workflow.uuid4())
        batch = await research_prospects(input.limit, run_id)
        stored = await store_prospects(batch)
        return CollectProspectsOutput(
            candidates=len(batch.prospects),
            inserted=stored.inserted,
            duplicates=stored.duplicates,
        )
