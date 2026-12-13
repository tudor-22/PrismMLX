"""Summarize PrismMLX real-world results paired against oMLX and Ollama."""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path
from statistics import median


def _interval(values, seed=42):
    rng = random.Random(seed)
    samples = sorted(
        median(rng.choices(values, k=len(values))) for _ in range(10000))
    return samples[249], samples[9749]


def _decode_tps(row, backend):
    if backend == "omlx":
        return row["usage"]["generation_tokens_per_second"]
    return row["engine_stats"]["decode_tok_s"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.results.read_text().splitlines()]
    pairs = defaultdict(dict)
    for row in rows:
        pairs[(row["case"], row["pair"])][row["backend"]] = row
    cases = list(dict.fromkeys(case for case, _ in pairs))
    indices = sorted({pair for _, pair in pairs})

    for case in cases:
        values = [pairs[(case, index)] for index in indices]
        times = {
            backend: [row[backend]["total_seconds"] for row in values]
            for backend in ("ours", "omlx", "ollama")
        }
        ratios = {
            backend: [other / ours for other, ours in
                      zip(times[backend], times["ours"])]
            for backend in ("omlx", "ollama")
        }
        tokens_per_second = {
            backend: [_decode_tps(row[backend], backend) for row in values]
            for backend in ("ours", "omlx", "ollama")
        }
        tps_ratios = {
            backend: [ours / other for ours, other in
                      zip(tokens_per_second["ours"], tokens_per_second[backend])]
            for backend in ("omlx", "ollama")
        }
        print(json.dumps({
            "case": case,
            "median_seconds": {name: median(value) for name, value in times.items()},
            "median_decode_tokens_per_second": {
                name: median(value) for name, value in tokens_per_second.items()
            },
            "wall_time_speed_vs": {
                name: {"median": median(value), "bootstrap_95": _interval(value)}
                for name, value in ratios.items()
            },
            "tokens_per_second_ratio": {
                name: {"median": median(value), "bootstrap_95": _interval(value)}
                for name, value in tps_ratios.items()
            },
        }))

    for backend in ("omlx", "ollama"):
        ratios = []
        for index in indices:
            ours = sum(pairs[(case, index)]["ours"]["total_seconds"] for case in cases)
            other = sum(
                pairs[(case, index)][backend]["total_seconds"] for case in cases)
            ratios.append(other / ours)
        tps_ratios = [
            _decode_tps(pairs[(case, index)]["ours"], "ours")
            / _decode_tps(pairs[(case, index)][backend], backend)
            for index in indices for case in cases
        ]
        all_tps = {
            name: [_decode_tps(pairs[(case, index)][name], name)
                   for index in indices for case in cases]
            for name in ("ours", backend)
        }
        print(json.dumps({
            "scope": "aggregate",
            "versus": backend,
            "wall_time_speed": {
                "median": median(ratios),
                "bootstrap_95": _interval(ratios),
                "paired_ratios": ratios,
            },
            "tokens_per_second": {
                name: median(values) for name, values in all_tps.items()
            },
            "tokens_per_second_ratio": {
                "median": median(tps_ratios),
                "bootstrap_95": _interval(tps_ratios),
            },
        }))


if __name__ == "__main__":
    main()
