from stale_rag import rag
from stale_rag.corpus import chunk


def test_chunk_groups_three_sentences():
    para = ("The governor is Greg Gianforte, a Republican. He was elected in 2020. "
            "He took office in January 2021. The state senate has fifty members today.")
    # Three sentences per chunk; the short fourth one falls under MIN_CHARS.
    assert chunk([para]) == [
        "The governor is Greg Gianforte, a Republican. He was elected in 2020. "
        "He took office in January 2021."]


def test_bm25_prefers_matching_chunk():
    texts = ["The governor of Montana is Greg Gianforte.",
             "Paris is the capital and largest city of France.",
             "Montana is a state in the western United States."]
    s = rag.BM25(texts).scores("Who is the governor of Montana?")
    assert s[0] > 2 * max(s[1], s[2])


CORPUS = [
    {"article": "Montana", "revid": 1, "rev_date": "2020-09-01"},  # stale version
    {"article": "Montana", "revid": 2, "rev_date": "2026-10-01"},  # current version
    {"article": "Idaho", "revid": 3, "rev_date": "2026-09-01"},
    {"article": "Montana", "revid": 1, "rev_date": "2020-09-01"},
    {"article": "Montana", "revid": 2, "rev_date": "2026-10-01"},
]
LATEST = {"Montana": 2, "Idaho": 3}
CANDS = [(0, 9.0), (1, 8.9), (2, 5.0), (3, 4.0), (4, 3.0)]


def test_rankers(monkeypatch):
    monkeypatch.setattr(rag, "K", 3)
    assert rag.rank(CANDS, "raw", CORPUS, LATEST) == [0, 1, 2]
    assert rag.rank(CANDS, "newest_first", CORPUS, LATEST) == [1, 2, 0]
    assert rag.rank(CANDS, "latest", CORPUS, LATEST) == [1, 2, 4]
    assert 0 not in rag.rank(CANDS, "decay", CORPUS, LATEST)
