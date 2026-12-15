<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)"
            srcset="assets/brand/PrismMLX-wordmark-white-transparent.png">
    <img alt="PrismMLX"
         src="assets/brand/PrismMLX-wordmark-black-transparent.png"
         width="620">
  </picture>
</p>

<p align="center">
  <strong>High-throughput MLX inference engine.</strong><br>
  Precision-tuned for Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Tested on MacBook Neo · Apple A18 Pro · 8 GiB unified memory</strong><br>
  M5 Ultra development is coming soon.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Serving options</a> ·
  <a href="#models">Models</a> ·
  <a href="#performance">Performance</a> ·
  <a href="#design">Design</a> ·
  <a href="#documentation">Documentation</a>
</p>

<p align="center">
  <b>English</b> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.uk.md">Українська</a> ·
  <a href="README.pl.md">Polski</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.ar.md">العربية</a> ·
  <a href="README.hi.md">हिन्दी</a> ·
  <a href="README.bn.md">বাংলা</a> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.he.md">עברית</a>
</p>

> **New:** PrismMLX now includes a built-in WebUI for direct chat with the model
> you serve. Run `prism-mlx serve`, then open
> <http://127.0.0.1:9134> for streamed replies, a Thinking on/off control and
> tokens-per-second stats beneath each response.

PrismMLX is an MLX inference engine for supported local text models. It combines
ordinary target decoding with workload-aware lookup speculation, optional DFlash
speculation and exact target verification. It also provides an OpenAI-compatible
chat and completion server with a focused `prism-mlx serve` command.

## Highlights

### Maximum recorded decode throughput

| Engine | Maximum recorded | PrismMLX speedup |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

Measured during the real-world 10-task run on 12 December 2026 from 23:34:23
to 23:42:46 GMT on an 8 GiB Apple A18 Pro.

### Runtime

- Exact target-token verification wherever speculation is enabled.
- Versioned MLX model bundles with checksums, tensor layouts and aliases.
- OpenAI-compatible chat, completion and model-list endpoints.

<a id="install"></a>
## Install

### One-line installer

Install the PrismMLX inference engine, Python 3.12 and its runtime
dependencies:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

The installer creates `~/.prismmlx`, links `prism-mlx` into `~/.local/bin`, and
adds that directory to your shell startup file. Open a new terminal and use the
`prism-mlx` command.

### Manual development install

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX currently requires macOS on Apple silicon and Python 3.12.

### Optimized models

Select a model to expand its recommended serving command.

<details>
<summary><b>Qwen3.5 0.8B — native MTP drafter</b></summary>

On Apple A18 Pro, PrismMLX serves the 4-bit Qwen3.5-0.8B checkpoint with fused
Qwen MLP projections and a hidden-only quantized greedy readout:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

The mlx-community checkpoint does not embed MTP tensors. On A18 Pro, PrismMLX
automatically fetches the pinned 39 MiB official head from
`guru87/Qwen3.5-0.8B-MTP` and uses mlx-vlm's shared-KV MTP loop with two-token
verification blocks (one proposal plus one bonus token). Blocks longer than
that cost more drafter work than they recover on varied replies. Provide
`--qwen-mtp-model` for a local or different Hub head, or use `--no-qwen-mtp`
to force target-only decoding.

</details>

<details>
<summary><b>LFM3 1.7B — DFlash drafter and optimized A18 profile</b></summary>

On Apple A18 Pro, this profile enables compiled convolutions, fused attention,
adaptive lookup speculation, selective DFlash drafting, cached rotary
positions and wired weights. The pinned DFlash drafter downloads automatically:

```sh
prism-mlx serve tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  --draft-model Lottolabs/LFM3-1.7B-DFlash-Drafter \
  --draft-revision 12fd1c5b851d49b0b474ca60d52e79d8db912fff \
  --host 127.0.0.1 \
  --port 8000 \
  --served-model-name prismmlx/lfm3 \
  --max-model-len 4096 \
  --compile-conv \
  --optimized-attention \
  --table-rope \
  --upstream-long \
  --api-key local
```

</details>

<a id="quick-start"></a>
## Quick start

Serve any compatible LFM3 MLX checkpoint from Hugging Face or a local
directory. This example serves the PrismMLX-published 4-bit checkpoint used for
the performance measurements below:

```sh
prism-mlx serve tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  --draft-model Lottolabs/LFM3-1.7B-DFlash-Drafter \
  --draft-revision 12fd1c5b851d49b0b474ca60d52e79d8db912fff \
  --host 127.0.0.1 \
  --port 8000 \
  --served-model-name prismmlx/lfm3 \
  --max-model-len 4096 \
  --compile-conv \
  --optimized-attention \
  --table-rope \
  --upstream-long \
  --api-key local
```

