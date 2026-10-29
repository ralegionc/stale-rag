#!/usr/bin/env bash
# Round 2: real retrieval + date-aware rankers, and the 3B model.
# Resumable: rerun after an interruption and finished rows are skipped.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1 PYTHONIOENCODING=utf-8
[ -f data/retrieved.jsonl ] || python -u -m stale_rag.rag retrieve
python -u -m stale_rag.rag run --model Qwen/Qwen2.5-0.5B-Instruct --limit 300
python -u -m stale_rag.rag run --model Qwen/Qwen2.5-1.5B-Instruct --limit 300
# Qwen2.5-3B-Instruct lives on D: (C: is reserved).
export HF_HUB_CACHE="D:/hf-cache"
python -u -m stale_rag.run --reader hf --model Qwen/Qwen2.5-3B-Instruct --limit 150 --core --threads 8
python -u -m stale_rag.rag run --model Qwen/Qwen2.5-3B-Instruct --limit 150 --threads 8
echo "ALL DONE"
