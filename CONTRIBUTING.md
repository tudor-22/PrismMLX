# Contributing to PrismMLX

PrismMLX welcomes focused fixes, new model integrations, performance work,
documentation improvements and benchmark results that others can reproduce.

## Development setup

Requirements:

- macOS on Apple silicon
- Python 3.12
- Git

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

Verify the environment:

```sh
.venv/bin/python -m compileall -q mlx_engine benchmarks quantization
.venv/bin/python -m pip check
.venv/bin/prism-mlx --help
.venv/bin/prism-mlx serve --help
```

## Pull requests

- Keep each pull request focused on one behavior or model family.
- Explain the user-visible effect and list the checks you ran.
- Preserve exact target-token verification for every speculative path.
- Include regression tests or reproducible commands for runtime changes.
- Update documentation and localized README files when commands or behavior
  change.
- Do not include model files, caches, credentials or generated build artifacts.

## Model support

PrismMLX accepts local model directories and Hugging Face repository IDs. New
model support should:

- pin the tested revision;
- document the required MLX and `mlx-vlm` versions;
- cover greedy target-only decoding first;
- compare speculative output against target-only output token for token;
- identify which optimizations are supported and which fall back.

## Benchmarks

Benchmark contributions must include:

- the exact model repository and revision;
- quantization, tensor-file size and resident-memory footprint;
- hardware, operating system, Python, MLX and `mlx-vlm` versions;
- the command line, prompts, token limits and concurrency;
- raw request records rather than summary values alone;
- maximum recorded throughput for public comparison tables.

Keep measurement harnesses independent from the runtime path they measure. Do
not publish values that cannot be reconstructed from the retained records.

## Localization

The README is available in 20 languages. Translation improvements are welcome,
especially terminology that affects installation, model selection and serving
commands. Keep commands, model IDs, URLs and benchmark numbers unchanged.

## Security

Do not report vulnerabilities in a public issue. Follow [SECURITY.md](SECURITY.md)
for private reporting.

By contributing, you agree that your contribution is licensed under the
[Apache License 2.0](LICENSE).