This is the high-speed configuration used for the speculative-decoding
measurements. When `--draft-model` is a Hugging Face repository ID, PrismMLX
downloads the drafter during startup and loads it alongside the target model.
Subsequent starts reuse the Hugging Face cache. `--draft-model` also accepts a
local drafter directory, and `--draft-revision` pins a Hub branch, tag or
commit independently of the target checkpoint.

For interactive chat, ordinary conversation stays on the pipelined target
decoder and adapts into lookup verification only after a repeated continuation
appears. Implementation, arithmetic/reasoning, data comparison and predictable
structured-output prompts can use the DFlash drafter. Its context and attention
weights are converted to 8-bit affine storage at load time, its MLP projections
use 4-bit storage, and the target model uses a fused greedy vocabulary readout during
speculative verification.
These changes favor interactive latency and do not change the
published benchmark configuration retroactively.

Multi-turn chat also retains one live target-cache slot in memory. When the
next rendered conversation starts with the cached token sequence, PrismMLX
prefills only the new suffix and reports the reuse through `cached_tokens` and
`new_prefill_tokens`. This reduces time-to-first-token in established
conversations; it is not persisted across server restarts.

Serving also starts PrismMLX Chat at <http://127.0.0.1:9134>. The bundled
interface automatically uses the served model, streams replies, includes a
Thinking on/off control for checkpoints whose chat template supports
`enable_thinking`, and shows decode speed beneath every assistant response.
The interface binds only to the local machine and proxies through the model
server's API key. Use `--no-webui` to disable it.

Startup reports progress as each stage completes:

```text
INFO 12-13 11:51:43 [api_server.py] PrismMLX API server version 0.1.0
INFO 12-13 11:51:43 [platform.py] Runtime: Python 3.12, MLX 0.32.5, mlx-vlm 0.8.4, arm64
INFO 12-13 11:51:43 [cli_args.py] Launch configuration: {"model": "tudor-iustin22/LFM3-1.7B-PrismMLX", "port": 8000, ...}
INFO 12-13 11:51:43 [hub.py] Resolved model: tudor-iustin22/LFM3-1.7B-PrismMLX@4ac130b...
INFO 12-13 11:51:43 [hub.py] Resolved drafter: Lottolabs/LFM3-1.7B-DFlash-Drafter@12fd1c5...
INFO 12-13 11:51:43 [weight_utils.py] Using model weights format ['*.safetensors'] (13 shards, 928.0 MiB)
INFO 12-13 11:51:44 [config.py] Model configuration: type=lfm3, max_model_len=4096, layers=24, hidden_size=2048
INFO 12-13 11:51:44 [loader.py] Model loading and initialization took 1.86 seconds
INFO 12-13 11:51:44 [memory.py] Model memory: 932.0 MiB resident, 961.7 MiB MLX peak
INFO 12-13 11:51:44 [engine.py] Optimization: 24 layers use fused feed-forward projections
INFO 12-13 11:51:44 [engine.py] Optimization: exact speculative lookup and DFlash enabled
INFO 12-13 11:51:44 [webui.py] Web interface: http://127.0.0.1:9134 (model: prismmlx/lfm3)
INFO 12-13 11:51:44 [router.py] Route: POST /v1/chat/completions
INFO 12-13 11:51:44 [router.py] Route: POST /v1/completions
INFO 12-13 11:51:44 [server.py] Application startup complete
INFO 12-13 11:51:44 [server.py] Running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Model loading includes an in-terminal progress bar:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

While serving, PrismMLX reports active request state and measured engine
throughput every 10 seconds:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Set `PRISMMLX_LOG_INTERVAL` to change the interval in seconds.

The current server runs one worker and one sequence at a time:
`--max-num-seqs 1`. Its serving interface is intentionally focused and exposes
only options implemented by the PrismMLX runtime.

<a id="use-the-api"></a>
## Use the API

The request `model` value must exactly match the server's
`--served-model-name`. With the quickstart above, use `prismmlx/lfm3`. If the
server returns `unknown model`, compare these two strings first.

List the served model:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Create an instruction-following chat completion:

```sh
curl http://127.0.0.1:8000/v1/chat/completions \
  -H "Authorization: Bearer local" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "prismmlx/lfm3",
    "messages": [
      {
        "role": "user",
        "content": "Write a short product update."
      }
    ],
    "max_tokens": 128,
    "temperature": 0,
    "stream": false
  }'
```

For streaming, set `"stream": true` and consume the server-sent events. The
stream ends with `data: [DONE]` and closes the connection:

```sh
curl -N http://127.0.0.1:8000/v1/chat/completions \
  -H "Authorization: Bearer local" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "prismmlx/lfm3",
    "messages": [{"role": "user", "content": "Explain Python decorators."}],
    "max_tokens": 128,
    "temperature": 0,
    "stream": true
  }'
