# Architecture

## Architectural style

TrialScope starts as a **modular monolith** with a ports-and-adapters boundary. This keeps deployment and debugging approachable while preventing external data formats from leaking into domain logic.

## Request flow

1. The React client submits a search query and optional filters.
2. FastAPI validates input size and types.
3. `StudySearchService` calls the ClinicalTrials.gov API v2 adapter.
4. `study_normalizer` converts the nested upstream JSON into the stable `Study` domain schema.
5. `HybridRanker` applies explainable BM25 relevance and optionally blends local sentence-transformer similarity.
6. The API returns each study with the original record URL, matched search terms, the upstream `dataTimestamp` when available, and a safety disclaimer.

## Bounded contexts

- **Study discovery:** public trial registry search and record detail.
- **Literature discovery:** PubMed query and publication metadata.
- **Retrieval/ranking:** lexical search, optional semantic scoring, metrics/evaluation.
- **Operations:** configuration, structured logs, request metrics, runtime health.

## Reliability

- Upstream requests have explicit timeouts and are mapped to HTTP 502 responses.
- Page size is bounded by environment configuration.
- ClinicalTrials.gov and NCBI clients are isolated behind adapters and injectable for tests.
- Test suites use deterministic fixture payloads and HTTP mock transports; no external service is required for CI.

## Future scale-out

The current CLI worker writes bounded public-data snapshots as JSON files. The next milestone can introduce a database repository, migrations, a vector index, and a queue worker. These are deliberately not faked in the initial release: the first milestone establishes stable domain contracts and observable API behavior first.
