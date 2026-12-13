"""Measure fused vocabulary projection and masked greedy selection."""
import mlx.core as mx
import mlx.nn as nn
from mlx_vlm.models.quantized_verifier import optimized_affine_argmax


def attach_fused_head(model):
    emb = model.model.embed_tokens
    head = nn.QuantizedLinear(emb.weight.shape[1]*32//emb.bits, 1, bias=False,
                              group_size=emb.group_size, bits=emb.bits, mode=emb.mode)
    head.weight, head.scales, head.biases = emb.weight, emb.scales, emb.biases
    words = [0xffffffff] * ((emb.weight.shape[0] + 31)//32)
    for token in model._placeholder_ids:
        words[token//32] &= ~(1 << (token%32))
    mask = mx.array(words, mx.uint32).view(mx.int32)

    def advance(token, cache):
        hidden = model.model(token.reshape(1, 1), cache=cache)
        choice = optimized_affine_argmax(head, hidden, mask)
        if choice is None:
            raise ValueError("unsupported quantized Omni head")
        return choice.reshape(1)
    return advance
