# Data

This repository does not carry its HTTP cache. The built data is tracked: `data/facts.jsonl`, `data/tasks.jsonl`, `data/retrieved.jsonl` and `data/audit_exclusions.csv`. The chunked corpus (`data/corpus.jsonl`, 84 MB, and its embeddings, 244 MB) is not; `python -m stale_rag.corpus` builds a new one from today's articles. The files listed below were present locally when the results in the README were produced, and were deleted on 2026-10-12 to reclaim **510.96 MB** of disk. Every one of them is a download from a public upstream source, so nothing unique was lost.

This file exists so that a re-download can be *checked* rather than assumed to match. It records the exact inventory, not just the source.

Upstream sources: [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) (CC0) and [English Wikipedia](https://en.wikipedia.org/wiki/Wikipedia:Copyrights) (text under CC BY-SA 4.0). The passages in `data/tasks.jsonl` are Wikipedia text; each row carries its article title and revision id.

## What was removed

510.96 MB in 1 file.

| Path | Size | Files |
|---|---|---|
| `data/http_cache` | 510.96 MB | 1 |

## Restoring it

An HTTP response cache of Wikidata queries and Wikipedia revision history. `run_all.sh` refills it. Expect drift: both sources are live, so a refilled cache will not match the fingerprint below, and `data/facts.jsonl` and `data/tasks.jsonl` are tracked precisely because of that.

## Inventory

`data_manifest.csv` carries every file with its exact byte length and a fingerprint. Files of 32 MiB or less have a full `sha256`. Larger files have `headtail256`: a sha256 over the first mebibyte, the last mebibyte and the exact byte length, which catches a truncated or altered download without rereading gigabytes.

| File | Size | Fingerprint |
|---|---|---|
| `data/http_cache/cache.sqlite` | 510.96 MB | `headtail256:82271b452883a1aae53674ed4bb553468e2894284cb75eab9459e851e888bc83` |

A source that is live rather than a fixed release will not reproduce these fingerprints. Where that applies it is said above.

