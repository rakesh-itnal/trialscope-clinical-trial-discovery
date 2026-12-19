"""Sync a bounded public study query to a JSON snapshot for local research use.

This worker deliberately does not store user queries or patient details. It downloads
public study records only. A later milestone can replace this JSON sink with a database
repository and scheduled orchestration without changing the upstream client contract.
"""
import argparse
import asyncio
import json
from pathlib import Path
from trialscope.core.config import get_settings
from trialscope.external.clinicaltrials_client import ClinicalTrialsClient


async def run(query: str, location: str | None, output: Path, limit: int) -> None:
    settings = get_settings()
    client = ClinicalTrialsClient(settings)
    try:
        studies, total, next_token = await client.search_studies(
            query=query, location=location, page_size=limit
        )
        payload = {
            "source": "ClinicalTrials.gov API v2",
            "query": query,
            "total_count": total,
            "next_page_token": next_token,
            "studies": [study.model_dump(mode="json") for study in studies],
        }
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    finally:
        await client.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Download a bounded public ClinicalTrials.gov study snapshot")
    parser.add_argument("--query", required=True)
    parser.add_argument("--location")
    parser.add_argument("--output", type=Path, default=Path(".data/study_snapshot.json"))
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()
    asyncio.run(run(args.query, args.location, args.output, args.limit or get_settings().clinicaltrials_page_size))


if __name__ == "__main__":
    main()
