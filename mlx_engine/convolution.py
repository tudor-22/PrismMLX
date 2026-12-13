"""Single-stream LFM3 short convolution for an initialized six-token history."""
import mlx.core as mx
import mlx.nn as nn

_step = mx.fast.metal_kernel(
    name="lfm3_short_conv_step", input_names=["projection", "history", "weights"],
    output_names=["gated", "updated"], source="""
    uint c = thread_position_in_grid.x;
    T sample = T(float(projection[c]) * float(projection[2 * H + c]));
    float acc = 0.0f;
    for (uint i = 0; i < 6; ++i) {
        T prior = history[i * H + c];
        acc = fma(float(prior), float(weights[7 * c + i]), acc);
        if (i > 0) updated[(i - 1) * H + c] = prior;
    }
    updated[5 * H + c] = sample;
    T filtered = T(fma(float(sample), float(weights[7 * c + 6]), acc));
    gated[c] = T(float(projection[H + c]) * float(filtered));
    """
)


class DecodeConv(nn.Module):
    def __init__(self, original):
        super().__init__()
        self.original = original
        self._block_steps = {}

    def _block_step(self, length):
        op = self.original

        def step(x, history):
            projection = op.in_proj(x)
            gate, value, signal = mx.split(projection, 3, axis=-1)
            conv_inputs = gate * signal
            sequence = mx.concatenate([history, conv_inputs], axis=1)
            state = sequence[:, -op.L_cache + 1:, :]
            output = op.out_proj(value * op.conv(sequence))
            return output, state, conv_inputs

        return mx.compile(step)

    def __call__(self, x, mask=None, cache=None, gdn_sink=None):
        op = self.original
        if (1 < x.shape[1] <= 8 and cache is not None and cache[0] is not None
                and mask is None and cache.lengths is None
                and cache.left_padding is None
                and x.dtype in (mx.float16, mx.bfloat16)):
            previous_state = mx.array(cache[0])
            previous_left_padding = cache.left_padding
            previous_lengths = cache.lengths
            length = x.shape[1]
            if length not in self._block_steps:
                self._block_steps[length] = self._block_step(length)
            result, state, conv_inputs = self._block_steps[length](x, cache[0])
            cache[0] = state
            cache.advance(length)
            if gdn_sink is not None:
                gdn_sink.append((
                    op.layer_idx, previous_state, previous_left_padding,
                    previous_lengths, conv_inputs))
            return result
        if (x.shape[:2] != (1, 1) or cache is None or cache[0] is None
                or mask is not None or cache.lengths is not None or cache.left_padding is not None
                or gdn_sink is not None or x.dtype not in (mx.float16, mx.bfloat16)):
            return op(x, mask, cache, gdn_sink)
        width = x.shape[-1]
        proj = op.in_proj(x)
        result, state = _step(inputs=[proj, cache[0], op.conv.weight],
                              template=[("T", proj.dtype), ("H", width)],
                              grid=(width, 1, 1), threadgroup=(min(width, 256), 1, 1),
                              output_shapes=[x.shape, cache[0].shape],
                              output_dtypes=[proj.dtype, proj.dtype])
        cache[0] = state
        cache.advance(1)
        return op.out_proj(result)


def fuse_decode_convolutions(model):
    for layer in model.layers:
        if layer.layer_type == "conv" and not isinstance(layer.conv, DecodeConv):
            op = layer.conv
            if op.L_cache == 7 and op.causal and not op.bias:
                layer.conv = DecodeConv(op)


class CompiledConvLayer(nn.Module):
    """Compile the single-token residual block with explicit convolution state."""
    def __init__(self, layer):
        super().__init__()
        self.layer = layer
        self.layer_type = layer.layer_type
        self.is_attention_layer = False
        op = layer.conv.original

        def step(x, history):
            normed = layer.operator_norm(x)
            proj = op.in_proj(normed)
            width = x.shape[-1]
            gated, state = _step(inputs=[proj, history, op.conv.weight],
                                 template=[("T", proj.dtype), ("H", width)],
                                 grid=(width, 1, 1), threadgroup=(min(width, 256), 1, 1),
                                 output_shapes=[x.shape, history.shape],
                                 output_dtypes=[proj.dtype, proj.dtype])
            out = op.out_proj(gated)
            if layer.use_sandwich_norm:
                out = layer.post_operator_norm(out)
            residual = x + out
            out = layer.feed_forward(layer.ffn_norm(residual))
            if layer.use_sandwich_norm:
                out = layer.post_ffn_norm(out)
            return residual + out, state

        self.step = mx.compile(step)

    def __call__(self, x, mask=None, cache=None, position_ids=None, sliding_window=None):
        if (x.shape[:2] != (1, 1) or cache is None or cache[0] is None or mask is not None
                or cache.lengths is not None or cache.left_padding is not None
                or x.dtype not in (mx.bfloat16, mx.float16)):
            return self.layer(x, mask, cache, position_ids, sliding_window)
        out, state = self.step(x, cache[0])
        cache[0] = state
        cache.advance(1)
        return out


def compile_conv_layers(model):
    count = 0
    for i, layer in enumerate(model.layers):
        if not isinstance(layer, CompiledConvLayer) and isinstance(getattr(layer, "conv", None), DecodeConv):
            model.layers[i] = CompiledConvLayer(layer)
            count += 1
    return count
