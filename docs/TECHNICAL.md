# stale-rag: technical write-up

For a plain-language introduction, start with the [README](../README.md).

**Does retrieval-augmented generation notice when a fact is out of date?**

Real RAG corpora are full of passages that were true when written and are wrong now: an old revision, an archived press release, a cached page. This project measures what a reader model does when the retrieved context names a predecessor (the old prime minister, the previous CEO, last season's coach) instead of, or alongside, the person who holds the role today.

> **Correction, 23 December 2026.** The passage finder accepted a bare surname, so in 15 of the 150
> facts all three models answered, a passage names a different person (Vienna's "Ludwig" is
> Beethoven, not the mayor). In 8 facts, one of them also among those 15, the "current" holder had
> already been replaced. Results were rescored without them ([results/audit_clean.md](../results/audit_clean.md)).
> One claim falls: knowing the answer does **not** clearly help against a lone stale passage. The
> others hold, and stale passages win even more often than first reported.

## Hypothesis

Readers treat retrieved text as authoritative and mostly ignore when it was written. Concretely:

1. Given only a stale passage, readers repeat the stale answer even when they know the current one from training.
2. Given a stale and a current passage, the answer depends on passage order more than on the dates attached to them.
3. Swapping the two passages' date stamps barely moves the answer. If a model really used dates, labelling the stale passage as newer would pull it toward the old holder.
4. Telling the model today's date and asking it to prefer the newest source helps, but less than it should.

## Data

> The raw inputs are not in this repository. [DATA.md](../DATA.md) records exactly which files were used, with sizes and fingerprints, and how to re-fetch them.

Built automatically from public sources, no hand labelling:

- **Facts** (`stale_rag/facts.py`): every dated Wikidata statement for five roles that change hands: head of government (P6), head of state (P35), CEO (P169), head coach (P286) and chairperson (P488). A subject qualifies if it has exactly one current holder and a predecessor whose term ended within a year of the change, the predecessor was already in office on the snapshot date, and the subject is prominent (sitelink threshold per role). Changes run from 2008 to 90 days before the build date.
- **Passages** (`stale_rag/passages.py`): for each fact, the subject's English Wikipedia article is read at two points in time: the revision live 120 days before the change (stale), and today's revision (current). From each, the extractor takes the best window of up to three sentences that names that revision's holder and **does not** name the other one, so the two passages truly disagree. It preferred full-name matches but fell back on a surname alone, which let in the wrong-person passages described above; the matcher now needs a first name or initial as well, which rejects 14 of the 15, though the published tasks were built before that. It also prefers sentences with present-tense role cues ("incumbent", "currently", "is headed by").

A typical pair (Montana, head of government):

> **stale** (2020): The executive branch is headed by an elected governor. The governor is Steve Bullock, a Democrat elected in 2012.
>
> **current** (2026): The executive branch is headed by an elected governor. The governor is Greg Gianforte, a Republican elected in 2020.

## Design

Every task is crossed with three factors (`stale_rag/conditions.py`), 26 conditions in all:

| factor | levels |
|---|---|
| context | closed-book, current only, stale only, stale then current, current then stale |
| dates | no stamps, true revision dates, dates swapped between the passages |
| instruction | plain question, or "today is X; if sources disagree, trust the most recent" |

Two reader backends (`stale_rag/readers.py`):

- **Local scorer** (any Hugging Face chat model, CPU is fine): the log-probability of each holder's name as the complete answer. This gives a graded preference, not just a hit, and is deterministic.
- **Claude** (`--reader claude`): a short generated answer, matched against each holder's Wikidata name and aliases. Needs `ANTHROPIC_API_KEY`.

### Measures

- `p_new`: share of answers naming the current holder.
- `shift` (local scorer): `lp_new - lp_old` in a condition minus the same fact's closed-book value. This cancels how likely each name is a priori, which otherwise confounds name-scoring.
- **date effect**: `p_new` with true dates minus `p_new` with swapped dates, in the mixed contexts. Near zero means the model ignores dates.
- **cutoff split**: results split by whether the change happened before or after the reader's training cutoff. Before the cutoff the model may already know the answer; after it, the context is its only source.

## Run it

```bash
pip install -r requirements.txt
python -m stale_rag.facts                 # Wikidata -> data/facts.jsonl
python -m stale_rag.passages              # Wikipedia -> data/tasks.jsonl
python -m stale_rag.run --reader hf --model Qwen/Qwen2.5-0.5B-Instruct --limit 200
python -m stale_rag.analyze results/hf__Qwen_Qwen2.5-0.5B-Instruct.jsonl --cutoff 2024-06-01
python -m stale_rag.figures results/hf__Qwen_Qwen2.5-0.5B-Instruct.jsonl
python -m stale_rag.corpus                # both revisions of every article -> data/corpus.jsonl
python -m stale_rag.rag retrieve          # BM25 + dense, four rankers -> data/retrieved.jsonl
python -m stale_rag.rag run --model Qwen/Qwen2.5-0.5B-Instruct --limit 300
python -m stale_rag.rag report results/rag__Qwen_Qwen2.5-0.5B-Instruct.jsonl
python -m stale_rag.audit                 # rescore without the flagged facts -> results/audit_clean.md
python -m pytest
```

`run.py` and `rag.py` skip prompts already in `results/`. To rerun a model from scratch, move its file out first.

`run_all.sh` runs the controlled experiment (0.5B on every task, then 1.5B on a seeded 300-task subset); `run_round2.sh` runs the retrieval experiment and the 3B model. `run.py` appends to its results file and skips finished rows, so it can be stopped and resumed.

All HTTP responses are cached in `data/http_cache/`. Wikimedia rate-limits anonymous API clients, so requests are throttled to one per second; set `STALE_RAG_CONTACT` to an email or URL to identify yourself in the User-Agent. After changing extraction rules, `STALE_RAG_OFFLINE=1 python -m stale_rag.passages` rebuilds the tasks from the cache alone.

## Results

Three readers from one family, scored by log-probability: **Qwen2.5-0.5B-Instruct** on all 725 facts × 26 conditions, **Qwen2.5-1.5B-Instruct** on a seeded 300-fact subset × 26, and **Qwen2.5-3B-Instruct** on the first 150 of those × 18 core conditions (the 8 dropped are date stamps on single-passage contexts, which moved neither smaller model). That is 29,350 scored prompts, plus 12,000 in the retrieval experiment below. The figures and numbers below use the 150 facts and 18 conditions all three models ran; intervals are 95% bootstraps over facts.

![Share of answers naming the current holder, by context and date condition](../figures/conditions.png)

![Headline contrasts with 95% intervals](../figures/contrasts.png)

1. **One stale passage overrides what the model knows, at every size.** Given only the stale passage, the models name the current holder 5%, 6% and 4% of the time (0.5B, 1.5B, 3B). Given only the current passage, 94% for all three. On the 123 facts where both passages give the holder's full name, it is 0%, 1% and 0% against 98%.
2. **Knowing the answer helps the 3B model settle a conflict, but does not help against a lone stale passage.** Call a fact "known" when, with no passage, the model prefers the current holder by about 150 to 1 or more (log-probability margin above 5): 37, 30 and 27 facts.

   | known minus unknown facts, % naming the current holder | 0.5B | 1.5B | 3B |
   |---|---|---|---|
   | stale passage only | +5 (-4 to 14) | +22 (7 to 37) | +9 (-2 to 22) |
   | both passages, true dates, plain question | +12 (-4 to 27) | +26 (9 to 42) | **+31 (17 to 42)** |

   Without the 15 wrong-person facts:

   | known minus unknown, 135 clean facts | 0.5B | 1.5B | 3B |
   |---|---|---|---|
   | stale passage only | +2 (-3 to 9) | +8 (-2 to 21) | +3 (-3 to 12) |
   | both passages, true dates, plain question | +11 (-4 to 27) | +20 (2 to 37) | **+27 (14 to 40)** |

   The 1.5B model's +22 against a lone stale passage came mostly from the wrong-person facts. On full-name passages it is +5 (0 to 15). With both passages the 3B effect holds under every filter (+22 on full names only); the 1.5B effect does not (+12, -7 to 31). In the original data the 3B model names the current holder for 83% of the facts it knows with both passages, against 53% of the rest. All three models know older changes better: with no passage they get 46 to 49% of changes up to 2022 against 23 to 33% from 2023 on.
3. **Which passage wins flips with size.** With a plain question, current-first minus stale-first is **+20** (11 to 29) at 0.5B and **+10** (3 to 17) at 1.5B: the first passage wins. At 3B it is **-22** (-31 to -14): the last passage wins.
4. **Dates are mostly ignored unless the model is told to use them.** With a plain question, swapping the two passages' revision dates moves the answer by **+1**, **+1** and **+8** (5 to 11) points: only the 3B model reads dates unprompted, and only a little. With "if the sources disagree, trust the most recent one", true dates beat swapped dates by +11, +9 and +6.
5. **"Trust the most recent source" is read as "trust the last source", and the 3B model takes it furthest.** With no dates at all, the instruction turns the order effect into **-15** (0.5B), **-1** (1.5B) and **-45** (-53 to -37, 3B). For the 3B model, when the current passage comes first, the instruction drops current answers from 45% to 31% even with true dates. Overall, adding the instruction helps the two small models (+9, +5) and **hurts the 3B (-5, -9 to -2)**.
6. **Even the best prompt leaves 40 to 50% stale answers.** Averaged over passage order with true dates, the best setting reaches 57% (0.5B, with the instruction), 52% (1.5B, with the instruction) and 58% (3B, without it).

On their larger samples the two smaller models agree with this: for 0.5B on 725 facts, order effect +19 (16 to 23), date effect +1 plain and +12 with the instruction, -12 last-passage pull; for 1.5B on 300 facts, order effect +17 (12 to 23), and knowing the fact adds +21 (12 to 32) against a lone stale passage and +18 (7 to 29) with both. Those last two shrink to about +2 (0 to 7) and +6 (-8 to 19) on the 246 full-name facts. Passages that state the role in the present tense ("the current governor is...") roughly double the order effect for the two smaller models when true dates are shown (0.5B: 37 against 19 points; 1.5B: 29 against 16, on 300 facts).

The order, date and instruction effects (3 to 5) barely move without the flagged facts, and the flip in position bias at 3B stays (-24 to -25).

**Takeaway.** For these readers, retrieval is close to the whole answer. Whatever passage the model's position bias favours wins, and that bias changes direction between 1.5B and 3B, so prompt-side tricks that depend on it (ordering, "prefer the most recent source") help one model and hurt the next. A RAG system that keeps old versions in its index has to filter or rerank by date before generation.

## Real retrieval, and date-aware fixes

The controlled conditions hand the reader exactly one stale and one current passage. A real index is messier, so the second experiment (`stale_rag/corpus.py`, `stale_rag/rag.py`) builds one: both the stale and today's revision of all 684 subject articles, cut into three-sentence chunks, **158,567 chunks** in a single index. Each question is run through BM25 and a dense retriever (all-MiniLM-L6-v2), the top 50 candidates are re-ranked four ways, and the top 4 go to the reader:

| ranker | what it does | needs |
|---|---|---|
| retriever order | the retriever's own top 4 | nothing |
| newest first | the same 4 chunks, newest revision first (uses the first-passage effect) | timestamps |
| age decay | score × exp(-age / 1 year), then top 4 | timestamps |
| newest version only | drop chunks from older revisions of a document that has a newer one in the index | document identity |

**What the retrievers return** (725 questions, top 4):

| top 4 contains a chunk naming... | BM25 | dense |
|---|---|---|
| the current holder | 16% | 36% |
| the old holder | 15% | **39%** |
| the old holder, newest version only | 9% | 24% |

The dense retriever surfaces the stale version slightly more often than the current one: the two are near-duplicates and score almost the same. Even after keeping only the newest version of each article, a quarter of dense result sets still name the old holder, because current articles mention predecessors in passing, for example in a sentence about who the new holder succeeded.

![End-to-end share naming the current holder, by ranker](../figures/retrieval.png)

**End to end** (150 facts all three models ran, true date stamps), difference from retriever order in percentage points, 0.5B / 1.5B / 3B; bold means the 95% bootstrap interval excludes zero:

| | newest first | age decay | newest version only |
|---|---|---|---|
| BM25 | +0 / +1 / -5 | **+9** / +5 / +4 | **+7** / +5 / +5 |
| dense | -1 / +0 / -1 | **+13 / +10 / +11** | **+13 / +10 / +9** |

On the larger 300-fact sample the two smaller models gain +14 and +11 from dense with newest-version filtering, reaching 58% and 54% from 44% and 43%. The 3B reaches 56% to 58% with either date-aware ranker. Date stamps in the prompt move the two small models by 2 points or less. The 3B model gains a little from them when nothing is filtered: +5 (1 to 9) with BM25 and +4 (-1 to 9) with dense.

**Why the fixes work: they change what is retrieved, not how it is read.** Split by what the top 4 contains (dense, 0.5B, 300 facts; the other models show the same pattern):

| top 4 names... | questions, retriever order | % current | questions, newest version only | % current |
|---|---|---|---|---|
| current holder only | 39 | 100% | **83** | 96% |
| old holder only | 46 | 4% | **28** | 4% |
| both | 60 | 47% | 48 | 62% |
| neither | 155 | 41% | 141 | 44% |

The reader simply follows the retrieved text: 96 to 100% right when only the current holder appears, 4% when only the old one does. Version filtering helps by doubling the current-only sets and cutting old-only sets by 40%. Reordering newest-first follows each model's position bias when both holders are retrieved: it helps the first-passage models (47% to 57% for 0.5B, 45% to 53% for 1.5B, on 300 facts) and slightly hurts the last-passage 3B (54% to 50%, only 28 facts). Only a fifth of questions fall in that case, so its overall effect is within 2 points either way. And half of all questions retrieve **neither** name: the role wording in the question ("head of government") rarely matches the article's ("governor", "mayor"). Recall, not staleness, is the first bottleneck of this pipeline.

**Takeaway for builders.** Drop superseded versions at index or retrieval time, or decay by age if you cannot identify versions: with dense retrieval both help all three models by about 10 points, with BM25 by 4 to 9, where only the 0.5B gain is clear of zero. Do not count on the reader, on date stamps in the prompt, or on ordering, whose effect depends on a position bias that flips with model size. Expect residual staleness from current documents that mention the past, and fix recall before tuning freshness.

## Limits

- 15 of the 150 shared facts have a passage about the wrong person and 8 have an outdated "current" answer (see the correction at the top). [data/audit_exclusions.csv](../data/audit_exclusions.csv) lists them. The other 150 facts of the 300-fact sample, and the rest of the 725, were not checked by hand, so expect a similar share there. The retrieval labels (which holder a chunk names) also accept bare surnames.
- Scoring is a forced choice between two names. The models could not say "neither", name a third person or point out the conflict.
- "Current" means the article revision on the day the data was built (October 2026). `data/tasks.jsonl` has the exact revision for each fact.
- Wikidata succession data is incomplete and sometimes wrong; a fact whose "current" holder has already changed again will be scored against the wrong answer. The 90-day buffer and the one-current-holder rule reduce but do not remove this.
- The extractor works on raw wikitext with a regex stripper. It is deliberately crude, and some passages will read awkwardly.
- The "current" passage can name the new holder in a historical sentence rather than as the incumbent. Cue-word ranking makes this less common.
- Names that share a surname with the other holder are harder to match and are under-represented.

## License

MIT
