# ADR 0001: Start with a modular monolith

- **Status:** Accepted
- **Context:** The first version integrates two public data APIs and provides a search interface. Splitting it into independently deployed services would add operational overhead before domain contracts and workload needs are understood.
- **Decision:** Use one FastAPI application with explicit domain, service, external-client, ranking, and API layers.
- **Consequences:** The project remains easy to run locally and in Docker, while adapters can be extracted into workers or services when throughput or ownership boundaries justify it.
