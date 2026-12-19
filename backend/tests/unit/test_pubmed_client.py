import httpx
import pytest

from trialscope.external.errors import UpstreamRateLimitError
from trialscope.external.pubmed_client import PubMedClient


@pytest.mark.asyncio
async def test_pubmed_search_returns_linked_article_metadata(settings):
    settings.ncbi_requests_per_second = 10
    captured: list[tuple[str, dict[str, str]]] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        captured.append((request.url.path, dict(request.url.params)))
        if request.url.path.endswith("esearch.fcgi"):
            return httpx.Response(200, json={"esearchresult": {"idlist": ["12345", "67890"]}})
        return httpx.Response(
            200,
            json={
                "result": {
                    "uids": ["12345", "67890"],
                    "12345": {
                        "title": "A study of evidence retrieval.",
                        "fulljournalname": "Journal of Research",
                        "pubdate": "2026 Jan",
                    },
                    "67890": {"title": "A second article", "source": "Research Letters"},
                }
            },
        )

    transport = httpx.MockTransport(handler)
    client = httpx.AsyncClient(
        base_url=settings.ncbi_eutils_base_url.rstrip("/"),
        transport=transport,
    )
    pubmed = PubMedClient(settings, client=client)
    try:
        articles = await pubmed.search("clinical evidence retrieval", limit=20)
    finally:
        await client.aclose()

    assert [article.pmid for article in articles] == ["12345", "67890"]
    assert articles[0].title == "A study of evidence retrieval"
    assert articles[0].journal == "Journal of Research"
    assert articles[0].publication_date == "2026 Jan"
    assert str(articles[0].source_url) == "https://pubmed.ncbi.nlm.nih.gov/12345/"
    assert len(captured) == 2
    assert captured[0][0].endswith("esearch.fcgi")
    assert captured[0][1]["retmax"] == "20"
    assert captured[1][0].endswith("esummary.fcgi")


@pytest.mark.asyncio
async def test_pubmed_search_returns_empty_list_without_upstream_call(settings):
    async def handler(_request: httpx.Request) -> httpx.Response:
        raise AssertionError("The upstream should not be called for an empty query")

    client = httpx.AsyncClient(
        base_url=settings.ncbi_eutils_base_url.rstrip("/"),
        transport=httpx.MockTransport(handler),
    )
    pubmed = PubMedClient(settings, client=client)
    try:
        assert await pubmed.search("   ") == []
    finally:
        await client.aclose()


@pytest.mark.asyncio
async def test_pubmed_rate_limit_is_reported_as_specific_error(settings):
    settings.ncbi_requests_per_second = 10

    async def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": "rate limit exceeded"})

    client = httpx.AsyncClient(
        base_url=settings.ncbi_eutils_base_url.rstrip("/"),
        transport=httpx.MockTransport(handler),
    )
    pubmed = PubMedClient(settings, client=client)
    try:
        with pytest.raises(UpstreamRateLimitError):
            await pubmed.search("trial outcomes")
    finally:
        await client.aclose()
