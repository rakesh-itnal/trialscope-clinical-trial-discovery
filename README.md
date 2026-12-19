# TrialScope

**Evidence-linked clinical trial discovery and biomedical literature explorer.**

TrialScope searches public ClinicalTrials.gov study registrations and PubMed publication metadata, normalizes records into stable domain models, ranks results with explainable lexical retrieval, and preserves original source links and eligibility text.

> **Safety boundary:** TrialScope is for research discovery only. It does not diagnose, recommend treatment, or determine whether a person qualifies for a clinical study. Verify every record with its official source and the study team. Do not enter patient identifiers or private health information.

## Technology

- **Backend:** Python 3.11+, FastAPI, Pydantic, HTTPX, Prometheus metrics
- **Retrieval:** BM25-style lexical ranking; optional local Sentence Transformers reranking
- **Data sources:** ClinicalTrials.gov API v2 and NCBI E-utilities / PubMed
- **Frontend:** React, TypeScript, Vite
- **Operations:** Docker Compose, Prometheus, GitHub Actions, Ruff, pytest, dependency auditing

## Architecture

```text
React + TypeScript
       |
       v
FastAPI (versioned REST API, validation, metrics)
       |
       +--> Study Search Service --> ClinicalTrials.gov API v2
       |
       +--> Study Detail Service --> ClinicalTrials.gov API v2
       |
       +--> Literature Search Service --> NCBI E-utilities / PubMed
       |
       v
Domain normalization --> BM25 --> optional semantic reranking
       |
       v
Original registry links + source freshness + study metadata
```

The application starts as a modular monolith. API routes, domain schemas, application services, retrieval logic, and external data adapters are kept separate so components can evolve independently.

## Repository layout

```text
backend/
  src/trialscope/
    api/v1/routes/       # Versioned HTTP endpoints
    core/                # Settings, cache, logging, metrics
    domain/              # Stable domain models
    external/            # ClinicalTrials.gov and PubMed clients
    ranking/             # BM25 and optional semantic ranking
    services/            # Search and normalization use cases
    workers/             # Public-study snapshot worker
  tests/                 # Unit, contract, and API tests
frontend/
  src/                   # React UI, API client, components
data/evaluation/         # Synthetic retrieval evaluation queries
docs/                    # Architecture, API, safety, operations, ADRs
infra/                   # Docker Compose and Prometheus config
scripts/                 # Evaluation and fixture validation
.github/workflows/       # CI, Docker, dependency/security checks
```

## Local development

Requirements: Python 3.11+, Node.js 22+, Git.

```bash
cp .env.example .env
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
uvicorn trialscope.main:app --reload --app-dir src
```

In another terminal:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open the web client at `http://localhost:5173` and API docs at `http://localhost:8000/docs`.

Run backend quality checks:

```bash
cd backend
pytest --cov=trialscope --cov-report=term-missing
ruff check .
```

Run the web checks:

```bash
cd frontend
npm run lint
npm run build
```

Docker Compose:

```bash
docker compose -f infra/docker-compose.yml up --build
```

## Data sources and provenance

- **ClinicalTrials.gov API v2:** trial registration, design, status, locations, eligibility text, and source data timestamp.
- **NCBI E-utilities / PubMed:** publication identifiers and bibliographic metadata.

The application preserves official record URLs. Registry data can change after retrieval; the timestamp shown by the upstream source is not necessarily the last revision time of an individual study.

## Evaluation

The repository includes a small synthetic retrieval dataset and a script reporting Precision@5, Recall@5, and MRR. These examples validate that the evaluation pipeline runs; they are **not** a benchmark of clinical search quality. A reviewed and held-out relevance dataset is required before making quality claims.

## Security and intended use

- Only public registry and publication metadata are used in the initial release.
- No patient records or identifiers are needed.
- API keys and environment-specific settings belong in environment variables, not source control.
- Eligibility text is displayed as published and is not interpreted into an individual decision.
- Search rankings are navigation aids, not clinical quality, efficacy, or safety scores.

See [Safety](docs/SAFETY.md), [Data Sources](docs/DATA_SOURCES.md), [Architecture](docs/ARCHITECTURE.md), and [Operations](docs/OPERATIONS.md).

## License

MIT. See [LICENSE](LICENSE).
