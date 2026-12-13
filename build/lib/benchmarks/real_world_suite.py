"""Benchmark real-world prompts across this engine, oMLX and Ollama."""
import argparse
import hashlib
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
from urllib.request import Request, urlopen

from benchmarks.stream_completion import measure as measure_openai


CASES = {
    "customer_email": (
        "Rewrite this customer update in a calm, concise and professional tone. "
        "Do not invent facts.\n\n"
        "Draft: The migration is delayed until Friday because the old vendor lock "
        "is still active. Your exports are safe. We will send access details by 5 PM "
        "Friday and will credit one week if you want to continue."
    ),
    "incident_update": (
        "Write a two-paragraph incident update for customers. Include current impact, "
        "the mitigation underway, and the next update time. Do not speculate.\n\n"
        "Incident: API latency rose to 4 seconds after a database connection-pool "
        "exhaustion event. The pool limit has been raised and traffic is recovering."
    ),
    "meeting_actions": (
        "Turn these meeting notes into a short summary followed by action items with "
        "owners and deadlines. Preserve all dates.\n\n"
        "Notes: Maya will update the rollout checklist by Tuesday. Sam is blocked on "
        "SSO credentials and Liam will help today. The team decided to postpone the "
        "launch from March 8 to March 15."
    ),
    "invoice_json": (
        "Extract the invoice into valid JSON with keys invoice_number, vendor, currency, "
        "total, due_date, and line_items. Each line item needs description, quantity, "
        "and amount. Return only JSON.\n\n"
        "Invoice INV-2048 from Northwind Supplies, currency GBP. Due 2026-07-15. "
        "Three ergonomic chairs at 185.00 each and one standing desk at 620.00. Total 1175.00."
    ),
    "python_refactor": (
        "Refactor this Python function for readability and explain the change briefly. "
        "Preserve behavior and handle malformed rows.\n\n"
        "def total(rows):\n"
        "    x=0\n"
        "    for r in rows:\n"
        "        if r and 'amount' in r: x=x+r['amount']\n"
        "    return x"
    ),
    "sql_query": (
        "Write a PostgreSQL query returning each active customer's most recent paid "
        "invoice and include customer_id, customer_name, invoice_id, paid_at and amount. "
        "Use tables customers and invoices. Explain the ordering assumption briefly."
    ),
    "travel_plan": (
        "Plan a realistic two-day Edinburgh itinerary for a first-time visitor arriving "
        "Friday at 10 AM by train. Include one accessible indoor option, local food, "
        "walking distances, and a rainy-weather alternative. Keep it concise.\n\n"
        "Itinerary:"
    ),
    "translation": (
        "Translate the following message into natural French. Keep the product name "
        "unchanged and preserve the promised date.\n\n"
        "We have finished testing NextDesk 3.2. The update will be available on 24 June. "
        "Please back up your work before installing it."
    ),
    "product_choice": (
        "Compare these options for a small design studio and recommend one. Return a "
        "compact table with cost, noise, repairability and laptop compatibility, then a "
        "short recommendation.\n\n"
        "Option A: 27-inch 5K display, 399 GBP equivalent, 32 dB, 6/10 repairability, "
        "works with USB-C laptops. Option B: 27-inch 4K display, 299 GBP equivalent, "
        "28 dB, 8/10 repairability, works with USB-C and HDMI laptops."
    ),
    "sales_analysis": (
        "Analyze this weekly sales data. Report the total, week-over-week change, best "
        "day and one cautious recommendation. Show the arithmetic.\n\n"
        "Week 1: 120, 150, 135, 160, 190, 210, 170.\n"
        "Week 2: 130, 145, 150, 155, 220, 260, 240."
    ),
}


def _wait_for_port(port, process, deadline):
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("engine exited during startup")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return
        except OSError:
            time.sleep(0.25)
    raise RuntimeError("engine readiness timeout")


