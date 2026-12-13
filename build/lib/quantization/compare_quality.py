"""Compare two local LFM3 checkpoints on held-out text with teacher-forced logits."""
import argparse
import gc
import hashlib
import logging
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import mlx.core as mx
import numpy as np
from mlx_vlm.utils import load_model
from tokenizers import Tokenizer

if __package__:
    from .teacher import hidden_states
else:
    from teacher import hidden_states


def log_probs(model, ids):
    logits = model.language_model(mx.array([ids[:-1]])).logits[0].astype(mx.float32)
    return logits - mx.logsumexp(logits, axis=-1, keepdims=True)


def score(model, examples, reference_dir):
    kl = 0.0
    matches = count = 0
    nll = np.zeros(2)
    records = []
    for i, ids in enumerate(examples):
        ref = np.load(reference_dir / f"{i}.npy", mmap_mode="r")
        actual = np.asarray(log_probs(model, ids))
        item_kl = 0.0
        item_matches = 0
        for start in range(0, len(ids)-1, 8):
            x, y = ref[start:start+8], actual[start:start+8]
            item_kl += np.sum(np.exp(x) * (x-y), dtype=np.float64)
            item_matches += (x.argmax(-1) == y.argmax(-1)).sum().item()
        labels = np.arange(len(ids)-1), ids[1:]
        nll -= [ref[labels].sum(dtype=np.float64), actual[labels].sum(dtype=np.float64)]
        count += len(ids)-1
        matches += item_matches
        kl += item_kl
        records.append(dict(tokens=len(ids)-1, kl_sum=item_kl, top1_matches=item_matches))
    return dict(tokens=count, kl_nats_per_token=kl/count, top1_agreement=matches/count,
                teacher_ppl=np.exp(nll[0]/count), student_ppl=np.exp(nll[1]/count), records=records)


def compare_many(teacher, students, corpus):
    content = corpus.read_text()
    texts = json.loads(content) if corpus.suffix == ".json" else content.splitlines()
    texts = [text for text in texts if text.strip()]
    tokenizer = Tokenizer.from_file(str(teacher / "tokenizer.json"))
    examples = [tokenizer.encode(text, add_special_tokens=False).ids for text in texts]
    if not examples or any(not 2 <= len(ids) <= 256 for ids in examples):
        raise ValueError("expected at least one evaluation record of 2 to 256 tokens")
    for student in students:
        tokenizer = Tokenizer.from_file(str(student / "tokenizer.json"))
        if any(tokenizer.encode(text, add_special_tokens=False).ids != ids for text, ids in zip(texts, examples)):
            raise ValueError(f"tokenization mismatch for {student}")
    with TemporaryDirectory() as temp:
        model = load_model(teacher, lazy=True)
        states = hidden_states(model, [ids[:-1] for ids in examples])
        embedding = model.language_model.model.embed_tokens
        for i, state in enumerate(states):
            logits = embedding.as_linear(state)[0].astype(mx.float32)
            normalized = logits - mx.logsumexp(logits, axis=-1, keepdims=True)
            np.save(Path(temp) / f"{i}.npy", np.asarray(normalized))
        del embedding, states, state, logits, normalized
        del model
        gc.collect()
        mx.clear_cache()
        for student in students:
            model = load_model(student)
            result = score(model, examples, Path(temp))
            del model
            gc.collect()
            mx.clear_cache()
            yield dict(teacher=teacher.name, student=student.name,
                       corpus_sha256=hashlib.sha256(corpus.read_bytes()).hexdigest(), **result)


def compare(teacher, student, corpus):
    result, = compare_many(teacher, [student], corpus)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("teacher", "student", "corpus"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--also", type=Path, action="append", default=[])
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    mx.set_cache_limit(128 * 1024**2)
    for result in compare_many(args.teacher, [args.student, *args.also], args.corpus):
        print(json.dumps(result), flush=True)
