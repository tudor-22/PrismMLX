"""Runtime request telemetry for the PrismMLX serving loop."""
import os
import threading
from time import perf_counter

import mlx.core as mx


def gib(value):
    return value / 1024**3


class EngineTelemetry:
    """Track single-worker request progress and emit periodic engine stats."""

    def __init__(self, log, max_context, enabled=True):
        self.log = log
        self.max_context = max(1, int(max_context))
        self.enabled = enabled
        self.interval = float(os.environ.get("PRISMMLX_LOG_INTERVAL", "10"))
        if self.interval <= 0:
            raise ValueError("PRISMMLX_LOG_INTERVAL must be positive")
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.thread = None
        self.sequence = 0
        self.running = 0
        self.waiting = 0
        self.prompt_tokens = 0
        self.generated_tokens = 0
        self.max_tokens = 0
        self.started_at = None
        self.first_token_at = None
        self.last_token_at = None

    def start(self):
        if not self.enabled:
            return
        self.thread = threading.Thread(
            target=self._periodic_log, name="prismmlx-telemetry", daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join(timeout=self.interval + 1)

    def begin_request(self, prompt_tokens, max_tokens):
        with self.lock:
            self.sequence += 1
            request_id = self.sequence
            self.running = 1
            self.waiting = 0
            self.prompt_tokens = prompt_tokens
            self.generated_tokens = 0
            self.max_tokens = max_tokens
            self.started_at = perf_counter()
            self.first_token_at = None
            self.last_token_at = None
        self.log(
            f"Engine 000: Admitted request {request_id}: "
            f"prompt_tokens={prompt_tokens}, max_tokens={max_tokens}",
            source="engine.py",
        )
        return request_id

    def record_token(self):
        now = perf_counter()
        with self.lock:
            if self.first_token_at is None:
                self.first_token_at = now
            self.last_token_at = now
            self.generated_tokens += 1

    def finish_request(self, request_id):
        finished_at = perf_counter()
        with self.lock:
            generated = self.generated_tokens
            prompt_rate, generation_rate = self._rates(finished_at)
            duration = finished_at - self.started_at if self.started_at else 0.0
            ttft = (self.first_token_at - self.started_at
                    if self.first_token_at is not None and self.started_at is not None
                    else 0.0)
            self.running = 0
            self.waiting = 0
        self.log(
            f"Engine 000: Request {request_id} complete: "
            f"prompt_tokens={self.prompt_tokens}, generation_tokens={generated}, "
            f"TTFT={ttft:.3f} s, prompt={prompt_rate:.1f} tokens/s, "
            f"generation={generation_rate:.1f} tokens/s, "
            f"duration={duration:.3f} s",
            source="engine.py",
        )

    def _rates(self, now):
        if self.started_at is None:
            return 0.0, 0.0
        if self.first_token_at is None:
            return 0.0, 0.0
        prompt_elapsed = max(self.first_token_at - self.started_at, 1e-9)
        prompt_rate = self.prompt_tokens / prompt_elapsed
        if self.generated_tokens > 1 and self.last_token_at is not None:
            generation_elapsed = max(
                self.last_token_at - self.first_token_at, 1e-9)
            generation_rate = (self.generated_tokens - 1) / generation_elapsed
        else:
            generation_rate = 0.0
        return prompt_rate, generation_rate

    def _periodic_log(self):
        while not self.stop_event.wait(self.interval):
            self.log(self.status_line(), source="loggers.py")

    def status_line(self):
        now = perf_counter()
        with self.lock:
            prompt_rate, generation_rate = self._rates(now)
            running = self.running
            waiting = self.waiting
            context = (self.prompt_tokens + self.generated_tokens
                       if running else 0)
            max_tokens = self.max_tokens if running else 0
            if not running:
                prompt_rate = generation_rate = 0.0
        active_memory = mx.get_active_memory()
        peak_memory = mx.get_peak_memory()
        return (
            "Engine 000: "
            f"Avg prompt throughput: {prompt_rate:.1f} tokens/s, "
            f"Avg generation throughput: {generation_rate:.1f} tokens/s, "
            f"Running: {running} reqs, Waiting: {waiting} reqs, "
            f"Context: {context}/{self.max_context} tokens, "
            f"Output budget: {max_tokens}, "
            f"MLX memory: {gib(active_memory):.2f} GiB "
            f"(peak {gib(peak_memory):.2f} GiB)"
        )
