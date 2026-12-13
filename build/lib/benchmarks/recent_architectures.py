"""Check real MLX architecture modules with reduced local checkpoint fixtures."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import mlx.core as mx
from mlx.utils import tree_flatten
from mlx_vlm.models import gemma4_text, qwen4_text, qwen4_moe_text

from mlx_engine.loading import load_text_model
from mlx_engine.runtime import generate


def check(module, kind, **overrides):
    config = dict(model_type=kind, vocab_size=128, hidden_size=64, intermediate_size=128,
                  num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2,
                  head_dim=16, max_position_embeddings=128, eos_token_id=127, **overrides)
    mx.random.seed(42)
    reference = module.Model(module.ModelConfig.from_dict(config))
    ids = [3, 7, 9, 4, 8]
    with TemporaryDirectory() as directory:
        path = Path(directory)
        (path / "config.json").write_text(json.dumps(config))
        mx.save_safetensors(str(path / "model.safetensors"), dict(tree_flatten(reference.parameters())))
        loaded, _ = load_text_model(path)
        # Use the upstream model with a fresh prompt cache as the token oracle.
        cache = reference.language_model.make_cache()
        x = mx.array([ids])
        expected = []
        for _ in range(8):
            token = reference.language_model(x, cache=cache).logits[:, -1].argmax(-1).item()
            expected.append(token)
            x = mx.array([[token]])
        actual = list(generate(loaded, ids, 8, set(), pipeline=True))
        if actual != expected:
            raise AssertionError((kind, expected, actual))
        print(kind, actual, flush=True)


if __name__ == "__main__":
    check(gemma4_text, "gemma4_text", global_head_dim=16, num_kv_shared_layers=0,
          sliding_window_pattern=2, hidden_size_per_layer_input=8, vocab_size_per_layer_input=128)
    qwen = dict(linear_num_value_heads=4, linear_num_key_heads=2,
          linear_value_head_dim=32, linear_key_head_dim=32, hc_count=2, hc_lowrank=16,
          full_attention_interval=2, indexer_n_heads=2, indexer_head_dim=16, indexer_budget=16,
          rope_parameters={"partial_rotary_factor":1.0,"mrope_section":[3,3,2]})
    check(qwen4_text, "qwen4_text", **qwen)
    check(qwen4_moe_text, "qwen4_moe_text", num_experts=4, num_experts_per_tok=2,
          shared_expert_intermediate_size=32, moe_intermediate_size=32, **qwen)
