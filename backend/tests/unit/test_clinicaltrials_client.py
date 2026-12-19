import json
from pathlib import Path
import httpx
import pytest
from trialscope.external.clinicaltrials_client import ClinicalTrialsClient


@pytest.mark.asyncio
async def test_search_uses_supported_v2_parameters_and_normalizes(settings):
    fixture = Path(__file__).parents[1] / "fixtures" / "clinicaltrials_search.json"
    payload = json.loads(fixture.read_text(encoding="utf-8"))
    captured = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        captured["path"] = request.url.path
        captured.update(dict(request.url.params))
        return httpx.Response(200, json=payload)

    client = httpx.AsyncClient(base_url="https://clinicaltrials.gov/api/v2", transport=httpx.MockTransport(handler))
    service = ClinicalTrialsClient(settings, client=client)
    studies, total, next_token = await service.search_studies(
        "example condition", location="Boston", recruitment_status="RECRUITING", page_size=5
    )
    await client.aclose()

    assert captured["path"] == "/api/v2/studies"
    assert captured["query.term"] == "example condition"
    assert captured["query.locn"] == "Boston"
    assert captured["filter.overallStatus"] == "RECRUITING"
    assert captured["pageSize"] == "5"
    assert len(studies) == 1
    assert studies[0].nct_id == "NCT01234567"
    assert total == 1
    assert next_token is None


@pytest.mark.asyncio
async def test_invalid_study_identifier_is_rejected(settings):
    client = ClinicalTrialsClient(settings, client=httpx.AsyncClient(transport=httpx.MockTransport(lambda _: httpx.Response(200))))
    with pytest.raises(ValueError):
        await client.get_study("NOT-AN-ID")
    with pytest.raises(ValueError):
        await client.get_study("NCTABCDEFGH")
