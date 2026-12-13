"""Single-worker OpenAI-compatible serving endpoint for PrismMLX."""
import argparse
from contextlib import nullcontext
from datetime import datetime, timezone
import hmac
from mlx_vlm.generate.common import wired_limit
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from time import perf_counter

import mlx.core as mx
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
from tokenizers.decoders import DecodeStream

from mlx_engine.runtime import generate, generate_upstream
from mlx_engine.hub import resolve_model
from mlx_engine.projections import (
    cache_rotary_tables, fuse_feed_forward, fuse_greedy_argmax, use_native_rotary,
)

def serve(path, port, native_rope, table_rope, chunk_size, pipeline, metal_conv, compile_conv=False,
          fused_head=False, upstream_long=False, dflash_path=None, fuse_qwen=False,
          qwen_mtp=False, wire_weights=False, block=False, stream_batch=1,
          optimized_attention=False, fast_readout=False, qwen_depth=3,
          qwen_adaptive=True, qwen_adaptive_policy="immediate",
          host="127.0.0.1", api_key=None, served_model_name=None,
          max_model_len=None, startup_log=True, model_label=None):
    def log(message):
        if startup_log:
            stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]
            print(f"INFO {stamp} {message}", flush=True)

    log(f"Initializing PrismMLX engine for {model_label or path}")
    if block and fuse_qwen:
        raise ValueError("fused Qwen feed-forward changes block verification token parity")
    if block:
        mx.set_cache_limit(128 * 1024**2)
    log("Loading checkpoint and validating model configuration")
    root, config = load_checkpoint(path)
    if max_model_len is not None:
        configured = int(config["max_position_embeddings"])
        if max_model_len < 1 or max_model_len > configured:
            raise ValueError(f"max-model-len must be between 1 and {configured}")
        config = {**config, "max_position_embeddings": max_model_len}
    model = text_executor(root)
    if root.model_type == "lfm3_omni":
        # The raw-completion server only consumes text. Release the unused towers
        # and packing temporaries before wiring the single resident decoder.
        root = model
        mx.clear_cache()
    if qwen_mtp or block:
        from mlx_engine.qwen_verifier import make_block_generator, make_mtp_generator
        mtp_generate = ((make_block_generator(
            root, path, fast_readout=fast_readout, depth=qwen_depth,
            adaptive_depth=qwen_adaptive, adaptive_policy=qwen_adaptive_policy))
                        if block else
                        make_mtp_generator(root, path, fast_readout=fast_readout,
                                           depth=qwen_depth))
    tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))
    model_name = served_model_name or path.name
    eos = config["eos_token_id"]
    stops = {eos} if isinstance(eos, int) else set(eos)
    fused = fuse_feed_forward(model) if config["model_type"] == "lfm3" or fuse_qwen else 0
    if compile_conv:
        fuse_decode_convolutions(model)
    elif metal_conv:
        fuse_decode_convolutions(model)
    if native_rope:
        use_native_rotary(model)
    elif table_rope:
        cache_rotary_tables(model)
    if compile_conv:
        compiled = compile_conv_layers(model)
    else:
        compiled = 0
    if fused_head:
        fuse_greedy_argmax(model)
    draft = (Lfm3BlockDraft(dflash_path, model)
             if dflash_path is not None and root.model_type == "lfm3" else None)
    mx.clear_cache()
    log(f"Model ready: {model_name}")
    log(f"Optimizations: {fused} fused layers, {compiled} compiled convolution layers")
    if draft is not None:
        log("Speculative lookup and DFlash enabled")

    class Handler(BaseHTTPRequestHandler):
        def authorized(self):
            if not api_key:
                return True
            supplied = self.headers.get("Authorization", "")
            supplied = supplied.removeprefix("Bearer ").strip()
            supplied = supplied or self.headers.get("x-api-key", "")
            return hmac.compare_digest(supplied, api_key)

        def send_json(self, status, payload):
            body = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def event(self, payload):
            self.wfile.write(b"data: " + json.dumps(payload).encode() + b"\n\n")
            self.wfile.flush()

        def do_GET(self):
            if self.path == "/health":
                self.send_json(200, {"status": "ok", "model": model_name})
                return
            if self.path == "/v1/models":
                if not self.authorized():
                    self.send_json(401, {"error": {"message": "invalid API key"}})
                    return
                self.send_json(200, {
                    "object": "list",
                    "data": [{
                        "id": model_name,
                        "object": "model",
                        "created": 0,
                        "owned_by": "prism-mlx",
                    }],
                })
                return
            self.send_error(404)

        def do_POST(self):
            if self.path != "/v1/completions":
                self.send_error(404)
                return
            if not self.authorized():
                self.send_json(401, {"error": {"message": "invalid API key"}})
                return
            size = int(self.headers.get("Content-Length", 0))
            if size < 1 or size > 1_000_000:
                self.send_error(413)
                return
            try:
                data = json.loads(self.rfile.read(size))
                if (data["model"] not in {path.name, model_name}
                        or data["temperature"] != 0
                        or data.get("repetition_penalty", 1) != 1):
                    raise ValueError("requires greedy generation")
                ids = tokenizer.encode(data["prompt"], add_special_tokens=False).ids
                limit = data["max_tokens"]
                if not ids or not 1 <= limit <= config["max_position_embeddings"]-len(ids):
                    raise ValueError("invalid lengths")
            except (KeyError, TypeError, ValueError) as error:
                self.send_error(400, str(error))
                return
            use_upstream = (upstream_long and root.model_type == "lfm3"
                            and not (qwen_mtp or block) and len(ids) >= 256)
            use_speculation = (draft is not None
                               and len(ids) < 128
                               and wants_dflash(data["prompt"]))
            use_lookup = (draft is not None and len(ids) < 128
                          and not use_speculation
                          and wants_lookup(data["prompt"]))
            stream = (mtp_generate(ids, limit, stops) if qwen_mtp or block else
                      generate_speculative(
                          model, draft, ids, limit, stops,
                          optimized_attention=optimized_attention,
                          compiled_blocks=compile_conv)
                      if use_speculation else
                      generate_lookup(
                          model, ids, limit, stops,
                          depth=lookup_depth(data["prompt"]),
                          optimized_attention=optimized_attention,
                          compiled_blocks=compile_conv)
                      if use_lookup else
                      generate_upstream(root, ids, limit, stops, chunk_size)
                      if use_upstream else
                      generate(model, ids, limit, stops, chunk_size, pipeline))
            if data.get("stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                decoder = DecodeStream(skip_special_tokens=True)
                count = 0
                pending = []
                try:
                    started = perf_counter()
                    first_token_at = last_token_at = None
                    for token in stream:
                        count += 1
                        last_token_at = perf_counter()
                        if first_token_at is None:
                            first_token_at = last_token_at
                        text = decoder.step(tokenizer, token)
                        if text:
                            pending.append(text)
                            if len(pending) >= stream_batch:
                                self.event({"choices": [{"index": 0, "text": "".join(pending), "finish_reason": None}]})
                                pending.clear()
                    if pending:
                        self.event({"choices": [{"index": 0, "text": "".join(pending), "finish_reason": None}]})
                    self.event({"choices": [{"index": 0, "text": "", "finish_reason":
                                "length" if count == limit else "stop"}]})
                    if (data.get("stream_options") or {}).get("include_usage"):
                        timings = {"cached_tokens": 0, "new_prefill_tokens": len(ids)}
                        if first_token_at is not None:
                            timings["ttft_s"] = first_token_at - started
                        if count > 1:
                            timings["decode_tok_s"] = (count-1)/(last_token_at-first_token_at)
                        self.event({"choices": [], "engine_stats": timings, "usage": {"prompt_tokens": len(ids),
                                    "completion_tokens": count, "total_tokens": len(ids)+count}})
                    self.wfile.write(b"data: [DONE]\n\n")
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
                finally:
                    stream.close()
                return
            tokens = list(stream)
            body = json.dumps({"choices": [{"text": tokenizer.decode(tokens)}],
                               "usage": {"prompt_tokens": len(ids), "completion_tokens": len(tokens)}}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    log(f"Starting PrismMLX API server on http://{host}:{port}")
    log("Application startup complete")
    residency = wired_limit(root) if wire_weights else nullcontext()
    with residency, HTTPServer((host, port), Handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="local directory or Hugging Face repository ID")
    parser.add_argument("--revision")
    parser.add_argument("--port", type=int, default=18274)
    rotary = parser.add_mutually_exclusive_group()
    rotary.add_argument("--native-rope", action="store_true")
    rotary.add_argument("--table-rope", action="store_true")
    parser.add_argument("--prefill-chunk", type=int, default=256)
    parser.add_argument("--pipeline", action="store_true")
    parser.add_argument("--metal-conv", action="store_true")
    parser.add_argument("--compile-conv", action="store_true")
    parser.add_argument("--fused-head", action="store_true")
    parser.add_argument("--upstream-long", action="store_true")
    parser.add_argument("--dflash", type=Path)
    parser.add_argument("--fuse-qwen", action="store_true")
    parser.add_argument("--qwen-mtp", action="store_true")
    parser.add_argument("--wire-weights", action="store_true")
    parser.add_argument("--block", action="store_true")
    parser.add_argument("--stream-batch", type=int, default=1)
    parser.add_argument("--optimized-attention", action="store_true")
    parser.add_argument("--fast-readout", action="store_true")
    parser.add_argument("--qwen-depth", type=int, default=3)
    parser.add_argument("--qwen-adaptive", action=argparse.BooleanOptionalAction,
                        default=True)
    parser.add_argument("--qwen-adaptive-policy",
                        choices=("immediate", "zero", "streak"),
                        default="immediate")
    args = parser.parse_args()
    if args.prefill_chunk < 1:
        parser.error("prefill chunk must be positive")
    if args.stream_batch < 1:
        parser.error("stream batch must be positive")
    if args.qwen_depth < 1:
        parser.error("Qwen speculative depth must be positive")
    try:
        model_path = resolve_model(args.model, args.revision)
    except ValueError as error:
        parser.error(str(error))
    model_label = (f"{args.model}@{args.revision}"
                   if args.revision is not None else args.model)
    serve(model_path, args.port, args.native_rope, args.table_rope, args.prefill_chunk,
          args.pipeline, args.metal_conv, args.compile_conv, args.fused_head,
          args.upstream_long, args.dflash, args.fuse_qwen, args.qwen_mtp,
          args.wire_weights, args.block, args.stream_batch,
          args.optimized_attention, args.fast_readout, args.qwen_depth,
          args.qwen_adaptive, args.qwen_adaptive_policy,
          model_label=model_label)
