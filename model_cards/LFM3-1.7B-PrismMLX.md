---
license: other
license_name: lfm-open-license-v1.0
license_link: LICENSE
base_model: LiquidAI/LFM3-1.7B
base_model_relation: quantized
library_name: mlx
pipeline_tag: text-generation
tags:
  - mlx
  - apple-silicon
  - lfm3
  - prismmlx
  - 4-bit
  - affine-quantization
---

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)"
            srcset="https://huggingface.co/tudor-iustin22/LFM3-1.7B-PrismMLX/resolve/main/assets/brand/PrismMLX-wordmark-white-transparent.png">
    <img alt="PrismMLX"
         src="https://huggingface.co/tudor-iustin22/LFM3-1.7B-PrismMLX/resolve/main/assets/brand/PrismMLX-wordmark-black-transparent.png"
         width="560">
  </picture>
</p>

# LFM3-1.7B-PrismMLX

## Install PrismMLX

[![Install PrismMLX from GitHub](https://img.shields.io/badge/Install_from_GitHub-181717?style=for-the-badge&logo=github)](https://github.com/tudor-22/PrismMLX)

MLX-native 4-bit checkpoint of
[`LiquidAI/LFM3-1.7B`](https://huggingface.co/LiquidAI/LFM3-1.7B), converted
and packaged for the PrismMLX inference engine.

This repository contains quantized inference weights. It is not the official
Liquid AI release and does not include the PrismMLX runtime.

## Model details

| Property | Value |
|---|---|
| Base model | `LiquidAI/LFM3-1.7B` |
| Base revision | `f382538cba9c99c6706a608e91c567c7b530b751` |
| Architecture | LFM3 causal language model |
| Layers | 24 |
| Hidden size | 2048 |
| Context length | 262,144 tokens in the checkpoint configuration |
| Weight format | Native MLX affine quantization |
| Weight precision | 4-bit |
| Quantization group size | 64 |
| Packed tensor payload | 973,008,384 bytes |
| Checkpoint disk size | approximately 945 MiB |

The conversion preserves the model architecture while changing the tensor
layout and reducing linear and embedding weights to 4-bit affine storage.
Normalization and convolution tensors remain in their source precision.

## Files

- `weights-0001.safetensors` through `weights-0013.safetensors`: quantized
  tensor shards
- `model.safetensors.index.json`: tensor-to-shard index
- `manifest.json`: source revision, tensor layouts, aliases and checksums
- `config.json`: model configuration
- `generation_config.json`: generation defaults
- `tokenizer.json`, `tokenizer_config.json`, `special_tokens_map.json` and
  `chat_template.jinja`: text tokenization and chat formatting
- `LICENSE`: LFM Open License v1.0

## Usage with PrismMLX

Install PrismMLX:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Serve this checkpoint:

```sh
prism-mlx serve tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  --draft-model Lottolabs/LFM3-1.7B-DFlash-Drafter \
  --draft-revision 12fd1c5b851d49b0b474ca60d52e79d8db912fff \
  --served-model-name prismmlx/lfm3 \
  --max-model-len 4096 \
  --compile-conv \
  --optimized-attention \
  --table-rope \
  --upstream-long \
  --api-key local
```

Then send a chat request:

The request `model` value must exactly match the server's
`--served-model-name`. This example uses `prismmlx/lfm3`. If the server returns
`unknown model`, verify that both strings match.

```sh
curl http://127.0.0.1:8000/v1/chat/completions \
  -H "Authorization: Bearer local" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "prismmlx/lfm3",
    "messages": [
      {"role": "user", "content": "Explain Python decorators."}
    ],
    "max_tokens": 128,
    "temperature": 0
  }'
```

## Measured performance

During the PrismMLX real-world 10-task benchmark on a MacBook Neo with an Apple
A18 Pro and 8 GiB unified memory, this bundle reached a maximum recorded
decode-only throughput of **199.43 tokens/s** with lookup speculation. The
corresponding request achieved approximately **104.06 tokens/s end-to-end**
over 96 generated tokens.

Peak decode-only throughput depends on the prompt, decoding path and generated
text. It should not be interpreted as the end-to-end rate for every request.

## Packaging and validation

The checkpoint was produced by the PrismMLX quantization tooling:

https://github.com/tudor-22/PrismMLX/tree/main/quantization

`manifest.json` records the source revision and SHA-256 checksums for every
file, while describing each packed tensor layout and alias.

## License

The source and this converted checkpoint are distributed under the
[LFM Open License v1.0](LICENSE). Review that license before use or
redistribution.
