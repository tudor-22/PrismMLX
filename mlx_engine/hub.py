"""Resolve local model directories and Hugging Face repository IDs."""
from pathlib import Path
import re

from huggingface_hub import snapshot_download


_REPO_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*$")


def resolve_model(model, revision=None):
    """Return a local model directory, downloading a Hub snapshot when needed."""
    model = str(model)
    path = Path(model).expanduser()
    if path.is_dir():
        if revision is not None:
            raise ValueError("--revision is only valid with a Hugging Face repo ID")
        return path.resolve()
    if path.exists():
        raise ValueError(f"model path is not a directory: {path}")
    if not _REPO_ID.fullmatch(model):
        raise ValueError(
            f"model directory does not exist and is not a Hugging Face repo ID: {model}")
    try:
        return Path(snapshot_download(repo_id=model, revision=revision))
    except Exception as error:
        raise ValueError(f"could not resolve Hugging Face model {model}: {error}") from error
