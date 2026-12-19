import httpx

from trialscope.core.config import Settings
from trialscope.core.metrics import UPSTREAM_ERRORS
from trialscope.domain.study import Study
from trialscope.external.errors import UpstreamRateLimitError, UpstreamServiceError
from trialscope.services.study_normalizer import normalize_study


class ClinicalTrialsClient:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None) -> None:
        self._settings = settings
        self._client = client or httpx.AsyncClient(
            base_url=settings.clinicaltrials_api_base_url.rstrip("/"),
            timeout=settings.http_timeout_seconds,
            headers={"User-Agent": "TrialScope/0.1 (public research discovery application)"},
        )
        self._owns_client = client is None

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def search_studies(
        self,
        query: str,
        location: str | None = None,
        recruitment_status: str | None = None,
        page_size: int | None = None,
        page_token: str | None = None,
    ) -> tuple[list[Study], int | None, str | None]:
        size = min(page_size or self._settings.clinicaltrials_page_size,
                   self._settings.clinicaltrials_max_page_size)
        params: dict[str, str | int] = {"format": "json", "pageSize": size}
        if query.strip():
            params["query.term"] = query.strip()
        if location and location.strip():
            params["query.locn"] = location.strip()
        if recruitment_status:
            params["filter.overallStatus"] = recruitment_status
        if page_token:
            params["pageToken"] = page_token

        try:
            response = await self._client.get("studies", params=params)
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            reason = "rate_limit" if status_code == 429 else "http_error"
            UPSTREAM_ERRORS.labels("clinicaltrials", reason).inc()
            if status_code == 429:
                raise UpstreamRateLimitError("ClinicalTrials.gov rate limit reached") from exc
            raise UpstreamServiceError(
                f"ClinicalTrials.gov returned HTTP {status_code}"
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            UPSTREAM_ERRORS.labels("clinicaltrials", "transport_or_payload_error").inc()
            raise UpstreamServiceError("Could not retrieve valid study data from ClinicalTrials.gov") from exc

        raw_studies = payload.get("studies", [])
        studies = [normalize_study(item) for item in raw_studies]
        studies = [study for study in studies if study is not None]
        total = payload.get("totalCount")
        next_token = payload.get("nextPageToken")
        return studies, total if isinstance(total, int) else None, next_token

    async def get_study(self, nct_id: str) -> Study | None:
        if len(nct_id) != 11 or not nct_id.startswith("NCT") or not nct_id[3:].isdigit():
            raise ValueError("Study identifier must be an NCT number, for example NCT01234567")
        try:
            response = await self._client.get(f"studies/{nct_id}", params={"format": "json"})
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                return None
            if exc.response.status_code == 429:
                UPSTREAM_ERRORS.labels("clinicaltrials", "rate_limit").inc()
                raise UpstreamRateLimitError("ClinicalTrials.gov rate limit reached") from exc
            UPSTREAM_ERRORS.labels("clinicaltrials", "http_error").inc()
            raise UpstreamServiceError(
                f"ClinicalTrials.gov returned HTTP {exc.response.status_code}"
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise UpstreamServiceError("Could not retrieve the requested study record") from exc
        return normalize_study(payload)

    async def get_data_version(self) -> str | None:
        try:
            response = await self._client.get("version")
            response.raise_for_status()
            payload = response.json()
            return payload.get("dataTimestamp")
        except (httpx.HTTPError, ValueError):
            return None
