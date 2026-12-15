"""Generate text from a supported local or Hugging Face checkpoint using MLX."""
import argparse
from pathlib import Path

import mlx.core as mx
from mlx_engine.hub import resolve_model
from mlx_engine.loading import load_checkpoint, text_executor
from mlx_engine.convolution import compile_conv_layers, fuse_decode_convolutions
from mlx_engine.dflash import (
    Lfm3BlockDraft,
    generate_lookup,
    generate_speculative,
    wants_dflash,
    wants_lookup,
    lookup_depth,
)
from tokenizers import Tokenizer

from .runtime import generate, generate_upstream
from .projections import (
    cache_rotary_tables,
    fuse_feed_forward,
    fuse_greedy_argmax,
    use_native_rotary,
)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="local directory or Hugging Face repository ID")
    parser.add_argument("--revision", help="Hugging Face branch, tag or commit")
    parser.add_argument("prompt", help="raw completion prompt")
    parser.add_argument("--max-tokens", type=int, default=64)
    parser.add_argument("--fuse-ffn", action="store_true")
    rotary = parser.add_mutually_exclusive_group()
    rotary.add_argument("--native-rope", action="store_true")
    rotary.add_argument("--table-rope", action="store_true")
    parser.add_argument("--prefill-chunk", type=int, default=256)
    parser.add_argument("--pipeline", action="store_true")
    parser.add_argument("--metal-conv", action="store_true")
    parser.add_argument("--compile-conv", action="store_true",
                        help="compile complete single-token LFM3 convolution blocks")
    parser.add_argument("--fused-head", action="store_true",
                        help="fuse LFM3 quantized vocabulary projection and greedy argmax")
    parser.add_argument("--dflash", type=Path,
                        help="LFM3 DFlash drafter for short code prompts")
    parser.add_argument("--upstream-long", action="store_true",
                        help="use mlx-vlm generation for long LFM3 prompts")
    parser.add_argument("--optimized-attention", action="store_true",
                        help="fuse short LFM3 attention projections during speculation")
    args = parser.parse_args(argv)
    if args.prefill_chunk < 1:
        parser.error("prefill chunk must be positive")
    try:
        model_path = resolve_model(args.model, args.revision)
    except ValueError as error:
        parser.error(str(error))
    root, config = load_checkpoint(model_path)
    model = text_executor(root)
    tokenizer = Tokenizer.from_file(str(model_path / "tokenizer.json"))
    ids = tokenizer.encode(args.prompt, add_special_tokens=False).ids
    if not ids or args.max_tokens < 1 or len(ids) + args.max_tokens > config["max_position_embeddings"]:
        parser.error("invalid prompt or output length")
    if config["model_type"] != "lfm3" and any(
            (args.metal_conv, args.compile_conv, args.fused_head,
             args.dflash, args.upstream_long, args.optimized_attention,
             args.table_rope, args.native_rope)):
        parser.error("the requested operator optimization is LFM3-specific")
    if args.compile_conv:
        fuse_decode_convolutions(model)
    elif args.metal_conv:
        fuse_decode_convolutions(model)
    if args.fuse_ffn and model.model_type not in {"lfm3", "qwen3_5_text"}:
        parser.error("feed-forward fusion requires LFM3 or dense Qwen3.5 text")
    if args.fuse_ffn:
        fuse_feed_forward(model)
    if args.native_rope:
        use_native_rotary(model)
    elif args.table_rope:
        cache_rotary_tables(model)
    if args.compile_conv:
        compile_conv_layers(model)
    draft = Lfm3BlockDraft(args.dflash, model) if args.dflash else None
    if args.fused_head or draft is not None:
        fuse_greedy_argmax(model)
    mx.clear_cache()
    eos = config["eos_token_id"]
    stops = {eos} if isinstance(eos, int) else set(eos)
    if draft is not None and len(ids) < 128 and wants_dflash(args.prompt):
        output = generate_speculative(
            model, draft, ids, args.max_tokens, stops,
            compiled_blocks=args.compile_conv,
            optimized_attention=args.optimized_attention)
    elif draft is not None and len(ids) < 128 and wants_lookup(args.prompt):
        output = generate_lookup(
            model, ids, args.max_tokens, stops,
            depth=lookup_depth(args.prompt),
            compiled_blocks=args.compile_conv,
            optimized_attention=args.optimized_attention)
    elif args.upstream_long and len(ids) >= 256:
        output = generate_upstream(root, ids, args.max_tokens, stops, args.prefill_chunk)
    else:
        output = generate(model, ids, args.max_tokens, stops,
                          args.prefill_chunk, args.pipeline)
    print(tokenizer.decode(list(output)))


if __name__ == "__main__":
    main()
