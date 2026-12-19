from fastapi import APIRouter, Depends, HTTPException, Query
from trialscope.api.dependencies import get_clinical_trials_client, get_study_search_service
from trialscope.core.config import get_settings
from trialscope.domain.study import Study, StudySearchResponse
from trialscope.external.clinicaltrials_client import ClinicalTrialsClient
from trialscope.external.errors import UpstreamRateLimitError, UpstreamServiceError
from trialscope.services.search_service import StudySearchService

router = APIRouter()


@router.get("/search", response_model=StudySearchResponse)
async def search_studies(
    q: str = Query(min_length=2, max_length=300),
    location: str | None = Query(default=None, max_length=120),
    status: str | None = Query(default=None, max_length=40),
    page_size: int | None = Query(default=None, ge=1),
    page_token: str | None = Query(default=None, max_length=500),
    service: StudySearchService = Depends(get_study_search_service),
) -> StudySearchResponse:
    settings = get_settings()
    if page_size and page_size > settings.max_search_results:
        raise HTTPException(status_code=422, detail="page_size exceeds the configured result limit")
    try:
        return await service.search(q, location, status, page_size, page_token)
    except UpstreamRateLimitError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except UpstreamServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("/{nct_id}", response_model=Study)
async def get_study(
    nct_id: str,
    client: ClinicalTrialsClient = Depends(get_clinical_trials_client),
) -> Study:
    try:
        study = await client.get_study(nct_id.upper())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except UpstreamRateLimitError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except UpstreamServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    if study is None:
        raise HTTPException(status_code=404, detail="Study record was not found")
    return study