@contextmanager
def server(command, port, log_path, env=None):
    with socket.socket() as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        probe.bind(("127.0.0.1", port))
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("ab") as log:
        process = subprocess.Popen(
            command, stdout=log, stderr=subprocess.STDOUT,
            env={**os.environ, **(env or {})})
        try:
            _wait_for_port(port, process, time.monotonic() + 240)
            yield
        finally:
            if process.poll() is None:
                process.send_signal(signal.SIGINT)
                try:
                    process.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def measure_ollama(port, prompt, limit):
    started = time.perf_counter()
    request = Request(
        f"http://127.0.0.1:{port}/api/generate",
        data=json.dumps({
            "model": "lfm3:latest",
            "prompt": prompt,
            "stream": True,
            "raw": True,
            "think": False,
            "keep_alive": "10m",
            "options": {
                "temperature": 0,
                "seed": 0,
                "num_predict": limit,
                "num_ctx": 4096,
            },
        }).encode(),
        headers={"Content-Type": "application/json"},
    )
    chunks = []
    first = None
    final = None
    with urlopen(request, timeout=300) as response:
        for line in response:
            if not line.strip():
                continue
            event = json.loads(line)
            text = event.get("response", "")
            if text:
                first = first or time.perf_counter()
                chunks.append(text)
            if event.get("done"):
                final = event
    ended = time.perf_counter()
    if final is None:
        raise RuntimeError("Ollama stream did not finish")
    prompt_count = final.get("prompt_eval_count", 0)
    output_count = final.get("eval_count", 0)
    stats = {
        "ttft_s": None if first is None else first - started,
        "prompt_tok_s": (prompt_count * 1e9 / final["prompt_eval_duration"]
                         if final.get("prompt_eval_duration") else None),
        "decode_tok_s": (output_count * 1e9 / final["eval_duration"]
                         if final.get("eval_duration") else None),
        "load_s": final.get("load_duration", 0) / 1e9,
    }
    return {
        "ttft_ms": None if first is None else (first - started) * 1000,
        "total_seconds": ended - started,
        "usage": {"prompt_tokens": prompt_count, "completion_tokens": output_count},
        "output": "".join(chunks),
        "engine_stats": stats,
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--omlx", type=Path, required=True)
    parser.add_argument("--ollama", type=Path, required=True)
    parser.add_argument("--dflash", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--no-speculation", action="store_true")
    parser.add_argument("--pairs", type=int, default=5)
    parser.add_argument("--max-tokens", type=int, default=96)
    args = parser.parse_args()

    model_path = args.model.resolve()
    model_name = model_path.name
    ports = {"ours": 18574, "omlx": 18573, "ollama": 18575}
    with tempfile.TemporaryDirectory(prefix="real-world-paired-") as state, \
            args.output.open("x") as output:
        commands = {
            "ours": [
                sys.executable, "-m", "benchmarks.completion_endpoint", str(model_path),
                "--port", str(ports["ours"]), "--pipeline", "--table-rope",
                "--compile-conv", "--optimized-attention", "--upstream-long",
                "--wire-weights",
            ],
            "omlx": [
                str(args.omlx.resolve()), "serve", "--base-path", state,
                "--model-dir", str(model_path.parent), "--host", "127.0.0.1",
                "--port", str(ports["omlx"]), "--no-cache",
                "--memory-guard-gb", "3", "--headless",
            ],
            "ollama": [str(args.ollama.resolve()), "serve"],
        }
        if not args.no_speculation:
            commands["ours"].extend(["--dflash", str(args.dflash.resolve())])
        environments = {
            "ours": {},
            "omlx": {},
            "ollama": {
                "OLLAMA_HOST": f"127.0.0.1:{ports['ollama']}",
                "OLLAMA_KEEP_ALIVE": "10m",
                "OLLAMA_MAX_LOADED_MODELS": "1",
            },
        }
        order = ("ours", "omlx", "ollama")
        for pair in range(args.pairs):
            rotated = order[pair % len(order):] + order[:pair % len(order)]
            for backend in rotated:
                log = Path(".benchmark-tools") / f"real-world-{backend}.log"
                with server(commands[backend], ports[backend], log, environments[backend]):
                    if backend == "ollama":
                        warm = measure_ollama(ports[backend], "A red apple is", 8)
                    else:
                        warm = measure_openai(
                            ports[backend], model_name, "A red apple is", 8)
                    for case, prompt in CASES.items():
                        if backend == "ollama":
                            result = measure_ollama(
                                ports[backend], prompt, args.max_tokens)
                        else:
                            result = measure_openai(
                                ports[backend], model_name, prompt, args.max_tokens)
                        print(json.dumps({
                            "pair": pair,
                            "backend": backend,
                            "case": case,
                            "category": case,
                            "max_tokens": args.max_tokens,
                            "warmup_ttft_ms": warm["ttft_ms"],
                            **result,
                        }), file=output, flush=True)


if __name__ == "__main__":
    main()
