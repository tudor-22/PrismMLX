"""LFM3 offline forward pass with layer reuse across independent records on small Macs."""
import logging

import mlx.core as mx
from mlx_vlm.models.base import create_attention_mask


def hidden_states(model, examples, observe=None):
    backbone = model.language_model.model
    if model.config.model_type != "lfm3":
        raise ValueError("offline teacher requires LFM3")
    states = [backbone.embed_tokens(mx.array([ids])) for ids in examples]
    mx.eval(states)
    for index, layer in enumerate(backbone.layers):
        for i, h in enumerate(states):
            mask = None
            if layer.is_attention_layer:
                window = backbone.config.sliding_window if layer.layer_type == "sliding_attention" else None
                mask = create_attention_mask(h, None, window_size=window)
            states[i] = layer(h, mask, None, None)
            mx.eval(states[i])
            if observe is not None:
                observe()
        logging.getLogger(__name__).info("Teacher layer %d/%d complete", index+1, len(backbone.layers))
    return [backbone.embedding_norm(h) for h in states]