```

The same chat endpoint works with an OpenAI-compatible client:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8000/v1",
    api_key="local",
)

result = client.chat.completions.create(
    model="prismmlx/lfm3",
    messages=[
        {
            "role": "user",
            "content": "Summarize these meeting notes into decisions and action items.",
        }
    ],
    max_tokens=128,
    temperature=0,
)
print(result.choices[0].message.content)
```

`/v1/completions` remains available for raw text continuation. Use
`/v1/chat/completions` for questions and instruction-following tasks.

Health checks do not require authentication:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Serving options

`prism-mlx serve` exposes the following options:

| Flag | Purpose |
|---|---|
| `model` | Local MLX directory or Hugging Face repository ID |
| `--revision` | Hugging Face branch, tag or commit |
| `--host`, `--port` | Bind address and HTTP port |
| `--api-key` | Bearer or `x-api-key` authentication for `/v1` routes |
| `--served-model-name` | Model identifier returned by `/v1/models` |
| `--max-model-len` | Context limit, capped by the checkpoint configuration |
| `--max-num-seqs` | Request concurrency; currently limited to `1` |
| `--draft-model` | LFM3 DFlash drafter: local directory or Hugging Face repository ID |
| `--draft-revision` | Hugging Face branch, tag or commit for `--draft-model` |
| `--no-speculation` | Disable lookup and DFlash speculation |
| `--prefill-chunk` | Prompt tokens processed per prefill chunk |
| `--pipeline` / `--no-pipeline` | Enable or disable one-token host pipelining |
| `--compile-conv` | Compile LFM3 convolution blocks |
| `--optimized-attention` | Fuse supported short attention projections |
| `--upstream-long` | Use upstream generation for long LFM3 prompts |
| `--qwen-mtp` / `--no-qwen-mtp` | Enable or disable native Qwen3.5 MTP (auto on A18 Pro) |
| `--qwen-mtp-model` | Local MTP head directory or Hugging Face repository ID |
| `--table-rope` / `--no-table-rope` | Cache common LFM3 rotary positions |
| `--wire-weights` / `--no-wire-weights` | Keep resident weights wired |
| `--stream-interval` | Tokens grouped into each streamed chunk |
| `--no-webui` | Do not start the local chat interface |

An API key is required when binding to a non-loopback address.
On an Apple A18 Pro, `--compile-conv` and `--optimized-attention` are enabled
by default. Use their `--no-...` forms to override the hardware profile.
Set `PRISMMLX_WEB_PORT` to override the web interface's default port when
`9134` is already in use.

The CLI also exposes raw generation:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Models

| Model family | Text generation | Lookup speculation | Neural DFlash | Specialized verification |
|---|---:|---:|---:|---:|
| LFM3 MLX text | Yes | Yes | Yes | LFM3 convolution and rotary paths |
| LFM3 Omni | Text path | Not benchmarked | No | Fused text components |
| Qwen3.5 dense text | Yes | Not wired | No | Adaptive exact MTP verifier |
| Qwen4 dense / MoE text | Yes | No | No | Generic target decoding |
| Gemma4 text | Yes | No | No | Upstream generation path |

Model support still depends on the installed `mlx-vlm` adapters and the
checkpoint’s tensor layout. PrismMLX validates its own versioned bundles before
loading them:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Performance

All results below use an **Apple A18 Pro, 8 GiB unified memory**, 96-token
maximum generations and five rotated engine-order pairs. These are maximum
observed decode rates from 50 measured requests per engine. The retained run
started on 12 December 2026 at 23:34:23 GMT and finished at 23:42:46 GMT.

### Decode throughput

| Engine | Maximum recorded decode rate | PrismMLX speedup |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

The benchmark measures decode rate, not answer correctness. PrismMLX and oMLX
use the same 0.973 GB LFM3 MLX-Q4 bundle. Ollama uses a 1.68 GB NVFP4 LFM3
bundle, so that is a same-model-family comparison rather than byte-identical
quantization. Full requests and outputs are in
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Design

PrismMLX routes each request rather than applying one decoding mode globally:

1. Load and validate the local model bundle.
2. Apply supported fusion and compilation passes.
3. Prefill the prompt and choose target-only, lookup or DFlash decoding.
4. Verify speculative tokens with the target model.
5. Stream committed tokens through the OpenAI-compatible interface.

The current runtime is deliberately single-request: continuous batching,
multi-client scheduling and persisted prefix-cache reuse are not implemented.
Those workloads should be benchmarked separately rather than inferred from the
single-stream results above.

<a id="documentation"></a>
## Documentation

- [Architecture](ARCHITECTURE.md)
- [Performance methodology](PERFORMANCE.md)
- [Benchmark suite and raw results](benchmarks/README.md)
- [Quantization and bundle validation](quantization/README.md)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Apache-2.0 license](LICENSE)

## Brand assets

- [Black wordmark](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [White wordmark](assets/brand/PrismMLX-wordmark-white-transparent.png)
