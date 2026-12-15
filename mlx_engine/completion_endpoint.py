"""Single-worker OpenAI-compatible serving endpoint for PrismMLX."""
import argparse
from contextlib import nullcontext
from datetime import datetime, timezone
import hmac
from http import HTTPStatus
from importlib.metadata import PackageNotFoundError, version as package_version
from mlx_vlm.generate.common import wired_limit
import json
import os
import platform
import sys
import time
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
from tqdm import tqdm
from mlx_vlm.tokenizer_utils import load_tokenizer

from mlx_engine.runtime import generate, generate_upstream
from mlx_engine.hardware import is_a18_pro
from mlx_engine.hub import resolve_model
from mlx_engine.telemetry import EngineTelemetry
from mlx_engine.webui import MAX_NEW_TOKENS, WEB_PORT, start_web_ui
from mlx_engine.projections import (
    cache_rotary_tables, fuse_feed_forward, fuse_greedy_argmax, use_native_rotary,
)

DEFAULT_QWEN_08B_MTP_REPO = "guru87/Qwen3.5-0.8B-MTP"
DEFAULT_QWEN_08B_MTP_REVISION = "d9306366985d458b2a2ec1cf1d9b584b27be26b4"
DEFAULT_QWEN_CHAT_REPETITION_PENALTY = 1.08
QWEN_REPETITION_CONTEXT_SIZE = 64


def _package_version(name):
    try:
        return package_version(name)
    except PackageNotFoundError:
        return "dev"


def _format_bytes(value):
    if value >= 1024**3:
        return f"{value / 1024**3:.2f} GiB"
    if value >= 1024**2:
        return f"{value / 1024**2:.1f} MiB"
    return f"{value / 1024:.1f} KiB"


def generation_controls(data, *, is_chat, is_qwen):
    """Validate deterministic decoding and choose the model-safe chat penalty."""
    temperature = data.get("temperature", 0)
    if isinstance(temperature, bool) or temperature != 0:
        raise ValueError("requires greedy generation")

    repetition_penalty = data.get("repetition_penalty")
    if repetition_penalty is None:
        repetition_penalty = (
            DEFAULT_QWEN_CHAT_REPETITION_PENALTY
            if is_chat and is_qwen else 1.0
        )
    if (
        isinstance(repetition_penalty, bool)
        or not isinstance(repetition_penalty, (int, float))
        or not 1.0 <= float(repetition_penalty) <= 2.0
    ):
        raise ValueError("repetition_penalty must be between 1 and 2")
    if repetition_penalty != 1.0 and not is_qwen:
        raise ValueError("repetition_penalty is supported for Qwen3.5 text models")
    return float(repetition_penalty)


