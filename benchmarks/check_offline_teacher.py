"""Verify the layer-major teacher path against the stock LFM3 model on independent examples."""
import argparse
from pathlib import Path

import mlx.core as mx
from mlx_vlm.utils import load_model

from quantization.teacher import hidden_states


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    args = parser.parse_args()
    model = load_model(args.model, lazy=True)
    examples = [[17, 29, 41], [i+1 for i in range(257)]]
    states = hidden_states(model, examples)
    for ids, state in zip(examples, states):
        stock = model.language_model.model(mx.array([ids]))
        if not mx.array_equal(state, stock).item():
            raise RuntimeError(f"layer-major hidden state mismatch on length {len(ids)}")
    print("Exact hidden-state parity at lengths 3 and 257")
