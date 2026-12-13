"""Trace the original block verifier at the first known divergent Qwen position."""
import argparse
import json
from pathlib import Path

import mlx.core as mx
from mlx_vlm.generate.ar import generate_step
from mlx_vlm.speculative import load_drafter, mtp
from tokenizers import Tokenizer

from mlx_engine.loading import load_checkpoint


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    path = parser.parse_args().model
    root, _ = load_checkpoint(path)
    lm = root.language_model
    tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))
    prompt = "To write a binary search in Python, begin with"
    ids = tokenizer.encode(prompt, add_special_tokens=False).ids
    draft, kind = load_drafter(str(path), kind="mtp")
    original = mtp._mtp_verify_target
    emitted = []
    records = []

    def trace(model, inputs, cache, sampler, **kwargs):
        first = len(emitted)
        result = original(model, inputs, cache, sampler, **kwargs)
        slot = 80 - first
        if 0 <= slot < inputs.shape[1]:
            hidden = result.hidden[:, slot:slot + 1]
            project = lm.model.embed_tokens.as_linear if lm.args.tie_word_embeddings else lm.lm_head
            scores = project(hidden)[0, 0]
            records.append(dict(first=first, inputs=inputs[0].tolist(), slot=slot,
                                block_target=result.target_tokens[0, slot].item(),
                                ordinary_head=[scores[t].item() for t in (4434, 6635)]))
        return result

    mtp._mtp_verify_target = trace
    try:
        for token, _ in generate_step(mx.array([ids]), root, None, None, max_tokens=84,
                                      temperature=0, repetition_penalty=1.0, draft_model=draft,
                                      draft_kind=kind, draft_block_size=4):
            emitted.append(int(token))
    finally:
        mtp._mtp_verify_target = original
    print(json.dumps(dict(position=80, token=emitted[80], rounds=records)))


if __name__ == "__main__":
    main()
