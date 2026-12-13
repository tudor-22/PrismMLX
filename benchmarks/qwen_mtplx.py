"""Compare the target-only prototype with the official 4B MTP profile on a local pack."""
import argparse
import json
import sys
from pathlib import Path

from benchmarks.paired_servers import server
from benchmarks.stream_completion import measure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("mtplx", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pairs", type=int, default=2)
    parser.add_argument("--qwen-mtp", action="store_true")
    parser.add_argument("--first-pair", type=int, default=0)
    parser.add_argument("--fuse-qwen", action="store_true")
    parser.add_argument("--wire-weights", action="store_true")
    parser.add_argument("--block", action="store_true")
    parser.add_argument("--mtplx-allow-swap", action="store_true")
    parser.add_argument("--fast-readout", action="store_true")
    parser.add_argument("--qwen-depth", type=int, default=3)
    parser.add_argument("--qwen-adaptive", action="store_true")
    parser.add_argument("--qwen-adaptive-policy",
                        choices=("immediate", "zero", "streak"),
                        default="immediate")
    args = parser.parse_args()
    path = args.model.resolve()
    configs = {
        "ours": [sys.executable, "-m", "mlx_engine.completion_endpoint", str(path),
                 "--port", "18474", "--pipeline"],
        "mtplx": [str(args.mtplx.resolve()), "serve", "--model", str(path),
                  "--model-id", path.name, "--port", "18473", "--host", "127.0.0.1",
                  "--mtp", "--depth", "3", "--profile", "sustained", "--fan-mode", "default",
                  "--ssd-session-cache", "off", "--warmup-tokens", "8"]
    }
    if args.qwen_mtp:
        configs["ours"].append("--qwen-mtp")
    if args.fuse_qwen:
        configs["ours"].append("--fuse-qwen")
    if args.wire_weights:
        configs["ours"].append("--wire-weights")
    if args.block:
        configs["ours"].append("--block")
    if args.fast_readout:
        configs["ours"].append("--fast-readout")
    if args.qwen_depth != 3:
        configs["ours"].extend(["--qwen-depth", str(args.qwen_depth)])
    if args.qwen_adaptive:
        configs["ours"].append("--qwen-adaptive")
    if args.qwen_adaptive and args.qwen_adaptive_policy != "immediate":
        configs["ours"].extend(
            ["--qwen-adaptive-policy", args.qwen_adaptive_policy])
    if args.mtplx_allow_swap:
        configs["mtplx"].append("--allow-swap")
    prompts = ["To write a binary search in Python, begin with",
               "A litre of water weighs approximately"]
    with args.output.open("x") as output:
        for i in range(args.first_pair, args.first_pair + args.pairs):
            for name in (["ours","mtplx"] if i%2 == 0 else ["mtplx","ours"]):
                port = 18474 if name == "ours" else 18473
                with server(configs[name], port, Path(".benchmark-tools")/f"qwen-{name}.log"):
                    measure(port, path.name, "A red apple is", 8)
                    for case, prompt in enumerate(prompts):
                        result = measure(port, path.name, prompt, 96)
                        print(json.dumps(dict(pair=i, case=case, backend=name, block=args.block, ours_mtp=args.qwen_mtp or args.block, fused=args.fuse_qwen, wired=args.wire_weights, **result)),
                              file=output, flush=True)


if __name__ == "__main__":
    main()
