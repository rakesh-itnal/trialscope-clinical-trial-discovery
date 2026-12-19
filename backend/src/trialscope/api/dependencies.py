from functools import lru_cache
from trialscope.core.config import get_settings
from trialscope.core.cache import TTLCache
from trialscope.external.clinicaltrials_client import ClinicalTrialsClient
from trialscope.external.pubmed_client import PubMedClient
from trialscope.ranking.hybrid import HybridRanker
from trialscope.services.literature_service import LiteratureSearchService
from trialscope.services.search_service import StudySearchService


@lru_cache(maxsize=1)
def get_clinical_trials_client() -> ClinicalTrialsClient:
    return ClinicalTrialsClient(get_settings())


@lru_cache(maxsize=1)
def get_pubmed_client() -> PubMedClient:
    return PubMedClient(get_settings())


@lru_cache(maxsize=1)
def get_study_search_service() -> StudySearchService:
    settings = get_settings()
    return StudySearchService(
        client=get_clinical_trials_client(),
        ranker=HybridRanker(settings),
        cache=TTLCache(settings.cache_ttl_seconds, settings.cache_max_entries),
    )


@lru_cache(maxsize=1)
def get_literature_search_service() -> LiteratureSearchService:
    return LiteratureSearchService(get_pubmed_client())
