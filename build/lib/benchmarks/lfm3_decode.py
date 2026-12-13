"""Paired LFM3 text-core benchmark. Run with the project venv and a local Q4 snapshot."""
import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import mlx.core as mx
from mlx_vlm.utils import load_model
from tokenizers import Tokenizer


def run(model, tokens, count, mode):
    cache = model.make_cache()
    mx.reset_peak_memory()
    start = perf_counter()
    for offset in range(0, len(tokens), 256):
        ids = mx.array(tokens[offset:offset + 256])[None]
        if mode != "last_position":
            logits = model(ids, cache=cache).logits[:, -1]
        else:
            hidden = model.model(ids, cache=cache)
            logits = model.model.embed_tokens.as_linear(hidden[:, -1])
        mx.eval([c.state for c in cache], logits)
    token = logits.argmax(-1)
    mx.eval(token)
    first = perf_counter()
    generated = [token.item()]
    pending = []
    for _ in range(count - 1):
        logits = model(token.reshape(1, 1), cache=cache).logits[:, -1]
        token = logits.argmax(-1)
        if mode == "pipeline":
            mx.async_eval(token)
            if pending:
                generated.append(pending.pop().item())
            pending.append(token)
        else:
            mx.eval(token)
            generated.append(token.item())
    if pending:
        generated.append(pending.pop().item())
    elapsed = perf_counter() - first
    return dict(mode=mode, input_tokens=len(tokens), output_tokens=count,
                prefill_ms=round(1000*(first-start), 2),
                decode_tps=round((count-1)/elapsed, 2),
                peak_mlx_bytes=mx.get_peak_memory(), token_ids=generated)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--lengths", nargs="+", type=int, default=[512, 4096])
    parser.add_argument("--output", type=int, default=128)
    parser.add_argument("--pairs", type=int, default=1)
    parser.add_argument("--candidate", choices=["last_position", "pipeline", "fused_ffn"], default="last_position")
    args = parser.parse_args()
    if min(args.lengths) < 1 or args.output < 2 or args.pairs < 1:
        parser.error("positive lengths, at least two output tokens and one pair required")
    tokenizer = Tokenizer.from_file(str(args.snapshot / "tokenizer.json"))
    text = "A local inference engine shares memory between the CPU and GPU. "
    prefix = tokenizer.encode(text, add_special_tokens=False).ids
    model = load_model(args.snapshot).language_model
    print(json.dumps(dict(device=mx.device_info(), snapshot=args.snapshot.name,
                          versions={k: version(k) for k in ("mlx", "mlx-metal", "mlx-vlm")})), flush=True)
    variants = {}
    if args.candidate == "fused_ffn":
        from mlx_engine.projections import fuse_feed_forward
        variants["reference"] = [layer.feed_forward for layer in model.layers]
        count = fuse_feed_forward(model)
        if count == 0:
            raise ValueError("no compatible affine projection pairs")
        variants["fused_ffn"] = [layer.feed_forward for layer in model.layers]

    def select(mode):
        if variants:
            for layer, ffn in zip(model.layers, variants[mode]):
                layer.feed_forward = ffn

    for mode in ("reference", args.candidate):
        select(mode)
        run(model, prefix, 3, mode)
    for length in args.lengths:
        tokens = (prefix * (length // len(prefix) + 1))[:length]
        for pair in range(args.pairs):
            modes = ["reference", args.candidate]
            outputs = []
            for mode in (modes if pair % 2 == 0 else modes[::-1]):
                select(mode)
                result = run(model, tokens, args.output, mode)
                outputs.append(result["token_ids"])
                result["pair"] = pair
                result["prompt_sha256"] = hashlib.sha256(json.dumps(tokens).encode()).hexdigest()
                print(json.dumps(result), flush=True)
            if outputs[0] != outputs[1]:
                raise RuntimeError("greedy token mismatch")


if __name__ == "__main__":
    main()
