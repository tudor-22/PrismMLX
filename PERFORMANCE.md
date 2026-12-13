# PrismMLX performance

## Test device

- Apple A18 Pro
- 8 GiB unified memory
- MLX 0.32.5
- mlx-vlm 0.8.4
- LFM3-1.7B MLX-Q4
- Recorded 12 December 2026, 23:34:23–23:42:46 GMT

## Maximum recorded decode throughput

| Engine | Maximum recorded decode rate | PrismMLX speedup |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

These are maximum recorded decode rates from the PrismMLX real-world 10-task
suite.

## Workloads

The suite covers customer communication, incident response, meeting actions,
JSON extraction, code refactoring, SQL, travel planning, translation, product
selection and numerical analysis. Each request generated up to 96 greedy
tokens. Five rotated engine-order pairs contributed 50 measured requests per
engine.

## Operating profile

PrismMLX selects a decoding path per request:

- A four-token minimum lookup proposer for repeated continuations.
- Up to 12-token lookup blocks for repeated professional-writing and analysis
  workloads.
- Seven-token lookup blocks for refactoring, translation and strict JSON.
- Neural DFlash only for explicit implementation prompts.
- Exact target verification before tokens are committed.
- Direct target decoding when a speculative mode is unlikely to pay back.

The retained configuration also uses fused feed-forward projections, compiled
LFM3 convolution blocks, cached rotary positions and optional wired weights.

## Measurement scope

The published metric is the maximum engine-reported single-request decode rate.
It excludes model loading, prompt prefill and HTTP overhead. PrismMLX and oMLX
used the same 0.973 GB MLX-Q4 model. Ollama used a 1.68 GB NVFP4 bundle of the
same model family, so its result is not byte-for-byte identical quantization.

The benchmark measures speed, not answer correctness. Full request records are
available in
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).
