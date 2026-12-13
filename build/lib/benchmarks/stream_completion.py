"""Measure client-visible first text, total latency and server-reported token counts."""
import argparse
import hashlib
import json
import os
from time import perf_counter
from urllib.request import Request, urlopen


def measure(port, model, prompt, limit):
    headers = {"Content-Type": "application/json"}
    if api_key := os.environ.get("OMLX_API_KEY"):
        headers["Authorization"] = f"Bearer {api_key}"
    request = Request(f"http://127.0.0.1:{port}/v1/completions",
                      data=json.dumps(dict(prompt=prompt, model=model, max_tokens=limit,
                                           temperature=0, repetition_penalty=1, stream=True,
                                           stream_options={"include_usage": True})).encode(),
                      headers=headers)
    first = last = usage = None
    chunks = []
    engine_stats = {}
    done = False
    start = perf_counter()
    with urlopen(request, timeout=180) as response:
        for line in response:
            if not line.startswith(b"data:"):
                continue
            value = line[5:].strip()
            if value == b"[DONE]":
                done = True
                break
            event = json.loads(value)
            for choice in event.get("choices", []):
                if text := choice.get("text"):
                    last = perf_counter()
                    if first is None:
                        first = last
                    chunks.append(text)
            usage = event.get("usage") or usage
            if event.get("mtplx_stats"):
                engine_stats.update({key: event["mtplx_stats"][key] for key in
                    ("prefill_tok_s", "decode_tok_s", "ttft_s", "cached_tokens", "new_prefill_tokens",
                     "peak_memory_bytes", "accepted_by_depth", "drafted_by_depth", "effective_max_tokens")
                    if key in event["mtplx_stats"]})
            if event.get("engine_stats"):
                engine_stats.update(event["engine_stats"])
    end = perf_counter()
    if not done or usage is None:
        raise RuntimeError("incomplete stream or missing token counts")
    text = "".join(chunks)
    return dict(ttft_ms=None if first is None else (first-start)*1000, total_seconds=end-start,
                last_text_seconds=None if last is None else last-start, usage=usage, output=text, engine_stats=engine_stats,
                prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", type=int)
    parser.add_argument("model")
    parser.add_argument("prompt")
    parser.add_argument("--limit", type=int, default=128)
    args = parser.parse_args()
    print(json.dumps(measure(args.port, args.model, args.prompt, args.limit)))
