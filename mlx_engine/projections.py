"""Pack compatible LFM3 gate and up projection rows into one affine MLX operation."""
import mlx.core as mx
import mlx.nn as nn
from mlx_vlm.models.activations import swiglu
from mlx_vlm.models.quantized_verifier import optimized_affine_argmax


class FusedFeedForward(nn.Module):
    def __init__(self, gate, up, down, compiled_gate=False):
        super().__init__()
        self.compiled_gate = compiled_gate
        self.bits = gate.bits
        self.group_size = gate.group_size
        self.weight = mx.concatenate([gate.weight, up.weight])
        self.scales = mx.concatenate([gate.scales, up.scales])
        self.biases = mx.concatenate([gate.biases, up.biases])
        self.down = down
        mx.eval(self.weight, self.scales, self.biases)

    def __call__(self, x):
        projections = mx.quantized_matmul(
            x, self.weight, self.scales, self.biases, transpose=True,
            bits=self.bits, group_size=self.group_size, mode="affine"
        )
        gate, up = mx.split(projections, 2, axis=-1)
        return self.down(swiglu(gate, up) if self.compiled_gate else nn.silu(gate) * up)


def fuse_feed_forward(model, *, compiled_gate=False):
    """Replace eligible modules and return their count. Mixed-width pairs stay separate."""
    count = 0
    qwen = model.model_type == "qwen3_5_text"
    attr = "mlp" if qwen else "feed_forward"
    for layer in model.layers:
        ffn = getattr(layer, attr)
        if isinstance(ffn, FusedFeedForward):
            continue
        gate, up, down = ((ffn.gate_proj, ffn.up_proj, ffn.down_proj) if qwen else
                          (ffn.w1, ffn.w3, ffn.w2))
        if not all(isinstance(p, nn.QuantizedLinear) and p.mode == "affine"
                   and "bias" not in p for p in (gate, up)):
            continue
        if (gate.bits, gate.group_size, gate.weight.shape) != (up.bits, up.group_size, up.weight.shape):
            continue
        setattr(layer, attr, FusedFeedForward(gate, up, down, compiled_gate=qwen or compiled_gate))
        count += 1
    return count


def fuse_greedy_argmax(model):
    """Select the next token without materializing vocabulary logits."""
    if model.model_type not in {"lfm3", "qwen3_5_text"}:
        raise ValueError("fused greedy argmax requires LFM3 or Qwen3.5 text")
    embedding = model.model.embed_tokens
    if not isinstance(embedding, nn.QuantizedEmbedding):
        return False
    head = nn.QuantizedLinear(embedding.weight.shape[1] * 32 // embedding.bits, 1,
                              bias=False, group_size=embedding.group_size,
                              bits=embedding.bits, mode=embedding.mode)
    head.weight, head.scales, head.biases = (
        embedding.weight, embedding.scales, embedding.biases)

    def argmax(hidden):
        selected = optimized_affine_argmax(head, hidden)
        return (selected.reshape(-1) if selected is not None else
                embedding.as_linear(hidden).argmax(-1).reshape(-1))

    def step(token, cache):
        if model.model_type == "qwen3_5_text":
            out = model(
                token.reshape(1, 1),
                cache=cache,
                return_hidden=True,
                skip_logits=True,
            )
            hidden = out.hidden_states[-1][:, -1]
        else:
            hidden = model.model(token.reshape(1, 1), cache=cache)
        return argmax(hidden)

    model.greedy_argmax = argmax
    model.greedy_decode_step = step
    return True


class NativeRotary(nn.Module):
    """Represent LFM3's unrotated head pairs with an infinite rotation period."""
    def __init__(self, original):
        super().__init__()
        self.original = original
        periods = [original.base ** (2 * i / original.dim) if i < original.angles
                   else float("inf") for i in range(original.dim // 2)]
        self.periods = mx.array(periods, dtype=mx.float32)
        mx.eval(self.periods)

    def __call__(self, x, offset=0, position_ids=None):
        if position_ids is not None:
            return self.original(x, offset, position_ids)
        return mx.fast.rope(x, self.original.dim, traditional=False, base=None,
                            scale=1.0, offset=offset, freqs=self.periods)


def use_native_rotary(model):
    for layer in model.layers:
        if layer.is_attention_layer:
            attention = layer.self_attn
            if not isinstance(attention.rope, NativeRotary):
                original = attention.rope.original if isinstance(attention.rope, TableRotary) else attention.rope
                attention.rope = NativeRotary(original)


@mx.compile
def _rotate_cached(x, cosines, sines):
    left, right = mx.split(x, 2, axis=-1)
    rotated = mx.concatenate([-right, left], axis=-1)
    return x * cosines + rotated * sines


class TableRotary(nn.Module):
    """Cache the stock BF16 rotation factors for common single-sequence positions."""
    def __init__(self, original, cosines, sines):
        super().__init__()
        self.original = original
        self.compiled = False
        self.cosines = cosines
        self.sines = sines

    def __call__(self, x, offset=0, position_ids=None):
        end = offset + x.shape[-2] if isinstance(offset, int) else None
        if (position_ids is not None or end is None or offset < 0
                or end > self.cosines.shape[0] or x.dtype != self.cosines.dtype):
            return self.original(x, offset, position_ids)
        if self.compiled:
            return _rotate_cached(x, self.cosines[offset:end], self.sines[offset:end])
        left, right = mx.split(x, 2, axis=-1)
        rotated = mx.concatenate([-right, left], axis=-1)
        return x * self.cosines[offset:end] + rotated * self.sines[offset:end]


def cache_rotary_tables(model, positions=4096, compiled=False):
    tables = {}
    for layer in model.layers:
        if not layer.is_attention_layer:
            continue
        attention = layer.self_attn
        rope = attention.rope
        if isinstance(rope, TableRotary):
            rope.compiled = compiled
            continue
        key = rope.dim, rope.angles, rope.base
        if key not in tables:
            inv = rope.base ** (-mx.arange(rope.angles, dtype=mx.float32) * 2 / rope.dim)
            inv = mx.pad(inv, [(0, rope.dim // 2 - rope.angles)])
            angles = mx.arange(positions, dtype=mx.float32)[:, None] * inv
            angles = mx.concatenate([angles, angles], axis=-1)
            factors = mx.cos(angles).astype(mx.bfloat16), mx.sin(angles).astype(mx.bfloat16)
            mx.eval(*factors)
            tables[key] = factors
        attention.rope = TableRotary(rope, *tables[key])
        attention.rope.compiled = compiled
