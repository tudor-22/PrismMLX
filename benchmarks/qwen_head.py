"""Check native MTP draft loading, greedy parity and timing on the MTPLX 4B checkpoint."""
import argparse
import hashlib
import json
from pathlib import Path
from time import perf_counter

import mlx.core as mx
from tokenizers import Tokenizer

from mlx_engine.loading import load_checkpoint
from mlx_engine.runtime import generate
from mlx_engine.qwen_verifier import make_mtp_generator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--limit", type=int, default=96)
    parser.add_argument("--pairs", type=int, default=2)
    parser.add_argument("--diagnose", action="store_true", help="trace the first divergent token")
    parser.add_argument("--block", action="store_true")
    parser.add_argument("--round-stats", action="store_true")
    parser.add_argument("--fuse-qwen", action="store_true")
    parser.add_argument("--fast-readout", action="store_true")
    parser.add_argument("--depth", type=int, default=3)
    parser.add_argument("--adaptive-depth", action="store_true")
    parser.add_argument("--adaptive-policy", choices=("immediate", "zero", "streak"),
                        default="immediate")
    args = parser.parse_args()
    mx.set_cache_limit(128 * 1024**2)
    mx.set_wired_limit(mx.device_info()["max_recommended_working_set_size"])
    root, config = load_checkpoint(args.model)
    if args.fuse_qwen:
        from mlx_engine.projections import fuse_feed_forward
        fuse_feed_forward(root.language_model)
    rounds = []
    mtp_generate = make_mtp_generator(root, args.model, block=args.block,
                                      round_stats=rounds if args.round_stats else None,
                                      fast_readout=args.fast_readout,
                                      depth=args.depth,
                                      adaptive_depth=args.adaptive_depth,
                                      adaptive_policy=args.adaptive_policy)
    tok = Tokenizer.from_file(str(args.model / "tokenizer.json"))
    for i in range(-1, args.pairs):
        for prompt in ("To write a binary search in Python, begin with", "A litre of water weighs approximately"):
            ids = tok.encode(prompt, add_special_tokens=False).ids
            outputs = []
            for use_head in ((False, True) if i%2 == 0 else (True, False)):
                limit = 4 if i < 0 else args.limit
                rounds.clear()
                start = perf_counter()
                if use_head:
                    output = list(mtp_generate(ids, limit, set()))
                else:
                    output = list(generate(root.language_model, ids, limit, set(), pipeline=True))
                elapsed = perf_counter()-start
                outputs.append(output)
                if i >= 0:
                    print(json.dumps(dict(pair=i, mtp=use_head, prompt=prompt, count=len(output),
                                          rounds=list(rounds), total_seconds=elapsed, text=tok.decode(output),
                                          token_sha256=hashlib.sha256(json.dumps(output).encode()).hexdigest())),flush=True)
            if outputs[0] != outputs[1]:
                offset = next((n for n, (a,b) in enumerate(zip(*outputs)) if a != b),
                              min(map(len, outputs)))
                if args.diagnose and offset < min(map(len, outputs)):
                    # Recompute next-token scores after the common prefix on the target.
                    cache = root.language_model.make_cache()
                    logits = root.language_model(mx.array([ids]), cache=cache, logits_to_keep=1).logits[:, -1]
                    mx.eval(logits, [entry.state for entry in cache])
                    for value in outputs[0][:offset]:
                        logits = root.language_model(mx.array([[value]]), cache=cache).logits[:, -1]
                        mx.eval(logits)
                    scores = logits.astype(mx.float32)[0]
                    diagnostic = {"mismatch": offset, "prompt": prompt, "pair": i,
                                  "target_argmax": scores.argmax().item(),
                                  "token_and_logit_in_run_order": [[seq[offset], scores[seq[offset]].item()]
                                                                  for seq in outputs]}
                    print(json.dumps(diagnostic), flush=True)
                raise RuntimeError(f"target-only and MTP tokens differ at position {offset}")


if __name__ == "__main__":
    main()
