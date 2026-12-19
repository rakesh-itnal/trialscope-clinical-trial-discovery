from dataclasses import dataclass, field
import hashlib
import json
from trialscope.core.cache import TTLCache
from trialscope.domain.study import Study, StudySearchResponse
from trialscope.external.clinicaltrials_client import ClinicalTrialsClient
from trialscope.ranking.hybrid import HybridRanker


@dataclass
class StudySearchService:
    client: ClinicalTrialsClient
    ranker: HybridRanker
    cache: TTLCache[StudySearchResponse] = field(default_factory=TTLCache)

    async def search(
        self,
        query: str,
        location: str | None = None,
        recruitment_status: str | None = None,
        page_size: int | None = None,
        page_token: str | None = None,
    ) -> StudySearchResponse:
        normalized_query = query.strip()
        cache_material = json.dumps(
            {
                "query": normalized_query.casefold(),
                "location": (location or "").casefold(),
                "status": recruitment_status or "",
                "page_size": page_size,
                "page_token": page_token,
            },
            sort_keys=True,
        )
        cache_key = hashlib.sha256(cache_material.encode("utf-8")).hexdigest()
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached.model_copy(deep=True)

        studies, total_count, next_page_token = await self.client.search_studies(
            query=normalized_query,
            location=location,
            recruitment_status=recruitment_status,
            page_size=page_size,
            page_token=page_token,
        )
        ranked: list[Study] = self.ranker.rank(normalized_query, studies)
        source_timestamp = await self.client.get_data_version()
        result = StudySearchResponse(
            query=normalized_query,
            total_count=total_count,
            returned_count=len(ranked),
            next_page_token=next_page_token,
            source_data_timestamp=source_timestamp,
            studies=ranked,
        )
        self.cache.set(cache_key, result.model_copy(deep=True))
        return result
