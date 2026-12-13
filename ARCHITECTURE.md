# PrismMLX architecture draft

Build a local text-generation engine for one Apple silicon Mac. Use MLX and mlx-vlm for model loading and tensor execution. Own the request lifecycle, scheduling policy, cache accounting and choice of decoding strategy. The first release should answer one streaming request correctly with a single resident model. Its target-only decoder then serves as the reference for every optimization.

The first target is LiquidAI LFM3-1.7B Q4 on the 8 GiB A18 Pro MacBook Neo, followed by the M1 Max Mac Studio. Use the official model's mlx-vlm path as the initial correctness oracle. The plan below describes the serving architecture. The [hardware, quantization and performance plan](PERFORMANCE.md) takes precedence for implementation order: measure the decoder and validate the weight format before developing the HTTP service.

## Runtime principles

| Concern | Principle | Implementation |
|---|---|---|
| Scheduling | Keep active generations moving while admitting new work, and maintain a token-prefix index for reusable attention state | Keep HTTP independent of the model worker. Start serially, then batch compatible requests and add bounded RAM prefix reuse. |
| Memory planning | Declare model capabilities and measured speculative-work budgets explicitly | Validate model configuration when loading and reserve memory before admitting work. |
| Speculative decoding | Pair compatible draft proposals with target verification and correction after rejection | Keep speculation optional. The target-only path remains available for every supported model. |

The runtime has one scheduler and one MLX executor. One serving loop owns GPU
memory, queues, caches and cancellation so those decisions cannot diverge.

## One request through the engine

1. **Protocol adapter.** A thin HTTP layer accepts a text-only subset of OpenAI chat completions. Apply the checkpoint's chat template once, validate context and output limits, then enqueue token IDs, sampling settings, a request ID and a cancellation signal. The CLI calls the same internal interface.
2. **Scheduler.** A single model worker owns the active requests. At each step the scheduler chooses prompt chunks or decode work within a token and memory budget. Initially it admits one request at a time. Later it groups requests with compatible model, cache layout and strategy. Bound the waiting queue and return a clear busy response when full.
3. **MLX executor.** A loaded model adapter exposes prompt prefill and target forward steps, and declares context, cache type and optional verification capabilities. The worker owns MLX arrays, model state and evaluation order. The protocol layer sees only committed token events and terminal status.
4. **Sequence state.** Each request owns its mutable cache tail, committed token position, sampler state and incremental detokenizer. Shared prefix blocks are immutable and reference-counted. A cache handle records the token position it represents, including whether the latest sampled token still needs to be fed through the model.
5. **Output and cleanup.** Apply EOS, stop and length rules to committed tokens. Buffer partial stop strings and incomplete decoded characters before streaming text. On disconnect, cancel queued work or stop the active request at the next execution boundary. Bound the output queue so a stalled client cannot retain GPU state indefinitely. Completion, error and cancellation release reservations through the same cleanup path.

## How the optimizations compose

**Continuous batching** changes which requests execute in one device step. Chunk a long prompt so existing decodes get service between chunks, and give waiting prompts a bounded opportunity to advance. The scheduler selects work and the executor handles batch layout. Track per-request time to first token and inter-token gaps alongside aggregate throughput so a throughput improvement cannot hide a stalled stream.

**Prefix reuse** changes how much prompt work a request needs. Look up exact token prefixes under a key that includes model revision, weight/adapter identity and cache representation. Restore a matching immutable prefix, then prefill the suffix. Initially share only complete attention-cache blocks. For hybrid or recurrent models, enable reuse only after the adapter can snapshot and restore every required state at the same token boundary. Under pressure evict unreferenced blocks first. If weights, workspace and active state leave insufficient space, queue or reject the request. SSD persistence and multiple resident models are later extensions.

**Speculation** changes how many committed tokens one request gains per target pass. Start with greedy verification on one supported MTP model. The draft proposes a bounded block. The target checks candidate positions against its own next-token decisions. Commit the matching prefix and the target correction at the first mismatch. Discard speculative cache updates beyond the accepted boundary and synchronize the draft before the next step. Cap proposals at the remaining output and context limits, and honor EOS inside the block. Add stochastic decoding only once acceptance and residual correction use the actual proposal and target distributions after sampling transforms. Same-seed token equality is a greedy test; sampled decoding needs distributional checks. Track accepted tokens per verification and wall time per emitted token before enabling adaptive depth.

## Build order and exit criteria

| Stage | Deliverable | Evidence required to move on |
|---|---|---|
| 1. Vertical slice | One pinned checkpoint, target-only greedy generation, CLI and one streaming HTTP route. Include cancellation, a bounded queue and a repeatable benchmark driver. | Compare generated token IDs with direct mlx-lm on fixed tokenized prompts. Exercise EOS, length limit, streaming reconstruction and disconnect followed by another request. Record device, checkpoint, cold load time, prompt length, warm time to first token, decode tokens/s and peak memory. Synchronize MLX execution at timing boundaries. |
| 2. Concurrent serving | Chunked prefill, continuous batching, per-request limits and memory reservations. | Mix a long prompt with short streams. Check sequence isolation, cleanup on cancellation and forward progress. Report latency percentiles and aggregate throughput against stage 1 at the same workload. |
| 3. Prefix reuse | Memory-bounded immutable prefix blocks, private tails and eviction. | Replay two requests sharing a prompt and diverging afterward. Match cold-path greedy outputs on both branches, verify eviction respects active references, and measure repeated-prompt time to first token. |
| 4. Native MTP | One validated model/head pair and a speculative verification path. Start at batch size one. | Exercise full acceptance, first and middle rejection, EOS and cancellation. Compare greedy tokens and next-step state with target-only decoding on the **same** checkpoint. Enable by default only for measured workload/device profiles where end-to-end generation improves. |
| 5. Profile-led specialization | Evaluate a targeted Metal operator, an alternate drafter such as DFlash, or SSD caching according to the measured bottleneck. | For each change, compare against the previous stage at fixed weights, prompt, context, sampling and concurrency. Include the extra memory and startup cost. |

The first implementation task and acceptance criteria are in
[the performance plan](PERFORMANCE.md). The serving stages above follow the
single-stream experiments.
