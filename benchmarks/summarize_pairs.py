"""Summarize one completed paired decode experiment without model dependencies."""
import argparse
import json
import random
from pathlib import Path
from statistics import median


def summarize(path):
    header, *records = map(json.loads, path.read_text().splitlines())
    groups = {}
    for record in records:
        key = record["input_tokens"], record["pair"]
        group = groups.setdefault(key, {})
        if record["mode"] in group:
            raise ValueError(f"duplicate observation for {key}")
        group[record["mode"]] = record
    by_length = {}
    for (length, pair), group in groups.items():
        if len(group) != 2 or "reference" not in group:
            raise ValueError(f"incomplete pair {pair}")
        ref = group["reference"]
        other, = (v for k, v in group.items() if k != "reference")
        if (ref["token_ids"], ref["prompt_sha256"]) != (other["token_ids"], other["prompt_sha256"]):
            raise ValueError("token parity failed")
        by_length.setdefault((length, other["mode"]), []).append(
            (ref["decode_tps"], other["decode_tps"], other["decode_tps"]/ref["decode_tps"]))
    for (length, mode), values in sorted(by_length.items()):
        ref, other, ratios = zip(*values)
        rng = random.Random(12345)
        bootstrap = sorted(median(rng.choices(ratios, k=len(ratios))) for _ in range(10000))
        print(json.dumps(dict(device=header["device"]["device_name"], candidate=mode,
                              input_tokens=length, pairs=len(values), reference_tps=median(ref),
                              candidate_tps=median(other), paired_speed_ratio=median(ratios),
                              bootstrap_95=[bootstrap[249], bootstrap[9749]])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    summarize(parser.parse_args().results)
