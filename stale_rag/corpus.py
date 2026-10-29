"""Build a mixed-revision retrieval corpus.

For every task, both the stale revision (before the change) and today's
revision of the subject's article are cut into chunks of up to three
sentences. All chunks from all subjects go into one index, so a question about
Montana competes against every other article and against Montana's own stale
version, as it would in a real index that keeps old copies.

Run after passages.py. Fetches ~760 requests at 1 per second; to skip the
on-disk cache:

    STALE_RAG_NO_CACHE=1 python -m stale_rag.corpus
"""
import json

from tqdm import tqdm

from .config import DATA, TASKS_FILE
from .passages import current_revisions, mentions, name_patterns, revision_at, sentences

CORPUS_FILE = DATA / "corpus.jsonl"
CHUNK_SENTS = 3
MIN_CHARS = 60


def chunk(paras, size=CHUNK_SENTS):
    out = []
    for para in paras:
        sents = sentences(para)
        for i in range(0, len(sents), size):
            text = " ".join(sents[i:i + size])
            if len(text) >= MIN_CHARS:
                out.append(text)
    return out


def main():
    tasks = [json.loads(l) for l in open(TASKS_FILE, encoding="utf-8")]
    current = current_revisions([t["article"] for t in tasks])

    seen = set()
    n = 0
    with open(CORPUS_FILE, "w", encoding="utf-8") as fh:
        for t in tqdm(tasks, desc="corpus"):
            old_pats = name_patterns(t["old"]["aliases"])
            new_pats = name_patterns(t["new"]["aliases"])
            revs = {"old": revision_at(t["article"], t["snapshot"]),
                    "new": current.get(t["article"])}
            for which, rev in revs.items():
                if not rev or not rev[0]:
                    continue
                revid, rev_date, paras = rev
                if revid in seen:  # the same article can serve two facts
                    continue
                seen.add(revid)
                for i, text in enumerate(chunk(paras)):
                    fh.write(json.dumps({
                        "chunk_id": f"{revid}_{i}", "article": t["article"], "revid": revid,
                        "rev_date": rev_date, "version": which, "fact_id": t["fact_id"],
                        "names_old": bool(mentions(text, old_pats)),
                        "names_new": bool(mentions(text, new_pats)),
                        "text": text}, ensure_ascii=False) + "\n")
                    n += 1
    print(f"wrote {n} chunks from {len(seen)} revisions to {CORPUS_FILE}")


if __name__ == "__main__":
    main()
