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

PrismMLX is an MLX inference engine for supported local text models. It combines
ordinary target decoding with workload-aware lookup speculation, optional DFlash
speculation and exact target verification. It also provides an OpenAI-compatible
completion server with a focused `prism-mlx serve` command.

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
- OpenAI-compatible `/v1/completions` and `/v1/models` endpoints.

<a id="install"></a>
## Install

### One-line installer

Install the PrismMLX inference engine, Python 3.12 and its runtime
dependencies:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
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

<a id="quick-start"></a>
## Quick start

Serve any compatible LFM3 MLX checkpoint from Hugging Face or a local
directory. This example pins the published checkpoint used during the project’s
quality evaluation:

```sh
prism-mlx serve mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  --host 127.0.0.1 \
  --port 8000 \
  --served-model-name prism-mlx/lfm3 \
  --max-model-len 4096 \
  --compile-conv \
  --optimized-attention \
  --table-rope \
  --upstream-long \
  --api-key local
```

A compatible DFlash drafter can be enabled with
`--draft-model /path/to/compatible-drafter`.

Startup reports progress as each stage completes:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

The current server runs one worker and one sequence at a time:
`--max-num-seqs 1`. Its serving interface is intentionally focused and exposes
only options implemented by the PrismMLX runtime.

<a id="use-the-api"></a>
## Use the API

List the served model:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Create a greedy completion:

```sh
curl http://127.0.0.1:8000/v1/completions \
  -H "Authorization: Bearer local" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "prism-mlx/lfm3",
    "prompt": "Write a concise release note for a security fix.",
    "max_tokens": 128,
    "temperature": 0,
    "stream": true
  }'
```

The same endpoint works with an OpenAI-compatible client:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8000/v1",
    api_key="local",
)

result = client.completions.create(
    model="prism-mlx/lfm3",
    prompt="Summarize these meeting notes into decisions and action items.",
    max_tokens=128,
    temperature=0,
)
print(result.choices[0].text)
```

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
| `--draft-model` | LFM3 DFlash drafter directory |
| `--no-speculation` | Disable lookup and DFlash speculation |
| `--prefill-chunk` | Prompt tokens processed per prefill chunk |
| `--pipeline` / `--no-pipeline` | Enable or disable one-token host pipelining |
| `--compile-conv` | Compile LFM3 convolution blocks |
| `--optimized-attention` | Fuse supported short attention projections |
| `--upstream-long` | Use upstream generation for long LFM3 prompts |
| `--table-rope` / `--no-table-rope` | Cache common LFM3 rotary positions |
| `--wire-weights` / `--no-wire-weights` | Keep resident weights wired |
| `--stream-interval` | Tokens grouped into each streamed chunk |

An API key is required when binding to a non-loopback address.

The CLI also exposes raw generation:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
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
