"""Check a published Gemma 4 pack against upstream greedy generation."""
import argparse
import json
from pathlib import Path

import mlx.core as mx
from mlx_vlm.generate.ar import generate_step
from tokenizers import Tokenizer

from mlx_engine.loading import load_checkpoint, text_executor
from mlx_engine.runtime import generate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    path = parser.parse_args().checkpoint
    root, _ = load_checkpoint(path)
    tok = Tokenizer.from_file(str(path / "tokenizer.json"))
    for prompt in ("The capital of France is", "def fibonacci(n):"):
        ids = tok.encode(prompt, add_special_tokens=True).ids
        expected = [int(t) for t, _ in generate_step(mx.array([ids]), root, None, None,
                    max_tokens=16, temperature=0, repetition_penalty=1.0)]
        actual = list(generate(text_executor(root), ids, 16, set(), pipeline=True))
        print(json.dumps(dict(revision=path.name, prompt=prompt, upstream=expected, engine=actual)),
              flush=True)
        if actual != expected:
            raise ValueError("Gemma token parity failed")


if __name__ == "__main__":
    main()
