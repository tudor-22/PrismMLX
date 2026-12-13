"""vLLM-style local serving entry point for PrismMLX."""
import argparse
import os
from pathlib import Path

from benchmarks.completion_endpoint import serve


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="prismmlx serve",
        description="Serve a supported local model through an OpenAI-compatible API.")
    parser.add_argument("model", type=Path, help="local MLX model directory")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--api-key", default=os.environ.get("PRISM_API_KEY"))
    parser.add_argument("--served-model-name")
    parser.add_argument("--max-model-len", type=int)
    parser.add_argument("--max-num-seqs", type=int, default=1)
    parser.add_argument("--draft-model", type=Path,
                        help="LFM3 DFlash drafter directory")
    parser.add_argument("--no-speculation", action="store_true")
    parser.add_argument("--prefill-chunk", type=int, default=256)
    parser.add_argument("--pipeline", action=argparse.BooleanOptionalAction,
                        default=True)
    parser.add_argument("--compile-conv", action="store_true")
    parser.add_argument("--optimized-attention", action="store_true")
    parser.add_argument("--upstream-long", action="store_true")
    parser.add_argument("--table-rope", action=argparse.BooleanOptionalAction,
                        default=True)
    parser.add_argument("--wire-weights", action=argparse.BooleanOptionalAction,
                        default=True)
    parser.add_argument("--stream-interval", type=int, default=1)
    parser.add_argument("--no-webui", action="store_true")
    args = parser.parse_args(argv)
    if args.max_num_seqs != 1:
        parser.error("PrismMLX currently supports --max-num-seqs 1")
    if args.prefill_chunk < 1 or args.stream_interval < 1:
        parser.error("prefill chunk and stream interval must be positive")
    if args.host not in {"127.0.0.1", "localhost", "::1"} and not args.api_key:
        parser.error("--api-key is required for non-loopback binding")
    if not args.model.is_dir():
        parser.error(f"model directory does not exist: {args.model}")
    draft = None if args.no_speculation else args.draft_model
    try:
        serve(
            args.model,
            args.port,
            False,
            args.table_rope,
            args.prefill_chunk,
            args.pipeline,
            False,
            compile_conv=args.compile_conv,
            upstream_long=args.upstream_long,
            dflash_path=draft,
            wire_weights=args.wire_weights,
            stream_batch=args.stream_interval,
            optimized_attention=args.optimized_attention,
            host=args.host,
            api_key=args.api_key,
            served_model_name=args.served_model_name,
            max_model_len=args.max_model_len,
        )
    except KeyboardInterrupt:
        print("INFO Application shutdown complete")


if __name__ == "__main__":
    main()
