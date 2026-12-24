"""Rescore the saved answers without facts an audit found to be wrong.

    python -m stale_rag.audit          # -> results/audit_clean.md

data/audit_exclusions.csv lists, among the 150 facts that all three readers answered:
  wrong_person   a passage names someone else with the same surname (or one-word alias)
  outdated       Wikidata's "current" holder had already been replaced when the data was built
Only those 150 facts were checked by hand. "Full names only" is a mechanical filter that can
also be applied to the larger samples: both passages must have matched on a full name.
Needs no model. Added 2026-12-23, after the results were known.
"""
import json

import pandas as pd

from .analyze import MIXED, _cell, contrast, knowledge_split, load, summarise
from .config import DATA, RESULTS, TASKS_FILE

READERS = ["0.5B", "1.5B", "3B"]
FMT = "{:+.0f} ({:+.0f} to {:+.0f})"


def fmt(r):
    return FMT.format(*(100 * r[k] for k in ("diff", "lo", "hi")))


def main():
    bad = pd.read_csv(DATA / "audit_exclusions.csv")
    wrong = set(bad[bad.reason == "wrong_person"].fact_id)
    listed = set(bad.fact_id)
    tasks = [json.loads(l) for l in open(TASKS_FILE, encoding="utf-8")]
    full = {t["fact_id"] for t in tasks if t["old"]["match"] == t["new"]["match"] == "full"}
    hf = {m: load(RESULTS / f"hf__Qwen_Qwen2.5-{m}-Instruct.jsonl") for m in READERS}
    rag = {m: pd.read_json(RESULTS / f"rag__Qwen_Qwen2.5-{m}-Instruct.jsonl", lines=True) for m in READERS}
    shared, conds = set(hf["3B"].fact_id), set(hf["3B"].cond)
    s300 = set(hf["1.5B"].fact_id)
    filters = {"all facts": lambda f: True, "without wrong-person facts": lambda f: f not in wrong,
               "without any listed fact": lambda f: f not in listed,
               "full names only": lambda f: f in full and f not in wrong}
    rows, ret = [], []
    for m in READERS:
        for sample, ids in (("150", shared), ("300", s300)):
            if sample == "300" and m == "3B":
                continue
            for name, ok in filters.items():
                keep = {f for f in ids if ok(f)}
                d, _ = summarise(hf[m][hf[m].fact_id.isin(keep) & hf[m].cond.isin(conds)])
                k = knowledge_split(d)
                c = lambda **w: _cell(d, **w)
                plain = dict(context=MIXED, instruct="plain")
                rows.append({
                    "reader": m, "sample": sample, "facts kept": f"{name} ({len(keep)})",
                    "known": int(k.known_facts.iloc[0]),
                    "stale only, % current": round(100 * c(context="old").mean(), 1),
                    "current only, % current": round(100 * c(context="new").mean(), 1),
                    "known effect, stale only": fmt(k.iloc[0]), "known effect, both": fmt(k.iloc[1]),
                    "order effect": fmt(contrast(c(context="new_old", dates="none", instruct="plain"),
                                                 c(context="old_new", dates="none", instruct="plain"))),
                    "date effect": fmt(contrast(c(dates="true", **plain), c(dates="swapped", **plain))),
                    "instruction effect": fmt(contrast(c(context=MIXED, dates="true", instruct="recency"),
                                                       c(context=MIXED, dates="true", instruct="plain")))})
        r = rag[m].assign(is_new=(rag[m].pick == "new").astype(float))
        for name, ok in filters.items():
            x = r[r.fact_id.isin({f for f in shared if ok(f)})]
            for rt in ("bm25", "dense"):
                cell = lambda how, dates="true": x[(x.retriever == rt) & (x.ranker == how) & (x.dates == dates)
                                                   ].groupby("fact_id").is_new.mean()
                ret.append({"reader": m, "retriever": rt, "facts kept": name,
                            **{how: fmt(contrast(cell(how), cell("raw"))) for how in ("newest_first", "decay", "latest")},
                            **{f"date stamps, {how}": fmt(contrast(cell(how), cell(how, "none")))
                               for how in ("raw", "latest")}})
    text = "\n".join(["# Rescoring without the facts the audit flagged", "",
                      "Differences are percentage points in the share naming the current holder, with 95% "
                      "bootstrap intervals over facts.", "", "## Controlled passages", "",
                      pd.DataFrame(rows).to_markdown(index=False), "", "## Retrieval, 150 facts, true date stamps", "",
                      pd.DataFrame(ret).to_markdown(index=False), ""])
    (RESULTS / "audit_clean.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
