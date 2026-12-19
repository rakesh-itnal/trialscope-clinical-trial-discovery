from fastapi import APIRouter, Depends
from trialscope.api.dependencies import get_clinical_trials_client
from trialscope.external.clinicaltrials_client import ClinicalTrialsClient

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "trialscope-api"}


@router.get("/ready")
async def ready(client: ClinicalTrialsClient = Depends(get_clinical_trials_client)) -> dict[str, str]:
    timestamp = await client.get_data_version()
    return {"status": "ready" if timestamp else "degraded", "source_data_timestamp": timestamp or "unknown"}
