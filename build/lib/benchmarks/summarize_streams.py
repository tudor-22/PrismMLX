"""Pair streaming observations by workload and engine order. Report client timing only."""
import argparse
import json
import math
import random
from pathlib import Path
from statistics import median


def summarize(path):
    groups = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        pair = groups.setdefault(row["case"], {}).setdefault(row["pair"], {})
        if row["backend"] in pair:
            raise ValueError("duplicate backend within a pair")
        pair[row["backend"]] = row
    for case, pairs in groups.items():
        timings, firsts, ratios, exact, trimmed = [], [], [], 0, 0
        for pair in pairs.values():
            ours, other = pair["ours"], pair["omlx"]
            if ours["prompt_sha256"] != other["prompt_sha256"]:
                raise ValueError("prompt mismatch")
            if any(ours["usage"][field] != other["usage"][field] for field in
                   ("prompt_tokens", "completion_tokens")):
                raise ValueError("different token counts")
            a, b = (row["output"] for row in (ours, other))
            exact += a == b
            trimmed += a.lstrip(" ") == b.lstrip(" ")
            timings.append([row["total_seconds"] for row in (ours, other)])
            firsts.append([row["ttft_ms"] for row in (ours, other)])
            ratios.append(other["total_seconds"]/ours["total_seconds"])
        rng = random.Random(42)
        interval = sorted(median(rng.choices(ratios, k=len(ratios))) for _ in range(10000))
        p95_index = math.ceil(0.95 * len(firsts)) - 1
        p95_first = [sorted(values)[p95_index] for values in zip(*firsts)]
        print(json.dumps(dict(case=case, pairs=len(pairs), exact_output_pairs=exact,
                              equal_except_leading_spaces=trimmed,
                              median_seconds_ours_omlx=list(map(median, zip(*timings))),
                              p95_first_text_ms_ours_omlx=p95_first,
                              paired_end_to_end_speed_ratio=median(ratios),
                              bootstrap_95=[interval[249], interval[9749]])))

    common_pairs = set.intersection(
        *(set(pairs) for pairs in groups.values())) if groups else set()
    aggregate = []
    for pair_id in sorted(common_pairs):
        totals = [
            sum(groups[case][pair_id][backend]["total_seconds"] for case in groups)
            for backend in ("ours", "omlx")
        ]
        aggregate.append(totals[1] / totals[0])
    if aggregate:
        rng = random.Random(42)
        interval = sorted(
            median(rng.choices(aggregate, k=len(aggregate)))
            for _ in range(10000))
        print(json.dumps(dict(scope="aggregate", cases=len(groups),
                              pairs=len(aggregate),
                              paired_end_to_end_speed_ratio=median(aggregate),
                              bootstrap_95=[interval[249], interval[9749]])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    summarize(parser.parse_args().path)
