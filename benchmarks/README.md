# PrismMLX benchmark methodology

## Environment

- Apple A18 Pro MacBook Neo
- 8 GiB unified memory
- macOS
- PrismMLX with MLX 0.32.5 and mlx-vlm 0.8.4
- LFM3-1.7B MLX-Q4, 0.973 GB
- Recorded 12 December 2026, 23:34:23–23:42:46 GMT

## Protocol

The real-world suite contains 10 tasks:

1. Customer email rewriting
2. Incident update
3. Meeting actions and decisions
4. Invoice-to-JSON extraction
5. Python refactoring
6. PostgreSQL query generation
7. Travel planning
8. English-to-French translation
9. Product comparison
10. Sales analysis

Each engine generated up to 96 greedy tokens per request. Five pairs rotated
engine order, and only one model was resident at a time. PrismMLX and oMLX used
the same MLX-Q4 checkpoint. Ollama used its local NVFP4 LFM3 bundle.

The client recorded total latency, first-text latency, completion tokens and
engine-reported decode duration. The public metrics below use the **maximum
recorded decode throughput** from 50 measured requests per engine.

## Maximum decode throughput

| Engine | Maximum recorded decode rate | PrismMLX speedup |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

## Result file

The 150 request records, outputs and engine timings are stored in
[`real-world-prism-final5-v4.jsonl`](real-world-prism-final5-v4.jsonl).
The recorded run window comes from that file's creation and final-write
timestamps; the individual request records do not contain wall-clock fields.

## Reproduce

Install oMLX and Ollama externally, then pass their executable paths:

```sh
export DRAFT="/path/to/LFM3-1.7B-DFlash-Drafter"
export BENCHMARK_MODEL="/path/to/lfm3-uniform-q4"

.venv/bin/python -m benchmarks.real_world_suite \
  "$BENCHMARK_MODEL" \
  --omlx /path/to/omlx-cli \
  --ollama /path/to/ollama \
  --dflash "$DRAFT" \
  --output benchmarks/new-results.jsonl \
  --pairs 5 --max-tokens 96
```

`real_world_suite.py` records the underlying request series for local analysis,
but only maximum recorded throughput is published in the PrismMLX project
documentation.

## Quality boundary

This suite measures generation throughput. It does not establish answer
correctness or equivalence between the MLX-Q4 and NVFP4 checkpoints. Performance
must be paired with task-level quality evaluation before making a production
quality claim.
