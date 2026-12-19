import json
from pathlib import Path
import httpx
from fastapi.testclient import TestClient
from trialscope.api.dependencies import get_study_search_service
from trialscope.external.clinicaltrials_client import ClinicalTrialsClient
from trialscope.main import app
from trialscope.ranking.hybrid import HybridRanker
from trialscope.services.search_service import StudySearchService


def test_search_route_returns_studies(settings):
    fixture = Path(__file__).parents[1] / "fixtures" / "clinicaltrials_search.json"
    payload = json.loads(fixture.read_text(encoding="utf-8"))
    async def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/version"):
            return httpx.Response(200, json={"dataTimestamp": "2026-12-18T10:00:05"})
        return httpx.Response(200, json=payload)
    http_client = httpx.AsyncClient(base_url="https://clinicaltrials.gov/api/v2", transport=httpx.MockTransport(handler))
    provider = ClinicalTrialsClient(settings, client=http_client)
    service = StudySearchService(provider, HybridRanker(settings))
    app.dependency_overrides[get_study_search_service] = lambda: service
    try:
        with TestClient(app) as client:
            response = client.get("/api/v1/studies/search", params={"q": "example condition"})
        assert response.status_code == 200
        body = response.json()
        assert body["returned_count"] == 1
        assert body["studies"][0]["nct_id"] == "NCT01234567"
    finally:
        app.dependency_overrides.clear()
        import asyncio
        asyncio.run(http_client.aclose())


def test_search_route_rejects_short_queries():
    with TestClient(app) as client:
        response = client.get("/api/v1/studies/search", params={"q": "x"})
    assert response.status_code == 422


def test_health_endpoint_is_available():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
