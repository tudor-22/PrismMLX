"""Choose per-linear precision under a measured Q4 byte budget from teacher activations."""
import argparse
import hashlib
import logging
import json
from pathlib import Path

import mlx.core as mx
import mlx.nn as nn
from mlx_vlm.utils import load_model
from tokenizers import Tokenizer

if __package__:
    from .teacher import hidden_states
else:
    from teacher import hidden_states


def measure_inputs(model, tokenizer, texts):
    modules = {id(m): name for name, m in model.named_modules() if isinstance(m, nn.Linear)}
    moments = {}
    counts = {}
    original = nn.Linear.__call__

    def observe(module, x):
        name = modules[id(module)]
        moment = mx.sum(mx.square(x.astype(mx.float32)).reshape(-1, x.shape[-1]), axis=0)
        moments[name] = moments.get(name, 0) + moment
        counts[name] = counts.get(name, 0) + x.size // x.shape[-1]
        return original(module, x)

    try:
        nn.Linear.__call__ = observe
        examples = [tokenizer.encode(text, add_special_tokens=False).ids for text in texts]
        if any(not ids or len(ids) > 512 for ids in examples):
            raise ValueError("calibration records must contain 1 to 512 tokens")
        hidden_states(model, examples, observe=lambda: mx.eval(list(moments.values())))
    finally:
        nn.Linear.__call__ = original
    return {name: value / counts[name] for name, value in moments.items()}


def candidate(weight, moments, bits):
    total_error = 0.0
    size = 0
    for start in range(0, weight.shape[0], 256):
        rows = weight[start:start+256]
        packed = mx.quantize(rows, group_size=64, bits=bits)
        restored = mx.dequantize(*packed, group_size=64, bits=bits)
        delta = restored.astype(mx.float32) - rows.astype(mx.float32)
        total_error += mx.sum(mx.square(delta) * moments).item()
        size += sum(x.nbytes for x in packed)
    return size, total_error


def choose(scores, budget_bits=4.0):
    # Unchanged tensors, including the tied embedding, cancel out of this budget.
    q4_bytes = sum(choices[4][0] for choices in scores.values())
    budget = int(q4_bytes * budget_bits / 4)
    if budget < sum(choices[3][0] for choices in scores.values()):
        raise ValueError("precision budget is below the all-3-bit allocation")
    selected = {name: 3 for name in scores}
    remaining = budget - sum(choices[3][0] for choices in scores.values())
    while True:
        best = None
        for name, choices in scores.items():
            size, error = choices[selected[name]]
            for bits, (new_size, new_error) in choices.items():
                cost = new_size - size
                if 0 < cost <= remaining and error > new_error:
                    option = ((error - new_error) / cost, name, bits, cost)
                    if best is None or option > best:
                        best = option
        if best is None:
            return selected
        _, name, bits, cost = best
        remaining -= cost
        selected[name] = bits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("texts", type=Path, help="UTF-8 calibration file, one text per line")
    parser.add_argument("output", type=Path)
    parser.add_argument("--moments-only", action="store_true", help="save input statistics as safetensors")
    parser.add_argument("--moments", type=Path,
                        help="reuse a moment file produced by --moments-only")
    parser.add_argument("--budget-bits", type=float, default=4.0,
                        help="average bits for quantized projections (default: 4)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    mx.set_cache_limit(128 * 1024**2)
    if args.output.exists():
        parser.error("output already exists")
    content = args.texts.read_text()
    texts = json.loads(content) if args.texts.suffix == ".json" else content.splitlines()
    texts = [text for text in texts if text.strip()]
    if not texts:
        parser.error("empty calibration set")
    if not 3 <= args.budget_bits <= 8:
        parser.error("budget bits must be between 3 and 8")
    model = load_model(args.source, lazy=True)
    if args.moments:
        moments, metadata = mx.load(args.moments, return_metadata=True)
        if metadata.get("source_snapshot") != args.source.name:
            raise ValueError("activation statistics do not match the source checkpoint")
        if metadata.get("corpus_sha256") != hashlib.sha256(args.texts.read_bytes()).hexdigest():
            raise ValueError("activation statistics do not match the calibration corpus")
    else:
        tokenizer = Tokenizer.from_file(str(args.source / "tokenizer.json"))
        moments = measure_inputs(model, tokenizer, texts)
    if args.moments_only:
        mx.save_safetensors(str(args.output), moments, metadata={
            "source_snapshot": args.source.name,
            "corpus_sha256": hashlib.sha256(args.texts.read_bytes()).hexdigest(),
            "records": str(len(texts)),
            "method": "input-channel-second-moment",
        })
        return
    scores = {}
    for name, module in model.named_modules():
        if name in moments:
            scores[name] = {bits: candidate(module.weight, moments[name], bits)
                            for bits in (3, 4, 6, 8)}
    if not scores:
        raise ValueError("no full-precision projections observed")
    selected = choose(scores, args.budget_bits)
    counts = {}
    for bits in selected.values():
        counts[bits] = counts.get(bits, 0) + 1
    logging.info("Selected precision counts: %s", dict(sorted(counts.items())))
    with args.output.open("x") as stream:
        json.dump(selected, stream, indent=2, sort_keys=True)


if __name__ == "__main__":
    main()
