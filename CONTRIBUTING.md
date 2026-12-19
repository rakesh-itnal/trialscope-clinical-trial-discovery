# Contributing to TrialScope

Thank you for helping improve TrialScope. Contributions should improve research discovery, source traceability, reliability, accessibility, or safety without turning the project into a diagnostic or treatment tool.

## Before opening a pull request

1. Check existing issues and pull requests for overlap.
2. For a substantial feature, open an issue describing the user problem and proposed boundary.
3. Keep changes focused and explain the trade-offs.
4. Do not add patient-identifiable data, credentials, private health datasets, or unlicensed research data.

## Development workflow

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
ruff check .
```

For the web client:

```bash
cd frontend
npm install
npm run lint
npm run build
```

## Code expectations

- Keep external API payloads inside `external/` adapters and normalize them at the boundary.
- Prefer typed domain models, small use cases, and explicit error mapping.
- Put secrets, URLs, timeouts, cache sizes, and model identifiers in environment configuration.
- Use mocked HTTP transports and deterministic fixtures in tests.
- Include tests for error conditions and empty/malformed upstream responses.
- Keep source links and data freshness visible.
- Any AI-generated criteria summary must retain the original text and be labelled as unverified.

## Pull request checklist

- [ ] The change has a clear user or engineering purpose.
- [ ] Tests cover the new behavior and failure paths.
- [ ] `pytest` and `ruff check .` pass.
- [ ] Frontend lint and build pass when frontend code changes.
- [ ] Documentation and `.env.example` are updated when configuration changes.
- [ ] No credentials, personal data, or restricted datasets are included.
- [ ] Safety boundary and source provenance are preserved.
