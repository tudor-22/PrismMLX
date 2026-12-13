"""Compare text streaming for the same preformatted Omni prompt."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from benchmarks.paired_servers import server
from benchmarks.stream_completion import measure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("cli", type=Path)
    parser.add_argument("--pairs", type=int, default=2)
    args = parser.parse_args()
    if args.pairs < 1:
        parser.error("--pairs must be positive")
    model, cli = args.model, args.cli
    prompt = json.loads(Path("benchmarks/neo-lfm3-omni-text.jsonl").read_text().splitlines()[-1])["prompt"]
    order = [engine for pair in range(args.pairs)
             for engine in (("ours", "omlx") if pair % 2 else ("omlx", "ours"))]
    reference = json.loads(Path("benchmarks/neo-omni-paired.jsonl").read_text().splitlines()[0])
    for i, name in enumerate(order):
        with TemporaryDirectory() as state:
            port = 18472
            if name == "ours":
                cmd = [sys.executable, "-m", "mlx_engine.completion_endpoint", str(model),
                       "--port", str(port), "--pipeline", "--wire-weights"]
            else:
                cmd = [str(cli), "serve", "--base-path", state, "--model-dir", str(model.parent),
                       "--host", "127.0.0.1", "--port", str(port), "--no-cache",
                       "--memory-guard-gb", "3", "--headless"]
            with server(cmd, port, Path(".benchmark-tools") / f"omni-{name}.log"):
                measure(port, model.name, prompt, 4)
                result = measure(port, model.name, prompt, 96)
                if (result["output"] != reference["output"]
                        or result["usage"]["completion_tokens"] != reference["usage"]["completion_tokens"]):
                    raise ValueError(f"{name} changed the benchmark completion")
                print(json.dumps(dict(backend=name, pair=i // 2, run=i, **result)), flush=True)


if __name__ == "__main__":
    main()
