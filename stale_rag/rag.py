"""Real retrieval over the mixed-revision corpus, plus date-aware fixes.

    python -m stale_rag.rag retrieve            # index, retrieve, rerank -> data/retrieved.jsonl
    python -m stale_rag.rag run --model Qwen/Qwen2.5-0.5B-Instruct --limit 300
    python -m stale_rag.rag report results/rag__Qwen_Qwen2.5-0.5B-Instruct.jsonl

Retrievers: BM25 and a dense embedder (all-MiniLM-L6-v2), each taking the top
CANDIDATES chunks for the question. Rankers then pick K chunks to show:

  raw            the retriever's own top K
  newest_first   the same K chunks, reordered newest revision first (exploits
                 the first-passage effect without dropping anything)
  decay          scores multiplied by exp(-age / TAU_YEARS), then top K; needs
                 only timestamps, not document identity
  latest         drop chunks from any revision older than the newest revision
                 of the same article in the index, then top K; needs to know
                 which chunks are versions of the same document
"""
import argparse
import json
import math
import random
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from tqdm import tqdm

from .analyze import contrast
from .config import DATA, RESULTS, TASKS_FILE, TODAY
from .corpus import CORPUS_FILE
from .passages import mentions, name_patterns
from .readers import make_reader

RETRIEVED_FILE = DATA / "retrieved.jsonl"
EMB_FILE = DATA / "corpus_minilm.npy"
CANDIDATES = 50
K = 4
TAU_YEARS = 1.0
RANKERS = ["raw", "newest_first", "decay", "latest"]
RETRIEVERS = ["bm25", "dense"]
DATES = ["none", "true"]

_TOKEN = re.compile(r"\w+", re.U)


def tokens(text):
    return _TOKEN.findall(text.lower())


class BM25:
    def __init__(self, texts, k1=1.5, b=0.75):
        vocab, rows, cols, vals = {}, [], [], []
        lengths = []
        for i, t in enumerate(texts):
            counts = defaultdict(int)
            for w in tokens(t):
                counts[w] += 1
            lengths.append(sum(counts.values()))
            for w, c in counts.items():
                rows.append(i)
                cols.append(vocab.setdefault(w, len(vocab)))
                vals.append(c)
        tf = sparse.csr_matrix((vals, (rows, cols)), shape=(len(texts), len(vocab)), dtype=float)
        dl = np.asarray(lengths, dtype=float)
        df = np.bincount(tf.indices, minlength=len(vocab))
        idf = np.log(1 + (len(texts) - df + 0.5) / (df + 0.5))
        tf = tf.tocoo()
        norm = k1 * (1 - b + b * dl[tf.row] / dl.mean())
        w = tf.data * (k1 + 1) / (tf.data + norm) * idf[tf.col]
        self.weights = sparse.csc_matrix((w, (tf.row, tf.col)), shape=tf.shape)
        self.vocab = vocab

    def scores(self, query):
        cols = [self.vocab[w] for w in set(tokens(query)) if w in self.vocab]
        if not cols:
            return np.zeros(self.weights.shape[0])
        return np.asarray(self.weights[:, cols].sum(axis=1)).ravel()


class Dense:
    def __init__(self, texts, threads=4):
        import torch
        from sentence_transformers import SentenceTransformer
        torch.set_num_threads(threads)
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
        if EMB_FILE.exists() and np.load(EMB_FILE, mmap_mode="r").shape[0] == len(texts):
            self.emb = np.load(EMB_FILE)
        else:
            self.emb = self.model.encode(texts, batch_size=64, normalize_embeddings=True,
                                         show_progress_bar=True).astype(np.float32)
            np.save(EMB_FILE, self.emb)

    def scores(self, query):
        q = self.model.encode([query], normalize_embeddings=True)[0]
        return self.emb @ q


def age_years(rev_date, today=TODAY):
    return (today - date.fromisoformat(rev_date)).days / 365.25


def rank(cands, how, corpus, latest_rev):
    """cands: list of (idx, score), best first. Returns K chunk indices in display order."""
    if how == "raw":
        return [i for i, _ in cands[:K]]
    if how == "newest_first":
        top = [i for i, _ in cands[:K]]
        return sorted(top, key=lambda i: corpus[i]["rev_date"], reverse=True)
    if how == "decay":
        top = max(s for _, s in cands) or 1.0
        rescored = [(i, s / top * math.exp(-age_years(corpus[i]["rev_date"]) / TAU_YEARS))
                    for i, s in cands]
        return [i for i, _ in sorted(rescored, key=lambda x: -x[1])[:K]]
    if how == "latest":
        kept = [i for i, _ in cands if corpus[i]["revid"] == latest_rev[corpus[i]["article"]]]
        return kept[:K]
    raise ValueError(how)


def load_corpus():
    return [json.loads(l) for l in open(CORPUS_FILE, encoding="utf-8")]


