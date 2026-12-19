"""Validate that committed upstream fixtures have the expected top-level shape."""
import json
from pathlib import Path


def main() -> None:
    fixture = Path(__file__).resolve().parents[1] / "backend" / "tests" / "fixtures" / "clinicaltrials_search.json"
    payload = json.loads(fixture.read_text(encoding="utf-8"))
    if not isinstance(payload.get("studies"), list):
        raise SystemExit("Fixture must contain a studies array")
    if "totalCount" not in payload:
        raise SystemExit("Fixture must contain totalCount")
    print(f"Validated {len(payload['studies'])} study fixture(s)")


if __name__ == "__main__":
    main()
