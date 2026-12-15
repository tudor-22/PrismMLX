"""Local serving entry point for PrismMLX."""
import argparse
import os

from mlx_engine.completion_endpoint import serve
from mlx_engine.hardware import is_a18_pro
from mlx_engine.hub import resolve_model


def main(argv=None):
    a18_profile = is_a18_pro()
    parser = argparse.ArgumentParser(
        prog="prism-mlx serve",
        description="Serve a supported model through an OpenAI-compatible API.")
    parser.add_argument(
        "model", help="local MLX model directory or Hugging Face repository ID")
    parser.add_argument("--revision", help="Hugging Face branch, tag or commit")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--api-key", default=os.environ.get("PRISM_API_KEY"))
    parser.add_argument("--served-model-name")
    parser.add_argument("--max-model-len", type=int)
    parser.add_argument("--max-num-seqs", type=int, default=1)
    parser.add_argument(
        "--draft-model",
        help="local LFM3 DFlash drafter directory or Hugging Face repository ID")
    parser.add_argument(
        "--draft-revision",
        help="Hugging Face branch, tag or commit for --draft-model")
    parser.add_argument("--no-speculation", action="store_true")
    parser.add_argument("--prefill-chunk", type=int, default=256)
    parser.add_argument("--pipeline", action=argparse.BooleanOptionalAction,
                        default=True)
    parser.add_argument(
        "--compile-conv",
        action=argparse.BooleanOptionalAction,
        default=a18_profile,
        help="compile LFM3 convolution blocks (default: on for Apple A18 Pro)")
    parser.add_argument(
        "--optimized-attention",
        action=argparse.BooleanOptionalAction,
        default=a18_profile,
        help="fuse short attention projections (default: on for Apple A18 Pro)")
    parser.add_argument("--upstream-long", action="store_true")
    parser.add_argument(
        "--qwen-mtp",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="use the native Qwen3.5 MTP drafter (auto on Apple A18 Pro)")
    parser.add_argument(
        "--qwen-mtp-model",
        help="local MTP head directory or Hugging Face repository ID")
    parser.add_argument("--table-rope", action=argparse.BooleanOptionalAction,
                        default=True)
    parser.add_argument("--wire-weights", action=argparse.BooleanOptionalAction,
                        default=True)
    parser.add_argument("--stream-interval", type=int, default=1)
    parser.add_argument("--no-webui", action="store_true",
                        help="do not start the local web interface on port 9134")
    args = parser.parse_args(argv)
    if args.max_num_seqs != 1:
        parser.error("PrismMLX currently supports --max-num-seqs 1")
    if args.prefill_chunk < 1 or args.stream_interval < 1:
        parser.error("prefill chunk and stream interval must be positive")
    if args.host not in {"127.0.0.1", "localhost", "::1"} and not args.api_key:
        parser.error("--api-key is required for non-loopback binding")
    if args.draft_revision and (args.no_speculation or not args.draft_model):
        parser.error("--draft-revision requires --draft-model and speculation")
    if args.qwen_mtp_model and args.qwen_mtp is False:
        parser.error("--qwen-mtp-model conflicts with --no-qwen-mtp")
    try:
        model_path = resolve_model(args.model, args.revision)
    except ValueError as error:
        parser.error(str(error))
    model_label = (f"{args.model}@{args.revision}"
                   if args.revision is not None else args.model)
    draft = None
    draft_label = None
    if not args.no_speculation and args.draft_model:
        try:
            draft = resolve_model(args.draft_model, args.draft_revision)
        except ValueError as error:
            message = str(error).replace("--revision", "--draft-revision")
            parser.error(message)
        draft_label = (f"{args.draft_model}@{args.draft_revision}"
                       if args.draft_revision is not None else args.draft_model)
    qwen_mtp_path = None
    if args.qwen_mtp_model:
        try:
            qwen_mtp_path = resolve_model(args.qwen_mtp_model)
        except ValueError as error:
            parser.error(str(error))
    qwen_mtp = bool(args.qwen_mtp or qwen_mtp_path)
    auto_qwen_mtp = args.qwen_mtp is None and qwen_mtp_path is None and a18_profile
    launch_args = {
        "model": args.model,
        "revision": args.revision,
        "host": args.host,
        "port": args.port,
        "served_model_name": args.served_model_name,
        "max_model_len": args.max_model_len,
        "max_num_seqs": args.max_num_seqs,
        "draft_model": draft_label,
        "draft_revision": args.draft_revision,
        "compile_conv": args.compile_conv,
        "optimized_attention": args.optimized_attention,
        "table_rope": args.table_rope,
        "upstream_long": args.upstream_long,
        "qwen_mtp": args.qwen_mtp,
        "qwen_mtp_model": args.qwen_mtp_model,
        "auto_qwen_mtp": auto_qwen_mtp,
        "wire_weights": args.wire_weights,
        "pipeline": args.pipeline,
        "web_ui": not args.no_webui,
        "hardware_profile": "a18-pro" if a18_profile else "default",
        "api_key_configured": bool(args.api_key),
    }
    serve(
        model_path,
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
        qwen_mtp=qwen_mtp,
        auto_qwen_mtp=auto_qwen_mtp,
        qwen_mtp_path=qwen_mtp_path,
        host=args.host,
        api_key=args.api_key,
        served_model_name=args.served_model_name,
        max_model_len=args.max_model_len,
        model_label=model_label,
        launch_args=launch_args,
        drafter_label=draft_label,
        web_ui=not args.no_webui,
    )


if __name__ == "__main__":
    main()