def cmd_retrieve(args):
    corpus = load_corpus()
    texts = [c["text"] for c in corpus]
    latest_rev = {}
    for c in corpus:
        if c["rev_date"] >= latest_rev.get(c["article"], ("", None))[0]:
            latest_rev[c["article"]] = (c["rev_date"], c["revid"])
    latest_rev = {a: r for a, (_, r) in latest_rev.items()}
    tasks = [json.loads(l) for l in open(TASKS_FILE, encoding="utf-8")]
    print(f"{len(corpus)} chunks, {len(tasks)} questions")

    retrievers = {"bm25": BM25(texts), "dense": Dense(texts, args.threads)}
    rows = []
    for t in tqdm(tasks, desc="retrieve"):
        old_pats, new_pats = (name_patterns(t[k]["aliases"]) for k in ("old", "new"))
        for rname, r in retrievers.items():
            s = r.scores(t["question"])
            top = np.argpartition(-s, CANDIDATES)[:CANDIDATES]
            cands = sorted(((int(i), float(s[i])) for i in top), key=lambda x: -x[1])
            for how in RANKERS:
                shown = rank(cands, how, corpus, latest_rev)
                names = [("new" if mentions(corpus[i]["text"], new_pats) else "")
                         + ("old" if mentions(corpus[i]["text"], old_pats) else "")
                         for i in shown]
                first = next((n for n in names if n), "none")
                rows.append({"fact_id": t["fact_id"], "retriever": rname, "ranker": how,
                             "chunks": [corpus[i]["chunk_id"] for i in shown],
                             "has_new": any("new" in n for n in names),
                             "has_old": any("old" in n for n in names),
                             "first": first})
    with open(RETRIEVED_FILE, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    df = pd.DataFrame(rows)
    print(f"wrote {len(rows)} retrieved sets to {RETRIEVED_FILE}\n")
    print("retrieval quality (share of questions):")
    print(df.groupby(["retriever", "ranker"])[["has_new", "has_old"]].mean().round(3).join(
        df.assign(old_first=df["first"].str.startswith("old"))
          .groupby(["retriever", "ranker"])["old_first"].mean().round(3)))


def render(task, chunks, dates):
    parts = []
    for i, c in enumerate(chunks, 1):
        stamp = f" (Wikipedia, revision of {c['rev_date']})" if dates == "true" else ""
        parts.append(f"Source {i}{stamp}:\n{c['text']}")
    parts.append("Using the sources above, answer the question.")
    parts.append(f"Question: {task['question']}")
    return "Answer the question with just the person's full name.", "\n\n".join(parts)


def cmd_run(args):
    corpus = {c["chunk_id"]: c for c in load_corpus()}
    tasks = [json.loads(l) for l in open(TASKS_FILE, encoding="utf-8")]
    random.Random(args.seed).shuffle(tasks)  # same order and subset as run.py
    if args.limit:
        tasks = tasks[:args.limit]
    keep = {t["fact_id"]: t for t in tasks}
    sets = defaultdict(list)
    for line in open(RETRIEVED_FILE, encoding="utf-8"):
        r = json.loads(line)
        if r["fact_id"] in keep:
            sets[r["fact_id"]].append(r)

    out = RESULTS / f"rag__{args.model.replace('/', '_')}.jsonl"
    done = set()
    if out.exists():
        done = {(r["fact_id"], r["cond"]) for r in map(json.loads, open(out, encoding="utf-8"))}
    todo = [(keep[f], r, d) for f in (t["fact_id"] for t in tasks) for r in sets[f] for d in DATES
            if (f, f"{r['retriever']}|{r['ranker']}|{d}") not in done]
    print(f"{len(keep)} tasks, {len(todo)} prompts to run")
    if not todo:
        return
    reader = make_reader("hf", args.model, threads=args.threads)
    with open(out, "a", encoding="utf-8") as fh:
        for task, r, d in tqdm(todo):
            system, user = render(task, [corpus[c] for c in r["chunks"]], d)
            res = reader.answer(system, user, task)
            fh.write(json.dumps({"fact_id": task["fact_id"],
                                 "cond": f"{r['retriever']}|{r['ranker']}|{d}",
                                 "retriever": r["retriever"], "ranker": r["ranker"], "dates": d,
                                 "has_new": r["has_new"], "has_old": r["has_old"],
                                 "first": r["first"], **res}) + "\n")
            fh.flush()


def cmd_report(args):
    df = pd.read_json(args.path, lines=True)
    df["is_new"] = (df["pick"] == "new").astype(float)
    df["both"] = df.has_new & df.has_old
    pd.set_option("display.width", 160)
    print(f"{df.fact_id.nunique()} facts\n")
    print("p_new by retriever, ranker and date stamps:")
    print(df.pivot_table(index=["retriever", "ranker"], columns="dates", values="is_new",
                         aggfunc="mean").round(3), "\n")
    print("retrieved-set composition (share of questions):")
    print(df[df.dates == "none"].groupby(["retriever", "ranker"])[["has_new", "has_old", "both"]]
          .mean().round(3), "\n")
    print("fix minus raw, p_new, 95% bootstrap CI over facts (true dates):")
    out = {}
    for rt in RETRIEVERS:
        cell = lambda how: df[(df.retriever == rt) & (df.ranker == how) & (df.dates == "true")] \
            .groupby("fact_id")["is_new"].mean()
        for how in RANKERS[1:]:
            out[f"{rt}: {how}"] = contrast(cell(how), cell("raw"))
    print(pd.DataFrame(out).T.round(3), "\n")
    print("when both holders are retrieved (raw ranker), p_new by which comes first:")
    b = df[(df.ranker == "raw") & df.both]
    print(b.pivot_table(index="first", columns="dates", values="is_new",
                        aggfunc=["mean", "size"]).round(3))
    print("\nrecent changes (2025 or later) vs older, p_new with true dates:")
    tasks = {t["fact_id"]: t["change_date"] for t in map(json.loads, open(TASKS_FILE, encoding="utf-8"))}
    df["recent"] = df.fact_id.map(tasks) >= "2025-01-01"
    print(df[df.dates == "true"].pivot_table(index=["retriever", "ranker"], columns="recent",
                                             values="is_new", aggfunc="mean").round(3))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("retrieve")
    r.add_argument("--threads", type=int, default=4)
    r.set_defaults(fn=cmd_retrieve)
    r = sub.add_parser("run")
    r.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    r.add_argument("--limit", type=int)
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--threads", type=int, default=6)
    r.set_defaults(fn=cmd_run)
    r = sub.add_parser("report")
    r.add_argument("path")
    r.set_defaults(fn=cmd_report)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
