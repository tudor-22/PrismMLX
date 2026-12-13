"""Summarize paired KL changes, resampling evaluation records within each source."""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path
from statistics import quantiles


def summary(results, provenance):
    control, fitted = [json.loads(line) for line in results.read_text().splitlines()]
    if control["corpus_sha256"] != fitted["corpus_sha256"] or control["teacher"] != fitted["teacher"]:
        raise ValueError("incompatible comparison")
    records = [r for r in json.loads(provenance.read_text()) if r["sample"] == "evaluation"]
    groups = defaultdict(list)
    for sample, baseline, trial in zip(records, control["records"], fitted["records"], strict=True):
        if baseline["tokens"] != trial["tokens"]:
            raise ValueError("different example lengths")
        groups[sample["dataset"]].append((baseline["kl_sum"], trial["kl_sum"], trial["tokens"]))

    def metrics(rows):
        a, b, n = map(sum, zip(*rows))
        return dict(tokens=n, uniform_kl=a/n, fitted_kl=b/n, relative_reduction=(a-b)/a)

    rng = random.Random(748)
    estimates = []
    for _ in range(10000):
        sample = [row for group in groups.values() for row in rng.choices(group, k=len(group))]
        estimates.append(metrics(sample)["relative_reduction"])
    intervals = quantiles(estimates, n=40, method="inclusive")
    return dict(overall=metrics([r for g in groups.values() for r in g]),
                sources={name: metrics(rows) for name, rows in groups.items()},
                relative_kl_reduction_bootstrap_95=[intervals[0], intervals[-1]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("provenance", type=Path)
    args = parser.parse_args()
    print(json.dumps(summary(args.results, args.provenance), indent=2))
