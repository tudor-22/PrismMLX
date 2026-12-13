"""Time warmed greedy engines in separate processes under identical MLX cache budgets."""
import argparse
import hashlib
import json
from pathlib import Path
from time import perf_counter

import mlx.core as mx
from tokenizers import Tokenizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("backend", choices=["ours", "mtplx"])
    args = parser.parse_args()
    mx.set_cache_limit(128 * 1024**2)
    mx.set_wired_limit(mx.device_info()["max_recommended_working_set_size"])
    if args.backend == "ours":
        from mlx_engine.loading import load_checkpoint
        from mlx_engine.qwen_verifier import make_block_generator
        root, _ = load_checkpoint(args.model)
        generate = make_block_generator(root, args.model)
    else:
        from mtplx import load
        from mtplx.generation import generate_mtpk
        from mtplx.sampling import SamplerConfig
        runtime = load(args.model)
        def generate(ids, count, stops):
            return generate_mtpk(runtime, ids, max_tokens=count, speculative_depth=3,
                                 sampler=SamplerConfig(temperature=0), stop_token_ids=stops).tokens
    tokenizer = Tokenizer.from_file(str(args.model / "tokenizer.json"))
    for prompt, count in (("A red apple is", 8), ("To write a binary search in Python, begin with", 96),
                          ("A litre of water weighs approximately", 96)):
        ids = tokenizer.encode(prompt, add_special_tokens=False).ids
        mx.synchronize()
        started = perf_counter()
        tokens = list(generate(ids, count, set()))
        mx.synchronize()
        elapsed = perf_counter() - started
        if len(tokens) != count:
            raise ValueError(f"expected {count} tokens, received {len(tokens)}")
        print(json.dumps(dict(prompt=prompt, backend=args.backend, seconds=elapsed,
                              tokens=count, token_sha256=hashlib.sha256(
                                  json.dumps(tokens).encode()).hexdigest())), flush=True)


if __name__ == "__main__":
    main()
