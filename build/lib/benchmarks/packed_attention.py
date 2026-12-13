"""LFM3 attention using a single affine projection for Q, K, V and the output gate."""
import mlx.core as mx
import mlx.nn as nn
from mlx_vlm.models.base import chunked_attention, scaled_dot_product_attention


class PackedAttention(nn.Module):
    def __init__(self, attention):
        super().__init__()
        modules = (attention.q_proj, attention.k_proj, attention.v_proj, attention.gate_proj)
        self.weight = mx.concatenate([m.weight for m in modules])
        self.scales = mx.concatenate([m.scales for m in modules])
        self.biases = mx.concatenate([m.biases for m in modules])
        self.bits = modules[0].bits
        self.group_size = modules[0].group_size
        self.q_norm, self.k_norm = attention.q_norm, attention.k_norm
        self.rope, self.o_proj = attention.rope, attention.o_proj
        self.n_heads, self.n_kv_heads = attention.n_heads, attention.n_kv_heads
        self.head_dim, self.scale = attention.head_dim, attention.scale
        mx.eval(self.weight, self.scales, self.biases)

    def __call__(self, x, mask=None, cache=None, position_ids=None, sliding_window=None):
        if sliding_window is not None and (mask is not None or cache is not None):
            raise ValueError("chunked sliding attention requires an empty mask and cache")
        batch, length, _ = x.shape
        projected = mx.quantized_matmul(x, self.weight, self.scales, self.biases,
                                        transpose=True, bits=self.bits, group_size=self.group_size)
        q_width = self.n_heads * self.head_dim
        kv_width = self.n_kv_heads * self.head_dim
        q, k, v, gate = mx.split(projected, [q_width, q_width+kv_width, q_width+2*kv_width], axis=-1)
        q = self.q_norm(q.reshape(batch, length, self.n_heads, self.head_dim)).transpose(0, 2, 1, 3)
        k = self.k_norm(k.reshape(batch, length, self.n_kv_heads, self.head_dim)).transpose(0, 2, 1, 3)
        v = v.reshape(batch, length, self.n_kv_heads, self.head_dim).transpose(0, 2, 1, 3)
        offset = cache.offset if cache is not None else 0
        q = self.rope(q, offset, position_ids)
        k = self.rope(k, offset, position_ids)
        if cache is not None:
            k, v = cache.update_and_fetch(k, v)
        if sliding_window is None:
            attended = scaled_dot_product_attention(q, k, v, cache=cache, scale=self.scale, mask=mask)
        else:
            attended = chunked_attention(q, k, v, self.scale, 1024, window_size=sliding_window)
        gated = attended.transpose(0, 2, 1, 3) * mx.sigmoid(gate)[..., None]
        return self.o_proj(gated.reshape(batch, length, q_width))


def pack_attention(model):
    count = 0
    for layer in model.layers:
        if not layer.is_attention_layer or isinstance(layer.self_attn, PackedAttention):
            continue
        attn = layer.self_attn
        group = [attn.q_proj, attn.k_proj, attn.v_proj, attn.gate_proj]
        if not all(isinstance(m, nn.QuantizedLinear) and m.mode == "affine" and "bias" not in m
                   for m in group):
            continue
        if len({(m.bits, m.group_size, m.weight.shape[1], m.scales.dtype) for m in group}) != 1:
            continue
        layer.self_attn = PackedAttention(attn)
        count += 1
    return count
