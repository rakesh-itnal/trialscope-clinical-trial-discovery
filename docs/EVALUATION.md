# Retrieval evaluation

## Metrics

- **Precision@K:** fraction of the top K results judged relevant.
- **Recall@K:** fraction of all labelled relevant records found in the top K.
- **MRR:** reciprocal rank of the first relevant item.
- **NDCG@K:** planned for the next benchmark expansion with graded relevance.

## Current fixture set

`data/evaluation/queries.json` contains two deliberately small synthetic ranking cases. It is a smoke baseline for the evaluation harness, not a benchmark of clinical search quality.

Run:

```bash
python scripts/evaluate_retrieval.py
```

## Next evaluation milestone

Build a reviewed query set with multiple reviewers, explicit relevance grades, and public NCT identifiers. Split query development and holdout sets. Report per-condition and per-location slices, failure examples, zero-result behavior, ranking latency, and model/version metadata. Do not claim medical accuracy from information-retrieval metrics.
