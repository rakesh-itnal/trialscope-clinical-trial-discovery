# Delivery roadmap

## Milestone 1 — Reliable discovery MVP

- [x] ClinicalTrials.gov v2 client with timeout and error handling
- [x] Stable study schema and source links
- [x] Explainable lexical ranker
- [x] Optional embedding-based ranking interface
- [x] PubMed metadata search
- [x] FastAPI endpoints and responsive React client
- [x] Fixture-driven tests and CI

## Milestone 2 — Research workflow

- [ ] Persistent study snapshots with SQL migrations
- [ ] Idempotent ingestion and scheduled refresh worker
- [ ] Study comparison workspace
- [ ] NCT-to-PubMed relationship enrichment
- [ ] User-controlled saved searches without sensitive health profiles

## Milestone 3 — Retrieval quality

- [ ] Curated human-reviewed relevance set
- [ ] BM25 vs semantic vs hybrid ablation report
- [ ] Query expansion evaluated against a holdout set
- [ ] NDCG@K and per-condition fairness/coverage slices

## Milestone 4 — Production hardening

- [ ] Authentication and role-scoped researcher workspace
- [ ] Database migrations and backup/restore procedures
- [ ] Redis cache and background queue when load justifies them
- [ ] OpenTelemetry traces and SLO dashboards
- [ ] Infrastructure-as-code deployment target
