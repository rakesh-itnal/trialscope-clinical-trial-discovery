from fastapi import APIRouter, Depends, HTTPException, Query
from trialscope.api.dependencies import get_literature_search_service
from trialscope.domain.study import PubMedArticle
from trialscope.external.errors import UpstreamRateLimitError, UpstreamServiceError
from trialscope.services.literature_service import LiteratureSearchService

router = APIRouter()


@router.get("/search", response_model=list[PubMedArticle])
async def search_literature(
    q: str = Query(min_length=2, max_length=300),
    limit: int = Query(default=10, ge=1, le=50),
    service: LiteratureSearchService = Depends(get_literature_search_service),
) -> list[PubMedArticle]:
    try:
        return await service.search(q, limit)
    except UpstreamRateLimitError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except UpstreamServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
