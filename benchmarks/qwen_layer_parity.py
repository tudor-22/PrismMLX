"""Compare block verification with singleton target states from identical prefixes."""
import argparse
import json
from pathlib import Path

import mlx.core as mx
from tokenizers import Tokenizer
from mlx_engine.loading import load_text_model


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--target-normalization", action="store_true")
    args = parser.parse_args()
    path = args.checkpoint
    if args.target_normalization:
        from mlx_vlm.models.qwen3_5.language import _EXACT_SPECULATIVE_VERIFIER
        _EXACT_SPECULATIVE_VERIFIER._normalize_gated_delta_qk = lambda layer, q, k: layer._normalize_qk(q, k)
    model, _ = load_text_model(path)
    tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))
    ctx = tokenizer.encode("To write a binary search in Python, begin with",
                           add_special_tokens=False).ids
    caches = [model.make_cache(), model.make_cache()]
    for cache in caches:
        scores = model(mx.array([ctx]), cache=cache, logits_to_keep=1).logits
        token = scores[:, -1].argmax(-1).item()
        for _ in range(78):
            token = model(mx.array([[token]]), cache=cache).logits[:, -1].argmax(-1).item()
    assert token == 2624
    block = [2624, 369, 4434, 13]
    capture = list(range(len(model.layers)))
    model(mx.array([[block[0]]]), cache=caches[0])
    ordinary = model(mx.array([[block[1]]]), cache=caches[0], capture_layer_ids=capture)
    verified = model(mx.array([block]), cache=caches[1], speculative_verify=True,
                     capture_layer_ids=capture, return_hidden=True)
    deltas = [(a[:, 0].astype(mx.float32) - b[:, 1].astype(mx.float32)).abs().max()
              for a, b in zip(ordinary.hidden_states, verified.hidden_states)]
    print(json.dumps(dict(layer_max_abs=mx.stack(deltas).tolist(),
                          single=ordinary.logits[0, 0, [4434, 6635]].tolist(),
                          block=verified.logits[0, 1, [4434, 6635]].tolist())))
    verified.gdn_states.abort()


if __name__ == "__main__":
    main()
