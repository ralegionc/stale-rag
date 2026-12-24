#!/usr/bin/env bash
# Round 2: real retrieval + date-aware rankers, and the 3B model.
# Resumable: rerun after an interruption and finished rows are skipped.
set -e
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8   # set HF_HUB_OFFLINE=1 yourself once the models are cached
# The corpus is too large to track. A rebuilt one comes from today's Wikipedia, so its chunks no
# longer match the tracked data/retrieved.jsonl and retrieval has to run again.
[ -f data/corpus.jsonl ] || { python -u -m stale_rag.corpus; python -u -m stale_rag.rag retrieve; }
[ -f data/retrieved.jsonl ] || python -u -m stale_rag.rag retrieve
python -u -m stale_rag.rag run --model Qwen/Qwen2.5-0.5B-Instruct --limit 300
python -u -m stale_rag.rag run --model Qwen/Qwen2.5-1.5B-Instruct --limit 300
# On the author's machine the 3B model is cached on D:. Elsewhere the default cache is used.
if [ -d "D:/hf-cache" ]; then export HF_HUB_CACHE="${HF_HUB_CACHE:-D:/hf-cache}"; fi
python -u -m stale_rag.run --reader hf --model Qwen/Qwen2.5-3B-Instruct --limit 150 --core --threads 8
python -u -m stale_rag.rag run --model Qwen/Qwen2.5-3B-Instruct --limit 150 --threads 8
echo "ALL DONE"
