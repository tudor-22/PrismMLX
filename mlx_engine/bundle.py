"""Validate a PrismMLX model bundle before allocating device memory."""
import argparse
import hashlib
import json
from math import prod
import struct
from pathlib import Path


def verify(root):
    manifest = json.loads((root / "manifest.json").read_text())
    if (manifest["format"], manifest["version"]) != ("mlx-engine", 1):
        raise ValueError("unsupported format or version")
    files = manifest["files_sha256"]
    actual = {p.name for p in root.iterdir() if p.is_file()}
    allowed_metadata = {"manifest.json", "README.md", ".gitattributes"}
    missing = set(files) - actual
    unexpected = actual - set(files) - allowed_metadata
    if missing or unexpected:
        raise ValueError("bundle inventory mismatch")
    for name, checksum in files.items():
        path = root / name
        if not path.is_file():
            raise ValueError(f"invalid bundle member {name}")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != checksum:
                raise ValueError(f"checksum mismatch for {name}")
    index = json.loads((root / "model.safetensors.index.json").read_text())
    entries = index["weight_map"]
    config = json.loads((root / "config.json").read_text())
    quant = config["quantization"]
    headers = {}
    total = 0
    for name in sorted(set(entries.values())):
        if name not in files:
            raise ValueError(f"missing shard {name}")
        with (root / name).open("rb") as stream:
            length, = struct.unpack("<Q", stream.read(8))
            if length > 100_000_000:
                raise ValueError("oversized shard header")
            header = json.loads(stream.read(length))
        header.pop("__metadata__", None)
        cursor = 0
        for info in sorted(header.values(), key=lambda t: t["data_offsets"]):
            begin, end = info["data_offsets"]
            byte_width = {"BF16": 2, "F16": 2, "F32": 4, "U32": 4}.get(info["dtype"])
            if (byte_width is None or begin != cursor or any(d <= 0 for d in info["shape"])
                    or end-begin != prod(info["shape"]) * byte_width):
                raise ValueError(f"invalid tensor byte range in {name}")
            cursor = end
        if (root / name).stat().st_size != 8 + length + cursor:
            raise ValueError(f"shard size mismatch for {name}")
        for key, info in header.items():
            if entries.get(key) != name or key in headers:
                raise ValueError(f"misindexed tensor {key}")
            start, end = info["data_offsets"]
            total += end-start
            headers[key] = info
    if set(entries) != set(headers) or total != manifest["packed_tensor_bytes"]:
        raise ValueError("packed storage mismatch")
    seen = set()
    for name, spec in manifest["tensors"].items():
        if spec["layout"] not in ("dense", "mlx-affine-v1"):
            raise ValueError(f"unsupported layout for {name}")
        if spec["layout"] == "mlx-affine-v1":
            module = name.removesuffix(".weight")
            actual = quant.get(module, quant)
            bits, group = spec["bits"], spec["group_size"]
            if (bits not in (3, 4, 6, 8) or group != 64 or spec["group_axis"] != -1
                    or spec["mode"] != "affine" or
                    any(spec[k] != actual.get(k) for k in ("mode", "bits", "group_size"))):
                raise ValueError(f"affine settings mismatch for {name}")
            rows, cols = spec["logical_shape"]
            shapes = {name: [rows, cols * bits // 32], module+".scales": [rows, cols // group],
                      module+".biases": [rows, cols // group]}
            if (cols % group or set(shapes) != set(spec["storage"])
                    or any(spec["storage"][k]["shape"] != v for k, v in shapes.items())
                    or spec["storage"][name]["dtype"] != "mlx.core.uint32"):
                raise ValueError(f"affine geometry mismatch for {name}")
        elif set(spec["storage"]) != {name} or spec["storage"][name]["shape"] != spec["logical_shape"]:
            raise ValueError(f"dense geometry mismatch for {name}")
        for key, value in spec["storage"].items():
            dtype = {"mlx.core.bfloat16": "BF16", "mlx.core.float16": "F16",
                     "mlx.core.float32": "F32", "mlx.core.uint32": "U32"}.get(value["dtype"])
            if key in seen or headers[key]["shape"] != value["shape"] or headers[key]["dtype"] != dtype:
                raise ValueError(f"storage mismatch for {key}")
            seen.add(key)
    if seen != set(headers):
        raise ValueError("unmapped storage")
    if config.get("model_type") == "lfm3" and config.get("tie_word_embeddings"):
        if manifest["aliases"] != {"language_model.lm_head.weight": "language_model.model.embed_tokens.weight"}:
            raise ValueError("invalid tied LFM3 output embedding")
    for alias, target in manifest["aliases"].items():
        if alias in seen or target not in manifest["tensors"]:
            raise ValueError(f"invalid alias {alias}")
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    print(f"Verified {verify(parser.parse_args().bundle)} packed tensor bytes")
