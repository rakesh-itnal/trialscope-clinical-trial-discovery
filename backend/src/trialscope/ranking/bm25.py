import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

_TOKEN_PATTERN = re.compile(r"[a-z0-9]+", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in _TOKEN_PATTERN.findall(text or "")]


@dataclass(frozen=True)
class ScoredDocument:
    index: int
    score: float
    matched_terms: list[str]


class BM25Ranker:
    """Transparent BM25-style ranking for the candidate set returned by the registry."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b

    def score(self, query: str, documents: Iterable[str]) -> list[ScoredDocument]:
        tokenized = [tokenize(document) for document in documents]
        if not tokenized:
            return []
        query_terms = list(dict.fromkeys(tokenize(query)))
        if not query_terms:
            return [ScoredDocument(index=i, score=0.0, matched_terms=[]) for i in range(len(tokenized))]

        doc_lengths = [len(tokens) for tokens in tokenized]
        average_length = sum(doc_lengths) / max(len(doc_lengths), 1)
        counters = [Counter(tokens) for tokens in tokenized]
        document_frequency = {
            term: sum(1 for counter in counters if counter.get(term, 0) > 0)
            for term in query_terms
        }
        results: list[ScoredDocument] = []
        total_docs = len(tokenized)
        for index, counter in enumerate(counters):
            total_score = 0.0
            matched: list[str] = []
            for term in query_terms:
                frequency = counter.get(term, 0)
                if not frequency:
                    continue
                matched.append(term)
                df = document_frequency[term]
                inverse_frequency = math.log(1 + (total_docs - df + 0.5) / (df + 0.5))
                denominator = frequency + self.k1 * (
                    1 - self.b + self.b * doc_lengths[index] / max(average_length, 1.0)
                )
                total_score += inverse_frequency * frequency * (self.k1 + 1) / denominator
            results.append(ScoredDocument(index=index, score=total_score, matched_terms=matched))
        return sorted(results, key=lambda item: item.score, reverse=True)
