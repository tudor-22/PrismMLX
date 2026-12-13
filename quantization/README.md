# Calibrated LFM3 weights

These tools operate on local text-only LiquidAI LFM3 snapshots. Use the project MLX environment. The original source tested here is LiquidAI/LFM3-1.7B revision f382538cba9c99c6706a608e91c567c7b530b751. In the following example SOURCE points to that snapshot and OFFICIAL points to the official 4-bit checkpoint.

```sh
.venv/bin/python quantization/calibrate_lfm3.py "$SOURCE" quantization/smoke-calibration.txt recipe.json
.venv/bin/python quantization/pack_lfm3.py "$SOURCE" models/my-lfm3 --overrides recipe.json
.venv/bin/python quantization/compare_quality.py "$SOURCE" models/my-lfm3 quantization/smoke-evaluation.txt
.venv/bin/python quantization/compare_quality.py "$SOURCE" "$OFFICIAL" quantization/smoke-evaluation.txt
```

The calibrator collects diagonal input second moments from the full-precision teacher. It measures activation-weighted reconstruction error for each linear projection at 3, 4, 6 and 8 bits. A greedy allocator buys the largest error reductions per additional packed byte within the uniform-Q4 projection budget. Embedding and tied output weights stay at Q4. Norms and convolution kernels keep their source precision. The eight calibration lines and six independent evaluation lines exercise the pipeline. They are too small for a model-quality release decision.

The packer writes a versioned manifest, MLX affine safetensors shards, per-module config, source hash, file checksums and tokenizer assets. Supply an empty override map or omit --overrides for uniform Q4. The manifest describes native MLX payloads so compatible software can load the directory without a custom GPU kernel. The evaluation reports forward KL from teacher to student, top-1 agreement and next-token perplexity on identical token IDs.

Validate a produced directory with the following command before passing it to the runner:

```sh
.venv/bin/python quantization/verify_bundle.py models/my-lfm3
```

The verifier checks stored file hashes, alias targets, declared layouts, shard membership, stored tensor shapes and total packed bytes. Hashes detect changes relative to the manifest. Source authenticity is a separate concern.

## Calibrating affine ranges at constant Q4 size

The fitted-Q4 experiment keeps each linear projection at four bits. It uses the full-precision teacher's input moments to choose an affine range per 64-weight group. Each candidate uses the standard MLX packing operation. The unmodified range is included, then four narrower ranges are tried. The candidate with the smallest activation-weighted squared weight error wins for that group. There is no extra scaling pass during inference.

The calibration corpus uses 32 templated training examples from UltraChat, GSM8K, MBPP and Aya. Evaluation uses 16 examples from their test splits, with identical formatting and disjoint prompts. Each turn is limited to 64 content tokens before formatting. These samples evaluate next-token distributions on prompt and answer text. They do not measure benchmark task accuracy. Revision IDs, row indices and formatted-record hashes are in benchmarks/neo-quality-corpus.json.

```sh
.venv/bin/python quantization/make_corpus.py models/lfm3-uniform-q4 corpus
.venv/bin/python quantization/calibrate_lfm3.py "$SOURCE" corpus/calibration.json corpus/moments.safetensors --moments-only
.venv/bin/python quantization/pack_lfm3.py "$SOURCE" models/fitted --moments corpus/moments.safetensors
.venv/bin/python quantization/verify_bundle.py models/fitted
.venv/bin/python quantization/compare_quality.py "$SOURCE" models/lfm3-uniform-q4 corpus/evaluation.json --also models/fitted > quality.jsonl
.venv/bin/python quantization/summarize_quality.py quality.jsonl corpus/provenance.json
```

The offline teacher evaluates one layer across independent examples before advancing. This reduces repeated model-weight reads on the 8 GiB Neo. Each example gets its own attention mask and hidden state.

On the 16 held-out formatted examples (1,700 next-token positions), fitted Q4 reduced mean teacher-to-student KL from 0.2641 to 0.2279 nats per token. The paired reduction was 13.7%, with an example-level stratified bootstrap interval of 11.0–16.7% on this sample. Each of the four source subsets improved. Top-token agreement was 79.41% for uniform and 79.47% for fitted Q4. Student perplexity moved from 47.01 to 46.45; the teacher scored 46.34. Each model uses exactly 973,008,384 packed tensor bytes and 973,082,486 bytes across safetensors shards. The experiment supports better distribution fidelity at fixed size on this small suite. It does not establish a task-accuracy or speed improvement.

Two published LFM3 packs were measured using the same 1,700 teacher-forced positions. oQ4e (revision a10e2da0f5cac98d5d1d100a437610b82bdf3688) scored 0.1980 KL and 82.82% top-token agreement with 1,037,627,479 safetensors bytes. OptiQ 4bit (revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46) scored 0.1121 KL and 86.35% agreement with 1,341,304,990 bytes. Both have lower divergence than fitted Q4, with larger weight files. Fitted Q4 had lower next-token perplexity on this sample. The metrics measure different properties.

### Six-bit tied embedding on a fresh holdout

Using the same fitted Q4 body, raising the tied embedding/output projection to six bits added 65,536,000 packed tensor bytes. On 32 new evaluation examples (3,062 next-token positions, zero record hashes shared with the previous corpus), teacher KL fell from 0.20764 to 0.19377 nats/token. The similarly sized published oQ4e pack achieved 0.17483. Top-choice agreement was 79.85%, 80.27% and 82.17% respectively. Perplexity on the observed text was 60.91, 60.68 and 62.55 respectively. These measurements describe teacher-forced predictions. Generated-task accuracy and the decode cost of the six-bit output projection remain unmeasured. [Results](../benchmarks/neo-near-size-quality.jsonl) · [Evaluation records](../benchmarks/neo-size-holdout.json)
