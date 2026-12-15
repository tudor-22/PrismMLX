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

## Conversation serving updates

Later serving changes are kept separate from the recorded maximum above:

- Apple A18 Pro serving enables compiled convolution blocks and fused
  short-attention projections by default.
- Ordinary prose remains on the pipelined target decoder. Lookup verification
  starts adaptively after a repeated continuation is detected, avoiding
  speculative overhead on unrelated chat.
- Implementation, arithmetic/reasoning, data comparison and predictable
  structured-output prompts can route through DFlash.
- DFlash context and attention projections are quantized to 8-bit affine
  storage when loaded, while its MLP projections use 4-bit storage. This
  reduces the draft pass cost while the unchanged target verifies every
  proposal.
- The fused greedy vocabulary readout avoids materializing full vocabulary
  logits during speculative verification.
- Multi-turn chat retains one exact-prefix target cache in memory and prefills
  only the new suffix. This improves time-to-first-token rather than the
  decode-only metric, and the cache is discarded on cancellation or mismatch.

These changes improve selected interactive paths without changing the retained
50-request benchmark records or the 199.43 tokens/s historical maximum.

## Qwen3.5-0.8B on Apple A18 Pro

Measured on 15 December 2026 on the same Apple A18 Pro with MLX 0.32.5 and
eight GiB unified memory. Five raw text prompts were generated greedily to 64
tokens after warm-up. Each engine served three cold-started HTTP runs in rotated
order, for 15 measured requests per engine:

| Runtime | Decode tokens/s | Wall time | Mean TTFT |
|---|---:|---:|---:|
| PrismMLX Q4 target-only | 97.74 | 0.680 s | 0.032 s |
| PrismMLX Q4 + two-token native MTP | **116.65** | **0.573 s** | **0.031 s** |
| Ollama `qwen3.5:0.8b` MXFP8 | 43.96 | 1.560 s | 0.123 s |

PrismMLX used the public mlx-community 4-bit target and the official MTP head
from `guru87/Qwen3.5-0.8B-MTP`. Ollama used its 852.88M-parameter MXFP8 MLX
runner build, so the two checkpoints are not byte-identical quantizations.

The two-token block verifies one MTP proposal and one bonus token. In a sweep
of fixed prompt-length runs, two-token blocks were faster than three-, four- and
five-token blocks: longer drafts spent more work on proposals that were not
accepted. The previous three-token profile reached 108.45 tokens/s in its own
run; the current two-token default reached 116.65 tokens/s here.

MTP increased decode throughput by 19.4% and reduced total response time by
15.7% versus the already optimized PrismMLX target. PrismMLX MTP was 2.65×
faster than Ollama in decode rate and 2.72× faster in wall time. Speculative
execution changes floating-point accumulation order, so the fused path can
change near-tied tokens on some prompts; it should not be described as
bit-identical to target-only decoding on every prompt.
