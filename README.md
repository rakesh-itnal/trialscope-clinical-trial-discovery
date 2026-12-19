# TrialScope

**Evidence-linked clinical trial discovery and research explorer.** TrialScope helps patients, caregivers, and research teams find public clinical-study records, compare study designs, inspect eligibility criteria, and trace every result to its source. It is a discovery and information-navigation tool, not a diagnostic system and not a determination of clinical-trial eligibility.

> **Safety boundary:** TrialScope does not diagnose, recommend treatment, rank therapies, or confirm that a person qualifies for a study. Search results and eligibility criteria must be reviewed with the study team or a qualified healthcare professional. Do not enter names, contact details, medical-record numbers, or other directly identifying information.

## Why this project exists

ClinicalTrials.gov provides a public REST API for registered study records, while NCBI E-utilities provides programmatic access to PubMed and other NCBI databases. TrialScope turns these public sources into a usable, explainable application with structured search, evidence links, retrieval evaluation, and operational controls.

## Core capabilities

- Search public clinical-trial records by condition, intervention, free-text terms, location, and recruitment status.
- Normalize the nested ClinicalTrials.gov v2 response into a stable application schema.
- Rank returned studies using explainable lexical relevance; optionally blend local sentence-embedding similarity.
- Inspect phase, status, sponsor, study design, sites, and original inclusion/exclusion text.
- Search PubMed records separately and preserve source links and identifiers.
- Track the upstream data timestamp and show when the source was last refreshed.
- Run repeatable offline retrieval evaluations and API tests with recorded fixtures.
- Deploy the API and web client with Docker Compose; run lint, type, test, dependency-audit, and build checks in GitHub Actions.

## Architecture

```text
                ┌──────────────────────────────┐
                │ React + TypeScript Web App   │
                └──────────────┬───────────────┘
                               │ HTTPS / JSON
                ┌──────────────▼───────────────┐
                │ FastAPI / Versioned REST API │
                │ validation • CORS • metrics  │
                └──────────────┬───────────────┘
                               │
             ┌─────────────────┼──────────────────┐
             │                 │                  │
   ┌─────────▼────────┐ ┌──────▼─────────┐ ┌──────▼──────────┐
   │ Study Search     │ │ Study Details  │ │ Literature      │
   │ Use Case         │ │ Use Case       │ │ Search Use Case │
   └─────────┬────────┘ └──────┬─────────┘ └──────┬──────────┘
             │                 │                  │
   ┌─────────▼─────────────────▼──────────────────▼─────────┐
   │ Domain normalization • BM25 • optional semantic ranker │
   └─────────┬──────────────────────────────────┬────────────┘
             │                                  │
   ┌─────────▼────────────┐          ┌──────────▼─────────────┐
   │ ClinicalTrials.gov   │          │ NCBI E-utilities       │
   │ API v2 client        │          │ PubMed client          │
   └──────────────────────┘          └────────────────────────┘
             │                                  │
             └─────────────────┬────────────────┘
                               │
                    ┌──────────▼───────────┐
                    │ CLI JSON Snapshot    │
                    │ Worker Output        │
                    └──────────────────────┘
```

The API uses a modular-monolith layout: domain models and use cases are independent of FastAPI route handlers and external HTTP clients. This keeps the first deployment simple while preserving clear boundaries for future workers, vector indexing, and additional data providers.

## Repository layout

```text
trialscope-clinical-trial-discovery/
├── .github/workflows/             # CI, dependency and security checks
├── backend/
│   ├── src/trialscope/            # Application package
│   │   ├── api/v1/routes/          # Versioned HTTP endpoints
│   │   ├── core/                   # Settings, logging, metrics
│   │   ├── domain/                 # Stable domain schemas
│   │   ├── external/               # ClinicalTrials.gov and NCBI clients
│   │   ├── ranking/                # BM25 and optional semantic scoring
│   │   ├── services/                # Application use cases
│   │   └── workers/                 # Explicit data synchronization jobs
│   └── tests/                      # Unit, contract, integration tests
├── frontend/                       # React + TypeScript interface
├── data/                           # Public-source fixtures and evaluation queries
├── docs/                           # Architecture, safety, data, API, ADRs
├── infra/                          # Docker Compose and Prometheus configuration
├── scripts/                        # Repeatable developer and evaluation scripts
└── Makefile
```

## Quick start (local development)

### Prerequisites

- Python 3.11 or later
- Node.js 22 or later
- Git

### 1. Configure the environment

```bash
cp .env.example .env
```

Edit `.env` only when you need to change defaults. No private API key is required for ClinicalTrials.gov. An NCBI API key is optional; the client uses the lower request rate when it is absent.

### 2. Start the API

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
uvicorn trialscope.main:app --reload --app-dir src
```

The API is available at `http://localhost:8000`. Interactive API documentation is at `http://localhost:8000/docs`.

### 3. Start the web application

In another terminal:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`.

### 4. Run tests and quality checks

```bash
cd backend
pytest --cov=trialscope --cov-report=term-missing
ruff check .
```

```bash
cd frontend
npm run lint
npm run build
```

### 5. Run with Docker Compose

From the repository root:

```bash
docker compose -f infra/docker-compose.yml up --build
```

Open `http://localhost:5173`; API docs are at `http://localhost:8000/docs`.

## Configuration

Runtime settings are read from environment variables. See `.env.example` for the complete list. Important controls include upstream URLs, request timeouts, page-size limits, NCBI contact details, data-cache TTL, ranking weights, cache capacity, and the optional embedding model. Do not commit `.env` or credentials.

## Data sources

- **ClinicalTrials.gov API v2** — study registrations, status, design, locations, and eligibility text. API version and data refresh metadata are available from the upstream `/version` endpoint.
- **NCBI E-utilities / PubMed** — publication metadata associated with biomedical topics. Respect NCBI usage guidance; the default client rate is conservative and can be increased when using an API key.

See [Data Sources](docs/DATA_SOURCES.md) for endpoint details, refresh behavior, and attribution.

## Evaluation philosophy

A search result is useful only when the result is relevant and traceable. Retrieval evaluation therefore records relevance judgements and reports Precision@K, Recall@K, MRR, and NDCG@K. Evaluation fixtures are examples for engineering tests, not evidence of clinical performance. See [Evaluation](docs/EVALUATION.md).

## Safety and intended use

TrialScope is a public-record discovery tool. It is not a medical device, diagnosis engine, treatment recommendation system, or eligibility decision-maker. The application must preserve source citations and original eligibility text, must not infer that a study is safe or appropriate for a person, and must not retain identifiable patient data. See [Safety](docs/SAFETY.md).

## Development principles

- Typed Python and TypeScript; schemas at external-data boundaries.
- Configuration through environment variables; no credentials or machine-specific paths in source code.
- Async network clients with timeouts and explicit error mapping.
- Stable domain models separated from upstream API payloads.
- Tests use deterministic fixtures and mock transports; CI does not depend on live external APIs.
- Retrieval quality, latency, and error rates are measurable.
- No backfilled or fabricated project history; commits represent real implementation milestones.

## Roadmap

1. Public study search, normalization, explainable ranking, and evidence links.
2. PubMed enrichment, source freshness, and offline evaluation baseline.
3. Persistent study snapshots and scheduled ingestion with idempotent upserts.
4. Optional local embedding model and hybrid lexical/semantic retrieval benchmark.
5. Researcher workspace: study comparison, saved searches, cohort-feasibility aggregates.
6. Production hardening: authentication, audit events, rate limiting, deployment automation, and SLOs.

## License

MIT. See [LICENSE](LICENSE).
