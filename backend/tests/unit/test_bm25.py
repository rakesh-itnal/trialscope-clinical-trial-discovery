from trialscope.ranking.bm25 import BM25Ranker, tokenize


def test_tokenize_removes_punctuation_and_normalizes_case():
    assert tokenize("Lung-Cancer, trial 2026!") == ["lung", "cancer", "trial", "2026"]


def test_bm25_ranks_matching_document_first():
    documents = [
        "A recruiting study of adults with lung cancer.",
        "A study of seasonal allergies.",
        "Lung cancer therapy and oncology research.",
    ]
    ranked = BM25Ranker().score("lung cancer", documents)
    assert ranked[0].index in {0, 2}
    assert ranked[0].score > ranked[1].score
    assert set(ranked[0].matched_terms) == {"lung", "cancer"}
