# Operations and runbook

## Service endpoints

- Liveness: `GET /api/v1/health`
- Upstream readiness and source timestamp: `GET /api/v1/ready`
- Metrics: `GET /metrics`

## Common failure modes

### ClinicalTrials.gov timeout or 5xx

The API maps upstream transport/server failures to HTTP 502. Verify network connectivity and the upstream service status. Search uses explicit timeouts and can be retried by the caller.

### Upstream rate limit

A 429 from ClinicalTrials.gov or a 403/429 from NCBI is mapped to HTTP 503. Respect the source's published request limits. PubMed calls are paced within each client process; horizontally scaled deployments must also enforce a shared per-IP rate policy.

### No study results

No results does not mean that no study exists. Try a broader condition/intervention term, remove the location filter, and inspect the official registry search. Check the upstream data timestamp.

### Semantic model unavailable

Semantic ranking is opt-in. If Sentence Transformers or the configured model is unavailable, the ranker falls back to lexical BM25 so the search endpoint remains usable.

## Operational metrics

- `trialscope_http_requests_total`
- `trialscope_http_request_duration_seconds`
- `trialscope_upstream_errors_total`

Monitor request error rates, search latency, upstream rate limits, and freshness timestamp. Do not log free-text user health details or identifiers.

## Recovery

TrialScope is stateless for user searches. The CLI data sync worker writes bounded public JSON snapshots to `.data/`; if the snapshot is corrupted, remove only the affected generated file and re-run the explicit sync command. Do not delete model cache data unless it needs to be re-downloaded.
