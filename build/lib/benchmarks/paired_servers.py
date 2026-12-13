"""Alternate single-resident servers and measure a fixed text-completion suite over SSE."""
import argparse
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from benchmarks.stream_completion import measure

CASES = {
    "english": "Implement a stable merge of two sorted lists in Python. Explain its runtime.\n",
    "french": "Pourquoi les saisons sont-elles inversées dans les deux hémisphères ?\n",
    "numbers": "Summarize the following measurements.\n" + "\n".join(
        f"Trial {i}: the sensor recorded {17 + i % 13} degrees." for i in range(40)) + "\nThe minimum, maximum and average readings are",
}


@contextmanager
def server(command, port, log):
    # Refuse to send benchmark inputs to an existing listener.
    with socket.socket() as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        probe.bind(("127.0.0.1", port))
    with log.open("ab") as out:
        proc = subprocess.Popen(command, stdout=out, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 180
            while True:
                if proc.poll() is not None:
                    raise RuntimeError(f"server exited; see {log}")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=1):
                        break
                except OSError:
                    if time.monotonic() >= deadline:
                        raise RuntimeError(f"server readiness timeout; see {log}")
                    time.sleep(0.25)
            yield
        finally:
            if proc.poll() is None:
                proc.send_signal(signal.SIGINT)
                try:
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("omlx", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pairs", type=int, default=10)
    parser.add_argument("--metal-conv", action="store_true")
    parser.add_argument("--compile-conv", action="store_true")
    parser.add_argument("--fused-head", action="store_true")
    parser.add_argument("--upstream-long", action="store_true")
    parser.add_argument("--dflash", type=Path)
    parser.add_argument("--wire-weights", action="store_true")
    parser.add_argument("--stream-batch", type=int, default=1)
    parser.add_argument("--optimized-attention", action="store_true")
    parser.add_argument("--warm-shapes", action="store_true",
                        help="warm each prompt shape before measuring each server block")
    args = parser.parse_args()
    path = args.model.resolve()
    ports = {"ours": 18374, "omlx": 18373}
    with tempfile.TemporaryDirectory(prefix="lfm3-paired-") as state, args.output.open("x") as results:
        commands = {
            "ours": [sys.executable, "-m", "benchmarks.completion_endpoint", str(path),
                     "--port", str(ports["ours"]), "--pipeline", "--table-rope"],
            "omlx": [str(args.omlx.resolve()), "serve", "--base-path", state,
                     "--model-dir", str(path.parent), "--host", "127.0.0.1",
                     "--port", str(ports["omlx"]), "--no-cache", "--memory-guard-gb", "3",
                     "--headless"]
        }
        direct = args.omlx.resolve().name == "omlx-cli"
        if direct and (api_key := os.environ.get("OMLX_API_KEY")):
            commands["omlx"].extend(["--api-key", api_key])
        if args.metal_conv:
            commands["ours"].append("--metal-conv")
        if args.compile_conv:
            commands["ours"].append("--compile-conv")
        if args.fused_head:
            commands["ours"].append("--fused-head")
        if args.upstream_long:
            commands["ours"].append("--upstream-long")
        if args.dflash:
            commands["ours"].extend(["--dflash", str(args.dflash.resolve())])
        if args.wire_weights:
            commands["ours"].append("--wire-weights")
        if args.stream_batch != 1:
            commands["ours"].extend(["--stream-batch", str(args.stream_batch)])
        if args.optimized_attention:
            commands["ours"].append("--optimized-attention")
        for pair in range(args.pairs):
            for backend in (["ours","omlx"] if pair % 2 == 0 else ["omlx","ours"]):
                port = ports[backend]
                log = Path(".benchmark-tools") / f"paired-{backend}.log"
                log.parent.mkdir(exist_ok=True)
                with server(commands[backend], port, log):
                    measure(port, path.name, "The capital of France is", 8)
                    if args.warm_shapes:
                        for prompt in CASES.values():
                            measure(port, path.name, prompt, 4)
                    for case, prompt in CASES.items():
                        data = measure(port, path.name, prompt, 128)
                        print(json.dumps(dict(pair=pair, backend=backend, case=case,
                                              warm_shapes=args.warm_shapes,
                                              metal_conv=args.metal_conv,
                                              compile_conv=args.compile_conv,
                                              fused_head=args.fused_head,
                                              upstream_long=args.upstream_long,
                                              dflash=bool(args.dflash),
                                              wire_weights=args.wire_weights,
                                              stream_batch=args.stream_batch,
                                              optimized_attention=args.optimized_attention,
                                              **data)),
                              file=results, flush=True)


if __name__ == "__main__":
    main()
