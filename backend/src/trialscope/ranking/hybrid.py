from typing import Any, Sequence
from trialscope.core.config import Settings
from trialscope.domain.study import Study
from trialscope.ranking.bm25 import BM25Ranker


class HybridRanker:
    """Lexical-first ranking with an optional local sentence-transformer reranker.

    Semantic ranking is opt-in. If the optional package or configured model is unavailable,
    the service falls back to BM25 instead of making the public search endpoint unavailable.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._bm25 = BM25Ranker()
        self._encoder = None

    def _get_encoder(self) -> Any | None:
        if not self._settings.enable_semantic_ranking:
            return None
        if self._encoder is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._encoder = SentenceTransformer(
                    self._settings.embedding_model,
                    cache_folder=self._settings.semantic_model_cache_dir,
                )
            except (ImportError, OSError, RuntimeError):
                return None
        return self._encoder

    def rank(self, query: str, studies: Sequence[Study]) -> list[Study]:
        if not studies:
            return []
        corpus = [
            " ".join([
                study.title,
                " ".join(study.conditions),
                " ".join(study.interventions),
                study.brief_summary or "",
                study.detailed_description or "",
            ])
            for study in studies
        ]
        lexical = self._bm25.score(query, corpus)
        lexical_by_index = {item.index: item for item in lexical}
        encoder = self._get_encoder()
        semantic_scores: dict[int, float] = {}
        if encoder is not None:
            try:
                import numpy as np
                vectors = encoder.encode([query, *corpus], normalize_embeddings=True)
                semantic_scores = {
                    index: float(np.dot(vectors[0], vectors[index + 1]))
                    for index in range(len(studies))
                }
            except (RuntimeError, ValueError):
                semantic_scores = {}

        use_semantic = bool(semantic_scores)
        lexical_weight = self._settings.ranking_bm25_weight
        semantic_weight = self._settings.ranking_semantic_weight if use_semantic else 0.0
        if use_semantic and lexical_weight + semantic_weight > 0:
            total_weight = lexical_weight + semantic_weight
            lexical_weight /= total_weight
            semantic_weight /= total_weight

        ranked: list[Study] = []
        for index, study in enumerate(studies):
            lexical_score = lexical_by_index[index].score
            semantic_score = semantic_scores.get(index, 0.0)
            score = lexical_weight * lexical_score + semantic_weight * max(semantic_score, 0.0)
            ranked.append(study.model_copy(update={
                "relevance_score": round(score, 5),
                "matched_terms": lexical_by_index[index].matched_terms,
            }))
        return sorted(ranked, key=lambda study: study.relevance_score, reverse=True)
