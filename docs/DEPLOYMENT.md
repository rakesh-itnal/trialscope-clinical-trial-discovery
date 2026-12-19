# Deployment guide

## Local Docker Compose

```bash
cp .env.example .env
docker compose -f infra/docker-compose.yml up --build
```

## Environment

All upstream URLs, request limits, timeouts, CORS origins, ranking parameters, cache settings, and model options are configured through environment variables. The first release keeps search results in a bounded in-memory cache and the snapshot worker writes JSON files; it does not require a database. For a public deployment, restrict CORS to the deployed web origin, use HTTPS at the ingress, and keep `.env` outside version control.

## Health and metrics

- `GET /api/v1/health` — process liveness.
- `GET /api/v1/ready` — upstream ClinicalTrials.gov freshness check.
- `GET /metrics` — Prometheus-compatible request counts and latency histograms.

## Operational checklist

- Set `APP_ENV=production` and `LOG_LEVEL=INFO`.
- Restrict CORS to the exact frontend origin.
- Persist scheduled public-data snapshots outside the container if the snapshot worker is enabled; the current API cache is ephemeral and bounded.
- Configure container resource limits and HTTPS termination.
- Monitor 5xx responses, upstream timeouts, latency, and freshness timestamp.
- Keep dependency audit and security scanning enabled in CI.
