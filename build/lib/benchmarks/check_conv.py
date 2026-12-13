"""Check Metal output and recurrent history across successive steps of every LFM3 conv."""
import argparse
import json
from pathlib import Path

import mlx.core as mx
from mlx_vlm.models.cache import ArraysCache
from mlx_vlm.utils import load_model

from mlx_engine.convolution import DecodeConv


def check(path):
    model = load_model(path).language_model
    mx.random.seed(42)
    observed = []
    for layer in model.layers:
        if layer.layer_type != "conv":
            continue
        op = layer.conv
        optimized = DecodeConv(op)
        cache, reference = ArraysCache(1), ArraysCache(1)
        for length in [3, 1, 1, 1, 1, 1, 1, 1, 1]:
            x = mx.random.normal((1, length, op.args.hidden_size)).astype(op.conv.weight.dtype)
            expected = op(x, cache=reference)
            actual = optimized(x, cache=cache)
            if not mx.array_equal(cache[0], reference[0]).item():
                raise RuntimeError(f"history differs at layer {op.layer_idx}")
            err = mx.max(mx.abs(expected.astype(mx.float32)-actual.astype(mx.float32))).item()
            observed.append(err)
    print(json.dumps(dict(checks=len(observed), exact_outputs=observed.count(0),
                          maximum_absolute_error=max(observed), exact_history=len(observed))))
    if any(observed):
        raise RuntimeError("convolution output differs from reference")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    check(parser.parse_args().model)
