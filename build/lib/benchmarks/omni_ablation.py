"""Compare Omni text decode configurations against the original greedy token IDs."""
import argparse
import hashlib
import json
from pathlib import Path
from time import perf_counter

import mlx.core as mx
from tokenizers import Tokenizer
from mlx_vlm.generate.common import wired_limit
from mlx_engine.loading import load_checkpoint
from mlx_engine.projections import fuse_feed_forward, cache_rotary_tables, use_native_rotary
from mlx_engine.convolution import fuse_decode_convolutions
from mlx_engine.runtime import generate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    parser.add_argument("mode", choices=["baseline", "rotary", "conv", "both", "native", "native-conv", "compiled", "gate", "packed", "layer", "head"])
    parser.add_argument("--chunk", type=int, default=1)
    args = parser.parse_args()
    root, config = load_checkpoint(args.model)
    model = root.language_model
    fuse_feed_forward(model)
    if args.mode in {"rotary", "both", "compiled", "gate", "packed", "layer", "head"}:
        cache_rotary_tables(model, compiled=args.mode in {"compiled", "gate", "packed", "layer", "head"})
    if args.mode.startswith("native"):
        use_native_rotary(model)
    if args.mode in {"conv", "both", "native-conv", "compiled", "gate", "packed", "layer", "head"}:
        fuse_decode_convolutions(model)
    if args.mode in {"gate", "packed", "layer", "head"}:
        for layer in model.layers:
            if hasattr(layer.feed_forward, "compiled_gate"):
                layer.feed_forward.compiled_gate = True
    if args.mode == "head":
        from benchmarks.omni_head import attach_fused_head
        model.greedy_decode_step = attach_fused_head(model)
    if args.mode == "layer":
        from mlx_engine.convolution import compile_conv_layers
        compile_conv_layers(model)
    if args.mode == "packed":
        from benchmarks.packed_attention import pack_attention
        pack_attention(model)
    prompt = json.loads(Path("benchmarks/neo-lfm3-omni-text.jsonl").read_text().splitlines()[-1])["prompt"]
    ids = Tokenizer.from_file(str(args.model / "tokenizer.json")).encode(prompt, add_special_tokens=False).ids
    eos = config["eos_token_id"]
    with wired_limit(root):
        for limit in [4, 96, 96]:
            stream = generate(model, ids, limit, {eos} if isinstance(eos, int) else set(eos), pipeline=True, decode_chunk=args.chunk)
            first = next(stream)
            start = perf_counter()
            rest = list(stream)
            elapsed = perf_counter() - start
            if limit == 96:
                tokens = [first, *rest]
                print(json.dumps(dict(mode=args.mode, chunk=args.chunk, decode_tps=len(rest)/elapsed, tokens=tokens,
                                      digest=hashlib.sha256(bytes(str(tokens), "ascii")).hexdigest())), flush=True)


if __name__ == "__main__":
    main()
