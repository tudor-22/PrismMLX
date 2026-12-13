"""Convert a pinned LiquidAI LFM3 text safetensors snapshot into an MLX bundle."""
import argparse
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path

import mlx.core as mx


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


RANGE_FACTORS = (1.0, 0.985, 0.96, 0.92, 0.85)


def fit_groups(weight, moments, bits, group_size=64):
    """Select the least weighted-error packed native candidate independently per group."""
    if moments.shape != (weight.shape[-1],) or weight.shape[-1] % group_size:
        raise ValueError("invalid activation moments or weight alignment")
    if bits not in (3, 4, 6, 8) or group_size * bits % 32:
        raise ValueError("unsupported packed group")
    blocks = []
    for start in range(0, weight.shape[0], 256):
        rows = weight[start:start+256]
        grouped = rows.reshape(rows.shape[0], -1, group_size)
        base = grouped.astype(mx.float32)
        center = (base.max(axis=-1, keepdims=True) + base.min(axis=-1, keepdims=True)) / 2
        radius = base.max(axis=-1, keepdims=True) - center
        best = None
        for ratio in RANGE_FACTORS:
            clipped = rows if ratio == 1.0 else mx.clip(
                base, center - radius * ratio, center + radius * ratio
            ).astype(rows.dtype).reshape(rows.shape)
            codes, scales, biases = mx.quantize(clipped, group_size, bits)
            restored = mx.dequantize(codes, scales, biases, group_size, bits)
            delta = restored.astype(mx.float32).reshape(base.shape) - base
            error = (mx.square(delta) * moments.reshape(1, -1, group_size)).sum(axis=-1)
            packed = codes.reshape(*scales.shape, -1)
            if best is None:
                best = error, packed, scales, biases
            else:
                choose = error < best[0]
                best = (mx.minimum(error, best[0]), mx.where(choose[..., None], packed, best[1]),
                        mx.where(choose, scales, best[2]), mx.where(choose, biases, best[3]))
        _, packed, scales, biases = best
        block = packed.reshape(rows.shape[0], -1), scales, biases
        mx.eval(*block)
        blocks.append(block)
    return tuple(mx.concatenate(parts) for parts in zip(*blocks))


def convert(source, output, overrides, moments_path=None):
    config = json.loads((source / "config.json").read_text())
    if config.get("model_type") != "lfm3" or not config.get("tie_word_embeddings"):
        raise ValueError("expected a tied-embedding LFM3 text checkpoint")
    if config.get("quantization") or config.get("quantization_config"):
        raise ValueError("expected source-precision weights")
    moments = {}
    calibration = {}
    if moments_path:
        moments, calibration = mx.load(moments_path, return_metadata=True)
        if calibration.get("source_snapshot") != source.name or not moments:
            raise ValueError("activation statistics do not match the source checkpoint")
    weights = source / "model.safetensors"
    index = {}
    manifest = {}
    checksums = {}
    applied = set()
    quant = {"bits": 4, "group_size": 64, "mode": "affine"}
    batch = {}
    shard_number = 0
    packed_bytes = 0

    def flush():
        nonlocal shard_number
        if not batch:
            return
        shard_number += 1
        name = f"weights-{shard_number:04d}.safetensors"
        mx.save_safetensors(str(output / name), batch, metadata={"format": "mlx"})
        checksums[name] = digest(output / name)
        index.update(dict.fromkeys(batch, name))
        batch.clear()

    tensors = mx.load(str(weights))
    for key in tensors.keys():
        if key == "lm_head.weight":
            continue
        if not key.startswith("model."):
            raise ValueError(f"unrecognized source key {key}")
        name = "language_model." + key
        tensor = tensors[key]
        shape = list(tensor.shape)
        if key.endswith("conv.conv.weight"):
            if tensor.ndim != 3 or tensor.shape[1] != 1:
                raise ValueError(f"unexpected convolution layout for {key}")
            tensor = tensor.transpose(0, 2, 1)
        entry = {"source": key, "source_shape": shape,
                 "logical_shape": list(tensor.shape), "source_dtype": str(tensor.dtype)}
        block = {name: tensor}
        if tensor.ndim == 2 and key.endswith(".weight"):
            module = name.removesuffix(".weight")
            bits = overrides.get(module, 4)
            if module in overrides:
                applied.add(module)
            if bits not in (3, 4, 6, 8) or tensor.shape[-1] % 64:
                raise ValueError(f"unsupported affine layout for {key}")
            spec = {"bits": bits, "group_size": 64, "mode": "affine"}
            if bits != 4:
                quant[module] = spec
            if module in moments:
                packed, scales, biases = fit_groups(tensor, moments.pop(module), bits)
            else:
                packed, scales, biases = mx.quantize(tensor, **spec)
            block = {name: packed, module+".scales": scales, module+".biases": biases}
            entry.update(spec, layout="mlx-affine-v1", group_axis=-1)
        else:
            entry["layout"] = "dense"
        mx.eval(list(block.values()))
        entry["storage"] = {k: {"dtype": str(v.dtype), "shape": list(v.shape)}
                            for k, v in block.items()}
        manifest[name] = entry
        batch.update(block)
        packed_bytes += sum(v.nbytes for v in block.values())
        if sum(v.nbytes for v in batch.values()) >= 64 * 1024**2:
            flush()
    flush()
    if moments:
        raise ValueError("unused activation statistics")
    if applied != set(overrides):
        raise ValueError(f"unknown override modules: {sorted(set(overrides)-applied)}")
    config["quantization"] = config["quantization_config"] = quant
    write_json(output / "config.json", config)
    for asset in ("tokenizer.json", "tokenizer_config.json", "special_tokens_map.json",
                  "chat_template.jinja", "generation_config.json", "LICENSE"):
        if (source / asset).is_file():
            shutil.copyfile(source / asset, output / asset)
    write_json(output / "model.safetensors.index.json",
               {"metadata": {"total_size": packed_bytes}, "weight_map": index})
    for asset in output.iterdir():
        if asset.name not in checksums:
            checksums[asset.name] = digest(asset)
    write_json(output / "manifest.json", {
        "format": "mlx-engine", "version": 1, "source_snapshot": source.name,
        "source_weights_sha256": digest(weights), "packed_tensor_bytes": packed_bytes,
        "calibration": calibration,
        "range_fit": {"method": "weighted-group-clipping-v1", "range_factors": RANGE_FACTORS}
                     if moments_path else None,
        "aliases": {"language_model.lm_head.weight": "language_model.model.embed_tokens.weight"},
        "tensors": manifest, "files_sha256": checksums,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--overrides", type=Path, help="JSON map of MLX module name to bit width")
    parser.add_argument("--moments", type=Path, help="Fit affine ranges using saved calibration statistics")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output path already exists")
    overrides = json.loads(args.overrides.read_text()) if args.overrides else {}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as staging:
        bundle = Path(staging) / "bundle"
        bundle.mkdir()
        convert(args.source, bundle, overrides, args.moments)
        os.rename(bundle, args.output)


if __name__ == "__main__":
    main()
