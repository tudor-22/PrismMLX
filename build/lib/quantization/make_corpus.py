"""Prepare disjoint chat-formatted calibration and evaluation samples for LFM3."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from transformers import AutoTokenizer


SOURCES = [
    ("HuggingFaceH4/ultrachat_200k", "default", "train_sft", "test_sft"),
    ("openai/gsm8k", "main", "train", "test"),
    ("google-research-datasets/mbpp", "sanitized", "train", "test"),
    ("CohereLabs/aya_dataset", "default", "train", "test"),
]


def exchange(repo, row):
    if repo.endswith("ultrachat_200k"):
        return row["messages"][0]["content"], row["messages"][1]["content"]
    if repo.endswith("gsm8k"):
        return row["question"], row["answer"]
    if repo.endswith("mbpp"):
        return row["prompt"], row["code"]
    return row["inputs"], row["targets"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--offset", type=int, default=16)
    parser.add_argument("--eval-count", type=int, default=4)
    parser.add_argument("--evaluation-only", action="store_true")
    args = parser.parse_args()
    if args.offset < 0 or not 1 <= args.eval_count <= 100:
        parser.error("invalid dataset row range")
    args.directory.mkdir(parents=True, exist_ok=False)
    tokenizer = AutoTokenizer.from_pretrained(str(args.model), local_files_only=True)
    seen = set()
    manifest = []
    partitions = [("evaluation", args.eval_count)] if args.evaluation_only else [
        ("calibration", 8), ("evaluation", args.eval_count)]
    for name, count in partitions:
        texts = []
        for repo, config, train, test in SOURCES:
            split = train if name == "calibration" else test
            params = dict(dataset=repo, config=config, split=split, offset=args.offset, length=count)
            with urlopen("https://datasets-server.huggingface.co/rows?"+urlencode(params), timeout=45) as response:
                revision = response.headers.get("X-Revision")
                rows = json.load(response)["rows"]
            if len(rows) != count:
                raise ValueError(f"insufficient rows for {repo}/{split}")
            for item in rows:
                prompt, answer = exchange(repo, item["row"])
                prompt_hash = hashlib.sha256(prompt.strip().encode()).hexdigest()
                if prompt_hash in seen:
                    raise ValueError("duplicate prompt across corpus")
                seen.add(prompt_hash)
                messages = []
                for role, text in (("user", prompt), ("assistant", answer)):
                    ids = tokenizer.encode(text, add_special_tokens=False)[:64]
                    messages.append(dict(role=role, content=tokenizer.decode(ids)))
                formatted = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
                texts.append(formatted)
                manifest.append(dict(sample=name, dataset=repo, revision=revision, config=config,
                                     split=split, row=item["row_idx"], sha256=hashlib.sha256(formatted.encode()).hexdigest()))
        (args.directory / f"{name}.json").write_text(json.dumps(texts, ensure_ascii=False))
    (args.directory / "provenance.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