def serve(path, port, native_rope, table_rope, chunk_size, pipeline, metal_conv, compile_conv=False,
          fused_head=False, upstream_long=False, dflash_path=None, fuse_qwen=False,
          qwen_mtp=False, wire_weights=False, block=False, stream_batch=1,
          optimized_attention=False, fast_readout=False, qwen_depth=3,
          qwen_adaptive=True, qwen_adaptive_policy="immediate",
          host="127.0.0.1", api_key=None, served_model_name=None,
          max_model_len=None, startup_log=True, model_label=None, launch_args=None,
          web_ui=True, web_port=None, web_host="127.0.0.1", drafter_label=None,
          auto_qwen_mtp=False, qwen_mtp_path=None):
    def log(message, source="engine.py"):
        if startup_log:
            stamp = datetime.now(timezone.utc).strftime("%m-%d %H:%M:%S")
            print(f"INFO {stamp} [{source}] {message}", flush=True)

    api_version = _package_version("prismmlx")
    log(f"PrismMLX API server version {api_version}", source="api_server.py")
    log(
        f"Runtime: Python {sys.version.split()[0]}, MLX {_package_version('mlx')}, "
        f"mlx-vlm {_package_version('mlx-vlm')}, {platform.machine()}",
        source="platform.py",
    )
    if launch_args is not None:
        log(
            f"Launch configuration: {json.dumps(launch_args, sort_keys=True)}",
            source="cli_args.py",
        )
    log(f"Resolved model: {model_label or path}", source="hub.py")
    if dflash_path is not None:
        log(f"Resolved drafter: {drafter_label or dflash_path}", source="hub.py")
    weight_files = sorted(path.glob("*.safetensors"))
    weight_bytes = sum(item.stat().st_size for item in weight_files if item.is_file())
    log(
        f"Using model weights format ['*.safetensors'] "
        f"({len(weight_files)} shards, {_format_bytes(weight_bytes)})",
        source="weight_utils.py",
    )
    log("Loading checkpoint and validating model configuration", source="loader.py")
    progress = tqdm(
        total=100,
        initial=5,
        desc="Loading PrismMLX",
        unit="",
        dynamic_ncols=True,
        leave=False,
        disable=not startup_log or not sys.stderr.isatty(),
        file=sys.stderr,
        bar_format="{desc}: {percentage:3.0f}%|{bar:24}|",
    )
    progress.set_description_str("Loading PrismMLX · validating checkpoint")
    mx.reset_peak_memory()
    load_started = perf_counter()
    if block and fuse_qwen:
        raise ValueError("fused Qwen feed-forward changes block verification token parity")
    if block:
        mx.set_cache_limit(128 * 1024**2)
    root, config = load_checkpoint(path)
    progress.update(40)
    progress.set_description_str("Loading PrismMLX · reading configuration")
    if max_model_len is not None:
        configured = int(config["max_position_embeddings"])
        if max_model_len < 1 or max_model_len > configured:
            raise ValueError(f"max-model-len must be between 1 and {configured}")
        config = {**config, "max_position_embeddings": max_model_len}
    quantization = config.get("quantization_config", config.get("quantization", {}))
    quant_summary = (
        f"{quantization.get('bits')}-bit {quantization.get('mode', 'affine')} "
        f"group={quantization.get('group_size')}"
        if quantization else "unquantized"
    )
    model = text_executor(root)
    progress.update(10)
    progress.set_description_str("Loading PrismMLX · preparing executor")
    if config["model_type"] == "lfm3_omni":
        # The raw-completion server only consumes text. Release the unused towers
        # and packing temporaries before wiring the single resident decoder.
        root = model
        mx.clear_cache()
    qwen_speculative = False
    mtp_generate = None
    if qwen_mtp or block:
        from mlx_engine.qwen_verifier import (
            make_block_generator,
            make_native_mtp_generator,
        )
        if config["model_type"] != "qwen3_5_text":
            raise ValueError("Qwen MTP requires a Qwen3.5 text model")
        qwen_speculative = True
        mtp_generate = ((make_block_generator(
            root, path, fast_readout=fast_readout, depth=qwen_depth,
            adaptive_depth=qwen_adaptive, adaptive_policy=qwen_adaptive_policy))
                        if block else
                        make_native_mtp_generator(
                            root, path, prefill_step_size=chunk_size,
                            draft_path=qwen_mtp_path))
    elif auto_qwen_mtp and config["model_type"] == "qwen3_5_text":
        try:
            from mlx_engine.qwen_verifier import make_native_mtp_generator
            mtp_generate = make_native_mtp_generator(
                root, path, prefill_step_size=chunk_size)
            qwen_speculative = True
        except (FileNotFoundError, KeyError, ValueError) as error:
            mtp_generate = None
            if int(config.get("hidden_size", 0)) == 1024:
                try:
                    automatic_path = resolve_model(
                        DEFAULT_QWEN_08B_MTP_REPO,
                        DEFAULT_QWEN_08B_MTP_REVISION,
                    )
                    mtp_generate = make_native_mtp_generator(
                        root, path, prefill_step_size=chunk_size,
                        draft_path=automatic_path)
                    qwen_speculative = True
                    log(
                        f"Resolved native Qwen MTP head: "
                        f"{DEFAULT_QWEN_08B_MTP_REPO}@{DEFAULT_QWEN_08B_MTP_REVISION[:12]}",
                        source="hub.py",
                    )
                except (OSError, ValueError) as automatic_error:
                    log(f"Qwen MTP unavailable; using target decoding: {automatic_error}")
            else:
                log(f"Qwen MTP unavailable; using target decoding: {error}")
    if qwen_speculative:
        mx.set_cache_limit(128 * 1024**2)
    tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))
    chat_tokenizer = load_tokenizer(path)
    progress.update(10)
    progress.set_description_str("Loading PrismMLX · loading tokenizers")
    model_name = served_model_name or path.name
    eos = config["eos_token_id"]
    stops = {eos} if isinstance(eos, int) else set(eos)
    is_lfm = config["model_type"] == "lfm3"
    qwen_profile = config["model_type"] == "qwen3_5_text" and optimized_attention
    fused = fuse_feed_forward(model) if is_lfm or fuse_qwen or qwen_profile else 0
    if compile_conv and is_lfm:
        fuse_decode_convolutions(model)
    elif metal_conv and is_lfm:
        fuse_decode_convolutions(model)
    if native_rope and is_lfm:
        use_native_rotary(model)
    elif table_rope and is_lfm:
        cache_rotary_tables(model)
    if compile_conv and is_lfm:
        compiled = compile_conv_layers(model)
    else:
        compiled = 0
    greedy_head = fuse_greedy_argmax(model) if (
        fused_head or (qwen_profile and model.model_type == "qwen3_5_text")
    ) else False
    draft = (Lfm3BlockDraft(dflash_path, model)
             if dflash_path is not None and is_lfm else None)
    if draft is not None and not greedy_head:
        greedy_head = fuse_greedy_argmax(model)
    progress.update(15)
    progress.set_description_str("Loading PrismMLX · applying optimizations")
    mx.clear_cache()
    progress.update(15)
    progress.set_description_str("Loading PrismMLX · warming model")
    mx.eval(list(model.parameters().values()))
    mx.synchronize()
    progress.update(5)
    progress.close()
    load_seconds = perf_counter() - load_started
    model_memory = mx.get_active_memory()
    peak_memory = mx.get_peak_memory()
    log(
        f"Model configuration: type={config.get('model_type')}, "
        f"max_model_len={config.get('max_position_embeddings')}, "
        f"layers={config.get('num_hidden_layers', 'n/a')}, "
        f"hidden_size={config.get('hidden_size', 'n/a')}, "
        f"quantization={quant_summary}",
        source="config.py",
    )
    log(
        f"Model loading and initialization took {load_seconds:.2f} seconds",
        source="loader.py",
    )
    log(
        f"Model memory: {_format_bytes(model_memory)} resident, "
        f"{_format_bytes(peak_memory)} MLX peak",
        source="memory.py",
    )
    if fused:
        log(f"Optimization: {fused} layers use fused feed-forward projections")
    if compile_conv and is_lfm:
        log(f"Optimization: {compiled} convolution layers compiled")
    elif metal_conv:
        log("Optimization: LFM3 Metal convolution path enabled")
    if table_rope and is_lfm:
        log("Optimization: common rotary positions cached")
    if native_rope:
        log("Optimization: native rotary layout enabled")
    if pipeline:
        log("Optimization: one-token host pipeline enabled")
    if optimized_attention and is_lfm:
        log("Optimization: short-attention projections fused")
    elif qwen_profile:
        log("Optimization: Qwen3.5 A18 profile enabled")
    if greedy_head:
        log("Optimization: fused greedy vocabulary readout")
    if draft is not None and draft.linear_bits is not None:
        if draft.mlp_bits == draft.linear_bits:
            log(f"Optimization: DFlash linear weights use {draft.linear_bits}-bit affine storage")
        else:
            log(
                f"Optimization: DFlash uses {draft.linear_bits}-bit context/attention "
                f"and {draft.mlp_bits}-bit MLP affine storage"
            )
    if upstream_long:
        log("Optimization: long-prompt generation path enabled")
    if qwen_speculative:
        log("Optimization: native Qwen MTP shared-KV drafter enabled")
    if draft is not None:
        log("Optimization: exact speculative lookup and DFlash enabled")
    log(f"Model ready: {model_name}", source="engine.py")

    routes = (
        ("GET", "/"),
        ("POST", "/v1/chat/completions"),
        ("POST", "/v1/completions"),
        ("GET", "/v1/models"),
        ("GET", "/health"),
    )
    for method, route in routes:
        log(f"Route: {route}, Methods: {method}", source="router.py")
    service_info = {
        "service": "PrismMLX",
        "version": api_version,
        "status": "ok",
        "model": model_name,
        "routes": [{"path": route, "method": method} for method, route in routes],
    }
    telemetry = EngineTelemetry(
        log, config["max_position_embeddings"], enabled=startup_log)
    prefix_cache = {}

    class Handler(BaseHTTPRequestHandler):
        def log_request(self, code="-", size="-"):
            try:
                phrase = HTTPStatus(int(code)).phrase
            except (TypeError, ValueError):
                phrase = ""
            client = f"{self.client_address[0]}:{self.client_address[1]}"
            print(
                f'INFO:     {client} - "{self.requestline}" {code} {phrase}'.rstrip(),
                flush=True,
            )

        def log_message(self, format, *args):
            print(f"INFO:     {self.client_address[0]} - {format % args}", flush=True)

        def send_error(self, code, message=None, explain=None):
            try:
                super().send_error(code, message=message, explain=explain)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def authorized(self):
            if not api_key:
                return True
            supplied = self.headers.get("Authorization", "")
            supplied = supplied.removeprefix("Bearer ").strip()
            supplied = supplied or self.headers.get("x-api-key", "")
            return hmac.compare_digest(supplied, api_key)

        def send_json(self, status, payload):
            body = json.dumps(payload).encode()
            try:
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def event(self, payload):
            self.wfile.write(b"data: " + json.dumps(payload).encode() + b"\n\n")
            self.wfile.flush()

        def do_GET(self):
            if self.path == "/":
                self.send_json(200, service_info)
                return
            if self.path == "/health":
                self.send_json(200, {
                    "status": "ok",
                    "model": model_name,
                    "version": api_version,
                })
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
            is_chat = self.path == "/v1/chat/completions"
            if self.path not in {"/v1/completions", "/v1/chat/completions"}:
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
                if data["model"] not in {path.name, model_name}:
                    raise ValueError("unknown model")
                is_qwen = config["model_type"] == "qwen3_5_text"
                repetition_penalty = generation_controls(
                    data, is_chat=is_chat, is_qwen=is_qwen)
                if is_chat:
                    messages = data["messages"]
                    if not isinstance(messages, list) or not messages:
                        raise ValueError("messages must be a non-empty list")
                    for message in messages:
                        if (not isinstance(message, dict)
                                or message.get("role") not in {"system", "user", "assistant"}
                                or not isinstance(message.get("content"), str)):
                            raise ValueError("unsupported chat message")
                    template_kwargs = dict(data.get("chat_template_kwargs") or {})
                    template_kwargs.setdefault("enable_thinking", False)
                    prompt = chat_tokenizer.apply_chat_template(
                        messages,
                        tokenize=False,
                        add_generation_prompt=True,
                        **template_kwargs,
                    )
                    routing_prompt = next(
                        (message["content"] for message in reversed(messages)
                         if message["role"] == "user"),
                        "",
                    )
                    ids = tokenizer.encode(prompt, add_special_tokens=False).ids
                    remaining = config["max_position_embeddings"] - len(ids)
                    requested_limit = data.get("max_tokens", data.get("max_completion_tokens"))
                    limit = (min(MAX_NEW_TOKENS, remaining) if requested_limit is None
                             else requested_limit)
                else:
                    prompt = data["prompt"]
                    if not isinstance(prompt, str):
                        raise ValueError("prompt must be a string")
                    routing_prompt = prompt
                    ids = tokenizer.encode(prompt, add_special_tokens=False).ids
                    limit = data["max_tokens"]
                    remaining = config["max_position_embeddings"] - len(ids)
                if not ids or not 1 <= limit <= remaining:
                    raise ValueError("invalid lengths")
            except (KeyError, TypeError, ValueError) as error:
                self.send_error(400, str(error))
                return
            use_speculation = (draft is not None
                               and len(ids) < 128
                               and wants_dflash(routing_prompt))
            use_lookup = (draft is not None and len(ids) < 128
                          and not use_speculation
                          and wants_lookup(routing_prompt))
            cached_state = prefix_cache.pop("state", None)
            cached_match = None
            if is_chat and model.model_type == "lfm3" and cached_state is not None:
                previous_cache, previous_tokens = cached_state
                matched = len(previous_tokens)
                if (0 < matched < len(ids)
                        and ids[:matched] == previous_tokens):
                    cached_match = (previous_cache, previous_tokens)
            use_upstream = (
                upstream_long
                and is_lfm
                and not qwen_speculative
                and len(ids) >= 256
                and cached_match is None
            )
            cache_eligible = (
                model.model_type == "lfm3"
                and not (qwen_speculative or use_speculation or use_upstream)
            )
            generation_cache = None
            cached_prefix = ()
            input_ids = ids
            cache_sink = None
            if is_chat and cache_eligible:
                cache_sink = []
                if cached_match is not None:
                    generation_cache, cached_prefix = cached_match
                    input_ids = ids[len(cached_prefix):]
            reused_tokens = len(ids) - len(input_ids)
            use_penalized_qwen = is_qwen and repetition_penalty != 1.0
            stream = (generate_upstream(
                          root, ids, limit, stops, chunk_size,
                          repetition_penalty=repetition_penalty,
                          repetition_context_size=QWEN_REPETITION_CONTEXT_SIZE)
                      if use_penalized_qwen else
                      mtp_generate(ids, limit, stops) if qwen_speculative else
                      generate_speculative(
                          model, draft, ids, limit, stops,
                          optimized_attention=optimized_attention,
                          compiled_blocks=compile_conv)
                      if use_speculation else
                      generate_lookup(
                          model, input_ids, limit, stops,
                          depth=lookup_depth(routing_prompt),
                          minimum_width=6 if is_chat else 4,
                          optimized_attention=optimized_attention,
                          compiled_blocks=compile_conv,
                          cache=generation_cache,
                          cached_tokens=cached_prefix,
                          cache_sink=cache_sink)
                      if use_lookup else
                      generate_upstream(root, ids, limit, stops, chunk_size)
                      if use_upstream else
                      generate(
                          model,
                          input_ids,
                          limit,
                          stops,
                          chunk_size,
                          pipeline,
                          cache=generation_cache,
                          cached_tokens=cached_prefix,
                          cache_sink=cache_sink,
                      ))
            request_id = telemetry.begin_request(len(ids), limit)
            created = int(time.time())
            response_id = (f"chatcmpl-{os.getpid()}-{request_id}"
                           if is_chat else
                           f"cmpl-{os.getpid()}-{request_id}")
            if data.get("stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "close")
                self.end_headers()
                self.close_connection = True
                decoder = DecodeStream(skip_special_tokens=True)
                count = 0
                pending = []
                try:
                    if is_chat:
                        self.event({
                            "id": response_id,
                            "object": "chat.completion.chunk",
                            "created": created,
                            "model": model_name,
                            "choices": [{
                                "index": 0,
                                "delta": {"role": "assistant"},
                                "finish_reason": None,
                            }],
                        })
                    started = perf_counter()
                    first_token_at = last_token_at = None
                    for token in stream:
                        telemetry.record_token()
                        count += 1
                        last_token_at = perf_counter()
                        if first_token_at is None:
                            first_token_at = last_token_at
                        text = decoder.step(tokenizer, token)
                        if text:
                            pending.append(text)
                            if len(pending) >= stream_batch:
                                content = "".join(pending)
                                if is_chat:
                                    self.event({
                                        "id": response_id,
                                        "object": "chat.completion.chunk",
                                        "created": created,
                                        "model": model_name,
                                        "choices": [{
                                            "index": 0,
                                            "delta": {"content": content},
                                            "finish_reason": None,
                                        }],
                                    })
                                else:
                                    self.event({"choices": [{
                                        "index": 0,
                                        "text": content,
                                        "finish_reason": None,
                                    }]})
                                pending.clear()
                    if pending:
                        content = "".join(pending)
                        if is_chat:
                            self.event({
                                "id": response_id,
                                "object": "chat.completion.chunk",
                                "created": created,
                                "model": model_name,
                                "choices": [{
                                    "index": 0,
                                    "delta": {"content": content},
                                    "finish_reason": None,
                                }],
                            })
                        else:
                            self.event({"choices": [{
                                "index": 0,
                                "text": content,
                                "finish_reason": None,
                            }]})
                    finish_reason = "length" if count == limit else "stop"
                    if is_chat:
                        self.event({
                            "id": response_id,
                            "object": "chat.completion.chunk",
                            "created": created,
                            "model": model_name,
                            "choices": [{
                                "index": 0,
                                "delta": {},
                                "finish_reason": finish_reason,
                            }],
                        })
                    else:
                        self.event({"choices": [{
                            "index": 0,
                            "text": "",
                            "finish_reason": finish_reason,
                        }]})
                    if (data.get("stream_options") or {}).get("include_usage"):
                        timings = {
                            "cached_tokens": reused_tokens,
                            "new_prefill_tokens": len(input_ids),
                        }
                        if first_token_at is not None:
                            timings["ttft_s"] = first_token_at - started
                        if count > 1:
                            timings["decode_tok_s"] = (count-1)/(last_token_at-first_token_at)
                        usage_event = {
                            "id": response_id,
                            "object": ("chat.completion.chunk"
                                       if is_chat else "text_completion"),
                            "created": created,
                            "model": model_name,
                            "choices": [],
                            "engine_stats": timings,
                            "usage": {
                                "prompt_tokens": len(ids),
                                "completion_tokens": count,
                                "total_tokens": len(ids)+count,
                            },
                        }
                        self.event(usage_event)
                    self.wfile.write(b"data: [DONE]\n\n")
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
                finally:
                    stream.close()
                    if cache_sink:
                        cached_cache, cached_tokens = cache_sink[0]
                        prefix_cache["state"] = (cached_cache, cached_tokens)
                    telemetry.finish_request(request_id)
                return
            tokens = []
            try:
                for token in stream:
                    telemetry.record_token()
                    tokens.append(token)
            finally:
                stream.close()
                if cache_sink:
                    cached_cache, cached_tokens = cache_sink[0]
                    prefix_cache["state"] = (cached_cache, cached_tokens)
                telemetry.finish_request(request_id)
            text = tokenizer.decode(tokens)
            finish_reason = "length" if len(tokens) == limit else "stop"
            usage = {
                "prompt_tokens": len(ids),
                "completion_tokens": len(tokens),
                "total_tokens": len(ids) + len(tokens),
            }
            if is_chat:
                payload = {
                    "id": response_id,
                    "object": "chat.completion",
                    "created": created,
                    "model": model_name,
                    "choices": [{
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": text.strip(),
                        },
                        "finish_reason": finish_reason,
                    }],
                    "usage": usage,
                }
            else:
                payload = {
                    "id": response_id,
                    "object": "text_completion",
                    "created": created,
                    "model": model_name,
                    "choices": [{
                        "index": 0,
                        "text": text,
                        "finish_reason": finish_reason,
                    }],
                    "usage": usage,
                }
            self.send_json(200, payload)

    residency = wired_limit(root) if wire_weights else nullcontext()
    with residency:
        with HTTPServer((host, port), Handler) as server:
            log(f"Started server process [{os.getpid()}]", source="server.py")
            log("Waiting for application startup", source="server.py")
            telemetry.start()
            interface = None
            try:
                if web_ui:
                    selected_port = web_port
                    if selected_port is None:
                        selected_port = int(os.environ.get("PRISMMLX_WEB_PORT", WEB_PORT))
                    if not 0 <= selected_port <= 65535:
                        raise ValueError("PrismMLX web port must be between 0 and 65535")
                    interface = start_web_ui(
                        host,
                        server.server_address[1],
                        model_name,
                        api_key=api_key,
                        host=web_host,
                        port=selected_port,
                        max_model_len=config["max_position_embeddings"],
                        log=lambda message: log(message, source="webui.py"),
                    )
                    service_info["web_ui"] = interface.url
                    log(
                        f"Web interface: {interface.url} (model: {model_name})",
                        source="webui.py",
                    )
                log("Application startup complete", source="server.py")
                log(f"Running on http://{host}:{port} (Press CTRL+C to quit)", source="server.py")
                server.serve_forever()
            except KeyboardInterrupt:
                log("Application shutdown complete", source="server.py")
            finally:
                if interface is not None:
                    interface.close()
                telemetry.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    a18_profile = is_a18_pro()
    parser.add_argument("model", help="local directory or Hugging Face repository ID")
    parser.add_argument("--revision")
    parser.add_argument("--port", type=int, default=18274)
    rotary = parser.add_mutually_exclusive_group()
    rotary.add_argument("--native-rope", action="store_true")
    rotary.add_argument("--table-rope", action="store_true")
    parser.add_argument("--prefill-chunk", type=int, default=256)
    parser.add_argument("--pipeline", action="store_true")
    parser.add_argument("--metal-conv", action="store_true")
    parser.add_argument(
        "--compile-conv",
        action=argparse.BooleanOptionalAction,
        default=a18_profile)
    parser.add_argument("--fused-head", action="store_true")
    parser.add_argument("--upstream-long", action="store_true")
    parser.add_argument("--dflash", type=Path)
    parser.add_argument("--fuse-qwen", action="store_true")
    parser.add_argument("--qwen-mtp", action="store_true")
    parser.add_argument("--wire-weights", action="store_true")
    parser.add_argument("--block", action="store_true")
    parser.add_argument("--stream-batch", type=int, default=1)
    parser.add_argument(
        "--optimized-attention",
        action=argparse.BooleanOptionalAction,
        default=a18_profile)
    parser.add_argument("--fast-readout", action="store_true")
    parser.add_argument("--qwen-depth", type=int, default=3)
    parser.add_argument("--qwen-adaptive", action=argparse.BooleanOptionalAction,
                        default=True)
    parser.add_argument("--qwen-adaptive-policy",
                        choices=("immediate", "zero", "streak"),
                        default="immediate")
    parser.add_argument("--no-webui", action="store_true",
                        help="do not start the local web interface on port 9134")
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
          model_label=model_label, web_ui=not args.no_webui)
