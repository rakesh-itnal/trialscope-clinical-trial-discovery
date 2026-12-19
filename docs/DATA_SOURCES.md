# Public data sources

## ClinicalTrials.gov API v2

- Base URL: `https://clinicaltrials.gov/api/v2`
- Search endpoint: `GET /studies`
- Study detail endpoint: `GET /studies/{NCTId}`
- Data version endpoint: `GET /version`
- Search parameters used by TrialScope: `query.term`, `query.locn`, `filter.overallStatus`, `pageSize`, `pageToken`, and `format=json`.
- The upstream API provides a `dataTimestamp` value. TrialScope exposes this timestamp through `/api/v1/ready` so operators can tell when the source data was last refreshed.
- Study data may change after retrieval. A returned record must always link back to the official source page.

## PubMed through NCBI E-utilities

- Base URL: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils`
- Search endpoint: `esearch.fcgi` with `db=pubmed`
- Summary endpoint: `esummary.fcgi` with the returned PubMed IDs
- Optional parameters: `tool`, `email`, and `api_key`.
- NCBI documents a conservative request ceiling of 3 requests/second without an API key and up to 10 requests/second with one. TrialScope defaults to 3 requests/second and serializes calls within a client instance.

## Data and privacy rules

- TrialScope indexes public study and publication metadata only.
- Do not collect or store patient identifiers, medical-record numbers, contact details, or free-text case histories.
- No patient-level health records or restricted clinical datasets are required for the first milestone.
- Preserve official source identifiers, study links, and retrieval timestamp for traceability.
- Respect the source's terms, rate limits, update cadence, and attribution requirements.
