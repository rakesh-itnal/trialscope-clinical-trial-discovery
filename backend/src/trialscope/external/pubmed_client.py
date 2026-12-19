import asyncio
import time
from typing import Any
import httpx
from trialscope.core.config import Settings
from trialscope.domain.study import PubMedArticle
from trialscope.external.errors import UpstreamRateLimitError, UpstreamServiceError
from trialscope.core.metrics import UPSTREAM_ERRORS


class PubMedClient:
    """Small E-utilities client with conservative request pacing."""

    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None) -> None:
        self._settings = settings
        self._client = client or httpx.AsyncClient(
            base_url=settings.ncbi_eutils_base_url.rstrip("/"),
            timeout=settings.http_timeout_seconds,
            headers={"User-Agent": f"{settings.ncbi_tool}/0.1 ({settings.ncbi_email or 'contact-not-provided'})"},
        )
        self._owns_client = client is None
        self._lock = asyncio.Lock()
        self._last_request_at = 0.0

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def _pace_requests(self) -> None:
        interval = 1.0 / self._settings.ncbi_requests_per_second
        async with self._lock:
            wait_for = interval - (time.monotonic() - self._last_request_at)
            if wait_for > 0:
                await asyncio.sleep(wait_for)
            self._last_request_at = time.monotonic()

    def _common_params(self) -> dict[str, str]:
        params = {"tool": self._settings.ncbi_tool, "retmode": "json"}
        if self._settings.ncbi_email:
            params["email"] = self._settings.ncbi_email
        if self._settings.ncbi_api_key:
            params["api_key"] = self._settings.ncbi_api_key
        return params

    async def search(self, query: str, limit: int = 10) -> list[PubMedArticle]:
        if not query.strip():
            return []
        await self._pace_requests()
        search_params: dict[str, Any] = {
            **self._common_params(), "db": "pubmed", "term": query.strip(),
            "retmax": min(max(limit, 1), 50),
        }
        try:
            response = await self._client.get("esearch.fcgi", params=search_params)
            response.raise_for_status()
            search_payload = response.json()
            ids = search_payload.get("esearchresult", {}).get("idlist", [])
            if not ids:
                return []
            await self._pace_requests()
            summary_response = await self._client.get(
                "esummary.fcgi", params={**self._common_params(), "db": "pubmed", "id": ",".join(ids)}
            )
            summary_response.raise_for_status()
            summary_payload = summary_response.json().get("result", {})
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            reason = "rate_limit" if status_code in {403, 429} else "http_error"
            UPSTREAM_ERRORS.labels("pubmed", reason).inc()
            if status_code in {403, 429}:
                raise UpstreamRateLimitError("NCBI E-utilities rate limit reached") from exc
            raise UpstreamServiceError(f"NCBI E-utilities returned HTTP {status_code}") from exc
        except (httpx.HTTPError, ValueError) as exc:
            UPSTREAM_ERRORS.labels("pubmed", "transport_or_payload_error").inc()
            raise UpstreamServiceError("Could not retrieve PubMed literature records") from exc

        articles: list[PubMedArticle] = []
        for pmid in ids:
            item = summary_payload.get(pmid, {})
            title = item.get("title")
            if not title:
                continue
            articles.append(PubMedArticle(
                pmid=str(pmid),
                title=str(title).rstrip("."),
                journal=item.get("fulljournalname") or item.get("source"),
                publication_date=item.get("pubdate"),
                source_url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            ))
        return articles
