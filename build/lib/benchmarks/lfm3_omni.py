"""Measure text decode separately from prefill on the published Omni checkpoint."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import mlx.core as mx
from tokenizers import Tokenizer
from mlx_engine.loading import load_text_model
from mlx_engine.runtime import generate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    path = parser.parse_args().checkpoint
    mx.set_cache_limit(128 * 1024**2)
    mx.set_wired_limit(mx.device_info()["max_recommended_working_set_size"])
    model, config = load_text_model(path)
    tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))
    eos = config["eos_token_id"]
    stops = {eos} if isinstance(eos, int) else set(eos)
    prompts = ["A litre of water weighs approximately", "To write a binary search in Python, begin with"]
    from transformers import AutoTokenizer
    chat_tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
    chat = chat_tokenizer.apply_chat_template(
        [{"role": "user", "content": "How much does one litre of water weigh?"}],
        tokenize=False, add_generation_prompt=True)
    for prompt in ["A red apple is", *prompts, *reversed(prompts), chat]:
        ids = tokenizer.encode(prompt, add_special_tokens=False).ids
        limit = 8 if prompt == "A red apple is" else 96
        start = perf_counter()
        tokens = []
        for token in generate(model, ids, limit, stops, pipeline=True):
            if not tokens:
                first = perf_counter()
            tokens.append(token)
        end = perf_counter()
        if len(tokens) < 2:
            raise ValueError("too few tokens for a decode measurement")
        print(json.dumps(dict(prompt=prompt, revision=path.name, tokens=len(tokens),
                              decode_tps=(len(tokens)-1)/(end-first), seconds=end-start,
                              end_to_end_tps=len(tokens)/(end-start), text=tokenizer.decode(tokens))), flush=True)


if __name__ == "__main__":
    main()
