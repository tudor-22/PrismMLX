"""Validate engine bundles and load supported local text checkpoints."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from mlx_vlm.utils import load_model

from mlx_engine.bundle import verify


def load_checkpoint(path):
    if (path / "manifest.json").exists():
        verify(path)
    config = json.loads((path / "config.json").read_text())
    family = config.get("model_type")
    if family == "lfm3" and config.get("tie_word_embeddings"):
        text = config
    elif family == "qwen3_5" and config.get("text_config", {}).get("model_type") == "qwen3_5_text":
        text = dict(config["text_config"])
        for key in ("quantization", "quantization_config"):
            if key in config and key not in text:
                text[key] = config[key]
        if not config.get("vision_config") and config.get("mlx_lm_extra_tensors", {}).get("mtp_file"):
            # This text-target pack contains a converted target and a separate draft.
            # Select mlx-vlm's text-only implementation and expose only the indexed target.
            index = json.loads((path / "model.safetensors.index.json").read_text())
            if set(index["weight_map"].values()) != {"model.safetensors"}:
                raise ValueError("unsupported text-target shard layout")
            with TemporaryDirectory(prefix="mlx-engine-qwen-") as directory:
                view = Path(directory)
                (view / "config.json").write_text(json.dumps({
                    **text, "quantization": config["quantization"],
                    "quantization_config": config["quantization_config"],
                }))
                for asset in ("model.safetensors", "model.safetensors.index.json"):
                    (view / asset).symlink_to((path / asset).resolve())
                return load_model(view), text
    elif family in {"gemma4_text", "qwen4_text", "qwen4_moe_text", "qwen3_5_text"}:
        text = config
    elif family == "lfm3_omni" and "Lfm3OmniForConditionalGeneration" in config.get("architectures", []):
        text = config["text_config"]
    elif family in {"gemma4", "qwen4", "qwen4_moe"} and config.get("text_config"):
        text = config["text_config"]
    else:
        raise ValueError(f"unsupported text configuration: {family}")
    text = dict(text)
    if "eos_token_id" not in text:
        generation_file = path / "generation_config.json"
        generation = json.loads(generation_file.read_text()) if generation_file.exists() else {}
        text["eos_token_id"] = generation.get("eos_token_id", config.get("eos_token_id", []))
    return load_model(path), text


def load_text_model(path):
    root, config = load_checkpoint(path)
    return text_executor(root), config


def text_executor(root):
    model_type = getattr(root, "model_type", None)
    if model_type == "lfm3_omni":
        from .convolution import fuse_decode_convolutions
        from .projections import cache_rotary_tables, fuse_feed_forward

        model = root.language_model
        fuse_feed_forward(model, compiled_gate=True)
        cache_rotary_tables(model, compiled=True)
        fuse_decode_convolutions(model)
        return model
    # Composite Gemma delegates per-layer prompt inputs to the upstream generator.
    return root if model_type == "gemma4" else root.language_model
