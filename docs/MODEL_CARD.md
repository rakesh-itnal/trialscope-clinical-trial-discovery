# Model card: optional sentence-embedding ranker

## Model

Default configured model: `sentence-transformers/all-MiniLM-L6-v2`.

Semantic ranking is optional and disabled by default. When enabled, the model is loaded locally by Sentence Transformers and scores the similarity between the user's search phrase and the normalized study title, conditions, interventions, and summary.

## Intended use

- Improve ordering of already retrieved public study records.
- Support exploratory information discovery and query-result navigation.
- Compare lexical ranking with semantic ranking in a controlled evaluation set.

## Out-of-scope use

- Diagnosing a disease.
- Recommending or ranking treatments.
- Predicting treatment response or safety.
- Determining patient-level study eligibility.
- Making clinical, recruitment, or resource-allocation decisions.

## Limitations

The default model is a general-purpose sentence embedding model, not a clinically validated model. Semantic similarity can surface conceptually related but irrelevant studies. BM25 matched terms and original source links remain visible so users can inspect why a record was retrieved. Results require human review.

## Evaluation requirements

Before enabling semantic ranking for a broader audience, compare BM25-only, semantic-only, and hybrid modes on a human-reviewed holdout set. Report Precision@K, Recall@K, MRR, NDCG@K, zero-result rates, subgroup coverage, and latency. Do not interpret ranking metrics as diagnostic performance.

## Configuration

- `ENABLE_SEMANTIC_RANKING`
- `EMBEDDING_MODEL`
- `SEMANTIC_MODEL_CACHE_DIR`
- `RANKING_BM25_WEIGHT`
- `RANKING_SEMANTIC_WEIGHT`
