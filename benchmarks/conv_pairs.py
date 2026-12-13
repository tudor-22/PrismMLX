"""Test one LFM3 operator change with identical weights and alternating paired requests."""
import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import mlx.core as mx
from mlx_vlm.utils import load_model
from tokenizers import Tokenizer

from benchmarks.packed_attention import pack_attention
from mlx_engine.runtime import generate
from mlx_engine.convolution import fuse_decode_convolutions
from mlx_engine.projections import cache_rotary_tables, fuse_feed_forward


PROMPTS = [
    "Implement a stable merge of two sorted lists in Python. Explain its runtime.\n",
    "Pourquoi les saisons sont-elles inversées dans les deux hémisphères ?\n",
    "Summarize the following measurements.\n" + "\n".join(
        f"Trial {i}: the sensor recorded {17 + i % 13} degrees." for i in range(40)),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--pairs", type=int, default=10)
    parser.add_argument("--variant", choices=("conv", "attention"), default="conv")
    args = parser.parse_args()
    tok = Tokenizer.from_file(str(args.model / "tokenizer.json"))
    ids = [tok.encode(p, add_special_tokens=False).ids for p in PROMPTS]
    model = load_model(args.model).language_model
    fuse_feed_forward(model)
    cache_rotary_tables(model)
    if args.variant == "conv":
        layers = [layer for layer in model.layers if layer.layer_type == "conv"]
        attr = "conv"
    else:
        layers = [layer for layer in model.layers if layer.is_attention_layer]
        attr = "self_attn"
        fuse_decode_convolutions(model)
    original = [getattr(layer, attr) for layer in layers]
    if args.variant == "conv":
        fuse_decode_convolutions(model)
    else:
        pack_attention(model)
    fused = [getattr(layer, attr) for layer in layers]
    print(json.dumps(dict(device=mx.device_info(), mlx=version("mlx"), model=args.model.name,
                          workload="fixed 128 greedy tokens, EOS ignored", layers=len(layers), variant=args.variant)), flush=True)
    for i in range(-1, args.pairs):
        for case, tokens in enumerate(ids):
            outputs = []
            order = [False, True] if (i+case) % 2 == 0 else [True, False]
            for metal in order:
                for layer, op in zip(layers, fused if metal else original):
                    setattr(layer, attr, op)
                start = perf_counter()
                stream = generate(model, tokens, 128 if i >= 0 else 4, set(), pipeline=True)
                output = [next(stream)]
                first = perf_counter()
                output.extend(stream)
                end = perf_counter()
                outputs.append(output)
                if i >= 0:
                    print(json.dumps(dict(pair=i, case=case, input_tokens=len(tokens), optimized=metal,
                                          ttft_ms=1000*(first-start), seconds=end-start,
                                          decode_tps=(len(output)-1)/(end-first),
                                          output_sha256=hashlib.sha256(json.dumps(output).encode()).hexdigest())), flush=True)
            if outputs[0] != outputs[1]:
                mismatch = next(j for j,(x,y) in enumerate(zip(*outputs)) if x != y)
                raise RuntimeError(f"token mismatch at case {case}, position {mismatch}")


if __name__ == "__main__":
    main()
