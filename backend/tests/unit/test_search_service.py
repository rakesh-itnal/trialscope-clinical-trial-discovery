import json
from pathlib import Path
import httpx
import pytest
from trialscope.external.clinicaltrials_client import ClinicalTrialsClient
from trialscope.ranking.hybrid import HybridRanker
from trialscope.services.search_service import StudySearchService


@pytest.mark.asyncio
async def test_search_service_returns_ranked_study(settings):
    fixture = Path(__file__).parents[1] / "fixtures" / "clinicaltrials_search.json"
    payload = json.loads(fixture.read_text(encoding="utf-8"))
    async def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/version"):
            return httpx.Response(200, json={"dataTimestamp": "2026-12-18T10:00:05"})
        return httpx.Response(200, json=payload)
    http_client = httpx.AsyncClient(base_url="https://clinicaltrials.gov/api/v2", transport=httpx.MockTransport(handler))
    provider = ClinicalTrialsClient(settings, client=http_client)
    service = StudySearchService(provider, HybridRanker(settings))
    result = await service.search("example condition")
    await http_client.aclose()
    assert result.returned_count == 1
    assert result.studies[0].nct_id == "NCT01234567"
    assert result.studies[0].relevance_score >= 0
    assert result.source_data_timestamp == "2026-12-18T10:00:05"
