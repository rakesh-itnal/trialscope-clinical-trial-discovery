"""Run an offline retrieval benchmark over the documented toy evaluation set."""
import json
from pathlib import Path
import sys

backend_src = Path(__file__).resolve().parents[1] / "backend" / "src"
sys.path.insert(0, str(backend_src))
from trialscope.ranking.bm25 import BM25Ranker  # noqa: E402


def reciprocal_rank(relevant: set[str], ranked: list[str]) -> float:
    for position, identifier in enumerate(ranked, start=1):
        if identifier in relevant:
            return 1.0 / position
    return 0.0


def main() -> None:
    dataset_path = Path(__file__).resolve().parents[1] / "data" / "evaluation" / "queries.json"
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    metrics = {"precision_at_5": [], "recall_at_5": [], "mrr": []}
    for item in dataset:
        docs = [entry["text"] for entry in item["candidates"]]
        ranked = BM25Ranker().score(item["query"], docs)
        ranked_ids = [item["candidates"][entry.index]["id"] for entry in ranked]
        relevant = set(item["relevant_ids"])
        top_five = ranked_ids[:5]
        hits = len(set(top_five) & relevant)
        metrics["precision_at_5"].append(hits / max(len(top_five), 1))
        metrics["recall_at_5"].append(hits / max(len(relevant), 1))
        metrics["mrr"].append(reciprocal_rank(relevant, ranked_ids))
    summary = {key: round(sum(values) / max(len(values), 1), 4) for key, values in metrics.items()}
    print(json.dumps({"evaluation_cases": len(dataset), "metrics": summary}, indent=2))


if __name__ == "__main__":
    main()
