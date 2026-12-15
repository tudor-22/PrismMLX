"""DFlash speculative decoding support for LFM3 text models."""
import json
from pathlib import Path
import re

import mlx.core as mx
import mlx.nn as nn

from mlx_vlm.models.base import (
    create_attention_mask,
    create_ssm_mask,
    scaled_dot_product_attention,
)
from mlx_vlm.models.cache import ArraysCache
from mlx_vlm.models.quantized_verifier import (
    optimized_affine_argmax,
    optimized_affine_linears,
)

CODE_MARKERS = (
    "```", "python", "javascript", "typescript", "rust", "sql",
    "implement", "function", "algorithm", "code", "debug", "compile",
    "def ", "class ",
)
DFLASH_MARKERS = (
    "implement",
    "write a function",
    "write a program",
    "write a class",
)
IMPLEMENTATION_MARKERS = re.compile(
    r"\bimplement\b|"
    r"\bwrite\b.{0,40}\b(?:function|program|class|script|code)\b",
    re.IGNORECASE,
)
MATH_MARKERS = re.compile(
    r"\b(?:"
    r"calculate|solve|equation|arithmetic|probability|percentage|"
    r"sum of|product of|plus|minus|times|divided by|multiplied by"
    r")\b|\b\d+(?:\.\d+)?\s*[+\-×÷]\s*\d|"
    r"\b\d+(?:\.\d+)?\s+\*\s+\d|\b\d+(?:\.\d+)?\s+/\s+\d",
    re.IGNORECASE,
)
DATA_MARKERS = re.compile(
    r"\banaly[sz]e\b.{0,60}\b(?:data|sales|numbers|results|metrics|budget|costs?)\b|"
    r"\bcompare\b.{0,50}\b(?:options?|products?|models?|costs?|prices?|plans?|candidates?)\b",
    re.IGNORECASE,
)
STRUCTURED_MARKERS = re.compile(
    r"\b(?:return|reply|respond|output)\b.{0,40}\bjson\b|"
    r"\bjson\b.{0,30}\b(?:keys?|format|object|schema)\b|"
    r"\bextract\b.{0,80}\b(?:from|into)\b|"
    r"\b(?:postgres(?:ql)?|sql)\s+query\b",
    re.IGNORECASE,
)
NO_LOOKUP_MARKERS = (
    "rewrite this code",
    "fix this code",
    "debug this code",
)


def looks_like_code(prompt):
    lowered = prompt.lower()
    return any(marker in lowered for marker in CODE_MARKERS)


def wants_dflash(prompt):
    lowered = prompt.lower()
    return (
        any(marker in lowered for marker in DFLASH_MARKERS)
        or IMPLEMENTATION_MARKERS.search(prompt) is not None
        or MATH_MARKERS.search(prompt) is not None
        or DATA_MARKERS.search(prompt) is not None
        or STRUCTURED_MARKERS.search(prompt) is not None
    )


def wants_lookup(prompt):
    lowered = prompt.lower()
    return not any(marker in lowered for marker in NO_LOOKUP_MARKERS)


def lookup_depth(prompt):
    lowered = prompt.lower()
    shallow = (
        "refactor this",
        "return only json",
        "extract the invoice",
        "translate the following",
    )
    return 7 if any(marker in lowered for marker in shallow) else 12


class Lfm3BlockDraft:
    """The compact LFM3 DFlash checkpoint used by the benchmark experiments."""
    def __init__(self, path, target, *, quantize_weights=True, mlp_bits=4):
        self.path = Path(path)
        self.config = json.loads((self.path / "config.json").read_text())
        self.weights = mx.load(str(self.path / "model.safetensors"))
        self.linears = {}
        self.linear_bits = None
        self.mlp_bits = None
        if quantize_weights:
            self.linear_bits = 8
            self.mlp_bits = mlp_bits
            for name, weight in list(self.weights.items()):
                if name.endswith(".weight") and weight.ndim == 2:
                    bits = (
                        mlp_bits
                        if any(marker in name for marker in (
                            ".gate.weight", ".up.weight", ".down.weight"))
                        else self.linear_bits
                    )
                    packed = mx.quantize(
                        weight, group_size=64, bits=bits, mode="affine")
                    self.linears[name] = (*packed, bits)
                    del self.weights[name]
        self.vocab = mx.array(json.loads((self.path / "draft_vocab.json").read_text()))
        self.target = target
        self.embedding = target.model.embed_tokens
        self.head = [part[self.vocab] for part in (
            self.embedding.weight, self.embedding.scales, self.embedding.biases)]
        self.greedy_head = None
        if isinstance(self.embedding, nn.QuantizedEmbedding):
            head = nn.QuantizedLinear(
                self.embedding.weight.shape[1] * 32 // self.embedding.bits,
                1,
                bias=False,
                group_size=self.embedding.group_size,
                bits=self.embedding.bits,
                mode=self.embedding.mode,
            )
            head.weight, head.scales, head.biases = self.head
            self.greedy_head = head
        quantized = [
            array for linear in self.linears.values() for array in linear[:3]
        ]
        mx.eval(self.weights, self.head, self.vocab, *quantized)

    def _linear(self, value, name):
        if self.linear_bits is None:
            return value @ self.weights[name + ".weight"].T
        weight, scales, biases, bits = self.linears[name + ".weight"]
        return mx.quantized_matmul(
            value,
            weight,
            scales,
            biases,
            transpose=True,
            bits=bits,
            group_size=64,
            mode="affine",
        )

    def project_context(self, hidden_states):
        weight = self.weights
        normed = [mx.fast.rms_norm(hidden, None, 1e-6)
                  for hidden in hidden_states]
        combined = self._linear(mx.concatenate(normed, axis=-1), "fc")
        return mx.fast.rms_norm(combined, weight["hidden_norm.weight"], 1e-5)

    def _hidden(self, anchor, context, position, depth):
        weights, config = self.weights, self.config
        hidden = (self.embedding(anchor)
                  + weights["ctx_gain"] * context[:, -1:] + weights["mask"])
        width = config["head_dim"]

        def heads(value, count):
            return value.reshape(1, -1, count, width).transpose(0, 2, 1, 3)

        def rope(value, offset):
            return mx.fast.rope(
                value, width, traditional=False, base=config["theta"],
                scale=1, offset=offset)

        for index in range(config["layers"]):
            prefix = f"layers.{index}."

            def norm(value, name):
                return mx.fast.rms_norm(
                    value, weights[prefix + name + ".weight"], 1e-5)

            def linear(value, name):
                return self._linear(value, prefix + name)

            value = norm(hidden, "n1")
            source = mx.concatenate([context, value], axis=1)
            query = rope(norm(heads(linear(value, "q"), config["heads"]), "q_norm"),
                         position)
            key = rope(norm(heads(linear(source, "k"), config["kv_heads"]), "k_norm"),
                       position - context.shape[1])
            value = heads(linear(source, "v"), config["kv_heads"])
            attended = mx.fast.scaled_dot_product_attention(
                query, key, value, scale=width ** -0.5)
            hidden = hidden + linear(
                attended.transpose(0, 2, 1, 3).reshape(hidden.shape), "o")
            value = norm(hidden, "n2")
            gate = linear(value, "gate")
            hidden = hidden + linear(
                gate * mx.sigmoid(gate) * linear(value, "up"), "down")

        depth = min(max(int(depth), 1), self.config["block"] - 1)
        hidden = mx.fast.rms_norm(
            hidden[:, 1:depth + 1], weights["norm.weight"], 1e-5)
        return hidden

    def _scores(self, hidden):
        return mx.quantized_matmul(
            hidden, *self.head, bits=self.embedding.bits,
            group_size=self.embedding.group_size, mode=self.embedding.mode)

    def propose(self, anchor, context, position, depth=3):
        depth = min(max(int(depth), 1), self.config["block"] - 1)
        anchor_input = mx.array([[int(anchor)]], dtype=mx.int32)
        hidden = self._hidden(anchor_input, context, position, depth)
        if self.greedy_head is not None:
            selected = optimized_affine_argmax(self.greedy_head, hidden)
            if selected is not None:
                return self.vocab[selected.reshape(-1)].tolist()
        scores = self._scores(hidden)
        return self.vocab[scores.argmax(-1)][0].tolist()


def _attention(attention, x, mask, cache):
    projections = optimized_affine_linears(
        (attention.q_proj, attention.k_proj, attention.v_proj, attention.gate_proj),
        x)
    if projections is None:
        return attention(x, mask, cache)
    query, key, value, gate = projections
    batch, length, _ = x.shape
    query = attention.q_norm(
        query.reshape(batch, length, attention.n_heads, attention.head_dim)
    ).transpose(0, 2, 1, 3)
    key = attention.k_norm(
        key.reshape(batch, length, attention.n_kv_heads, attention.head_dim)
    ).transpose(0, 2, 1, 3)
    value = value.reshape(
        batch, length, attention.n_kv_heads, attention.head_dim
    ).transpose(0, 2, 1, 3)
    offset = cache.offset if cache is not None else 0
    query = attention.rope(query, offset)
    key = attention.rope(key, offset)
    if cache is not None:
        key, value = cache.update_and_fetch(key, value)
    output = scaled_dot_product_attention(
        query, key, value, cache=cache, scale=attention.scale, mask=mask)
    output = output.transpose(0, 2, 1, 3)
    output = output * mx.sigmoid(gate)[..., None]
    return attention.o_proj(output.reshape(batch, length, -1))


def _compiled_conv_block(lm, index, layer, length):
    blocks = getattr(lm, "_engine_compiled_conv_blocks", None)
    if blocks is None:
        blocks = {}
        lm._engine_compiled_conv_blocks = blocks
    key = index, length
    if key in blocks:
        return blocks[key]
    conv = getattr(layer.conv, "original", layer.conv)

    def step(x, history):
        normed = layer.operator_norm(x)
        projection = conv.in_proj(normed)
        gate, value, signal = mx.split(projection, 3, axis=-1)
        conv_inputs = gate * signal
        sequence = mx.concatenate([history, conv_inputs], axis=1)
        state = sequence[:, -conv.L_cache + 1:, :]
        residual = conv.out_proj(value * conv.conv(sequence))
        if layer.use_sandwich_norm:
            residual = layer.post_operator_norm(residual)
        hidden = x + residual
        output = layer.feed_forward(layer.ffn_norm(hidden))
        if layer.use_sandwich_norm:
            output = layer.post_ffn_norm(output)
        return hidden + output, state, conv_inputs

    blocks[key] = mx.compile(step)
    return blocks[key]


def _forward_capture(lm, inputs, cache, capture_layer_ids, async_eval=False,
                     optimized_attention=False, compiled_blocks=False):
    model = lm.model
    if isinstance(inputs, (list, tuple)):
        inputs = mx.array(inputs)
    if inputs.ndim == 1:
        inputs = inputs[None]
    hidden = model.embed_tokens(inputs)
    cache = [None] * len(model.layers) if cache is None else cache
    captions = set(capture_layer_ids)
    captured = []
    conv_states = []
    for index, (layer, layer_cache) in enumerate(zip(model.layers, cache)):
        base_layer = getattr(layer, "layer", layer)
        if base_layer.is_attention_layer:
            window = (model.config.sliding_window
                      if base_layer.layer_type == "sliding_attention" else None)
            mask = create_attention_mask(hidden, layer_cache, window_size=window)
        else:
            mask = create_ssm_mask(hidden, layer_cache)

        normed = base_layer.operator_norm(hidden)
        if base_layer.is_attention_layer:
            residual = (
                _attention(base_layer.self_attn, normed, mask, layer_cache)
                if optimized_attention
                else base_layer.self_attn(normed, mask, layer_cache))
            if base_layer.use_sandwich_norm:
                residual = base_layer.post_operator_norm(residual)
            hidden = hidden + residual
            output = base_layer.feed_forward(base_layer.ffn_norm(hidden))
            if base_layer.use_sandwich_norm:
                output = base_layer.post_ffn_norm(output)
            hidden = hidden + output
        else:
            if (compiled_blocks and 1 < hidden.shape[1] <= 8 and mask is None
                    and layer_cache is not None and layer_cache[0] is not None
                    and layer_cache.lengths is None
                    and layer_cache.left_padding is None):
                previous_state = mx.array(layer_cache[0])
                step = _compiled_conv_block(
                    lm, index, base_layer, hidden.shape[1])
                hidden, state, conv_inputs = step(hidden, layer_cache[0])
                layer_cache[0] = state
                layer_cache.advance(hidden.shape[1])
                layer_index = getattr(
                    base_layer.conv, "layer_idx",
                    base_layer.conv.original.layer_idx)
                conv_states.append((
                    layer_index, previous_state, None, None,
                    conv_inputs))
            else:
                residual = base_layer.conv(
                    normed, mask, layer_cache, conv_states)
                if base_layer.use_sandwich_norm:
                    residual = base_layer.post_operator_norm(residual)
                hidden = hidden + residual
                output = base_layer.feed_forward(base_layer.ffn_norm(hidden))
                if base_layer.use_sandwich_norm:
                    output = base_layer.post_ffn_norm(output)
                hidden = hidden + output
        if async_eval and ((index + 1) % 4 == 0 or index == len(model.layers) - 1):
            mx.async_eval(hidden)
        if index in captions:
            captured.append(hidden)
    return model.embedding_norm(hidden), captured, conv_states


def _logits(lm, hidden):
    projection = (lm.model.embed_tokens.as_linear
                  if lm.config.tie_word_embeddings else lm.lm_head)
    return projection(hidden)


def _greedy_tokens(lm, hidden):
    greedy_argmax = getattr(lm, "greedy_argmax", None)
    if greedy_argmax is not None:
        selected = greedy_argmax(hidden)
        if selected is not None:
            return selected.reshape(-1).tolist()
    return _logits(lm, hidden).argmax(-1).reshape(-1).tolist()


def _restore_conv_cache(cache, previous_state, previous_left_padding,
                        previous_lengths, conv_inputs, valid_lengths, state_size):
    rows = []
    for row, valid in enumerate(valid_lengths):
        if previous_state is None:
            state = mx.zeros(
                (1, state_size, conv_inputs.shape[-1]), dtype=conv_inputs.dtype)
        else:
            state = previous_state[row:row+1]
        committed = conv_inputs[row:row+1, :valid]
        rows.append(mx.concatenate([state, committed], axis=1)[:, -state_size:])
    cache[0] = mx.concatenate(rows, axis=0)
    if previous_left_padding is None:
        cache.left_padding = None
    else:
        cache.left_padding = previous_left_padding - mx.array(
            valid_lengths, dtype=previous_left_padding.dtype)
    if previous_lengths is None:
        cache.lengths = None
    else:
        cache.lengths = previous_lengths - mx.array(
            valid_lengths, dtype=previous_lengths.dtype)


def _rollback(lm, caches, conv_states, accepted, block_size):
    if isinstance(accepted, int):
        accepted = mx.array([accepted], dtype=mx.int32)
    elif not isinstance(accepted, mx.array):
        accepted = mx.array(accepted, dtype=mx.int32)
    if accepted.ndim == 0:
        accepted = accepted.reshape(1)

    accepted_values = [int(value) for value in accepted.tolist()]
    valid_lengths = [value + 1 for value in accepted_values]
    max_accepted = max(accepted_values)
    trim = int(block_size) - max_accepted - 1

    for cache in caches:
        if cache is None or isinstance(cache, ArraysCache):
            continue
        if trim > 0 and hasattr(cache, "trim"):
            cache.trim(trim)
        if len(accepted_values) > 1:
            raise NotImplementedError(
                "LFM3 DFlash rollback currently supports one sequence row")

    if conv_states is None:
        raise RuntimeError("DFlash rollback requires captured convolution state")
    for (layer_index, previous_state, previous_left_padding,
         previous_lengths, conv_inputs) in conv_states:
        cache = caches[layer_index]
        if not isinstance(cache, ArraysCache):
            raise TypeError(f"expected convolution cache at layer {layer_index}")
        _restore_conv_cache(
            cache, previous_state, previous_left_padding, previous_lengths,
            conv_inputs, valid_lengths, lm.config.conv_L_cache - 1)
    return max_accepted


def _target_continue(model, token, cache, remaining, stops):
    fast_step = getattr(model, "greedy_decode_step", None)
    while remaining:
        current = mx.array([[int(token)]], dtype=mx.int32)
        token = (fast_step(current, cache) if fast_step is not None
                 else model(current, cache=cache).logits[:, -1].argmax(-1))
        value = int(token.reshape(-1)[0])
        if value in stops:
            return
        yield value
        remaining -= 1


def _lookup_proposal(history, depth=7, minimum_width=4):
    """Return a recent continuation that matches the current token suffix."""
    widths = (8, 6, 4, 3, 2)
    for width in (value for value in widths if value >= minimum_width):
        if len(history) < width + 1:
            continue
        pattern = history[-width:]
        for start in range(len(history) - width - 1, -1, -1):
            if history[start:start + width] == pattern:
                proposal = history[start + width:start + width + depth]
                if len(proposal) >= 2:
                    return proposal
    return None


def generate_lookup(model, ids, limit, stops, *, depth=7,
                    minimum_width=4, optimized_attention=False,
                    compiled_blocks=False, stats=None, pipeline_depth=4,
                    cache=None, cached_tokens=None, cache_sink=None):
    """Use exact target verification for continuations found in prior tokens."""
    cache = model.make_cache() if cache is None else cache
    fed_tokens = None
    if cache_sink is not None:
        fed_tokens = [*(cached_tokens or ()), *ids]
    cache_valid = True

    def save_cache():
        if cache_sink is not None and cache_valid:
            mx.synchronize()
            cache_sink.append((cache, fed_tokens))

    hidden, _, _ = _forward_capture(
        model, ids, cache, [], optimized_attention=optimized_attention,
        compiled_blocks=compiled_blocks)
    anchor = _greedy_tokens(model, hidden)[-1]
    history = [*(cached_tokens or ()), *ids]
    produced = 0
    lookup_attempts = accepted_tokens = direct_steps = 0
    while produced < limit:
        if anchor in stops:
            save_cache()
            return
        history.append(anchor)
        produced += 1
        if produced >= limit:
            yield anchor
            save_cache()
            return

        proposals = _lookup_proposal(
            history, min(depth, limit - produced), minimum_width)
        if proposals is None:
            current = mx.array([[anchor]], dtype=mx.int32)
            following = model(current, cache=cache).logits[:, -1].argmax(-1)
            mx.async_eval(following)
            if fed_tokens is not None:
                fed_tokens.append(anchor)
            yield anchor
            if produced >= limit:
                save_cache()
                return
            for _ in range(max(0, pipeline_depth - 1)):
                if produced >= limit:
                    save_cache()
                    return
                next_token = following
                following = model(
                    next_token.reshape(1, 1), cache=cache
                ).logits[:, -1].argmax(-1)
                mx.async_eval(following)
                value = int(next_token.item())
                if fed_tokens is not None:
                    fed_tokens.append(value)
                if value in stops:
                    save_cache()
                    return
                history.append(value)
                produced += 1
                yield value
            direct_steps += max(1, pipeline_depth)
            if produced >= limit:
                save_cache()
                return
            anchor = int(following.item())
            if stats is not None:
                stats.update(lookup_attempts=lookup_attempts,
                             accepted_tokens=accepted_tokens,
                             direct_steps=direct_steps)
            continue

        yield anchor
        cache_valid = False
        block = [anchor, *proposals]
        hidden, _, conv_states = _forward_capture(
            model, block, cache, [], optimized_attention=optimized_attention,
            compiled_blocks=compiled_blocks)
        choices = _greedy_tokens(model, hidden)
        matches = 0
        while matches < len(proposals) and proposals[matches] == choices[matches]:
            matches += 1
        lookup_attempts += 1
        accepted_tokens += matches
        if stats is not None:
            stats.update(lookup_attempts=lookup_attempts,
                         accepted_tokens=accepted_tokens,
                         direct_steps=direct_steps,
                         acceptance=accepted_tokens / lookup_attempts)
        for value in proposals[:matches]:
            if value in stops:
                return
            yield value
            history.append(value)
            produced += 1
            if produced >= limit:
                return
        _rollback(model, cache, conv_states, matches, len(block))
        anchor = choices[matches]


def generate_speculative(model, draft, ids, limit, stops, *, depth=3,
                         probe_rounds=3, minimum_acceptance=0.35, stats=None,
                         async_eval=False, optimized_attention=False,
                         compiled_blocks=False, fallback_after_zero=True):
    """Speculate on short prompts and fall back when draft acceptance is weak."""
    cache = model.make_cache()
    hidden, captured, _ = _forward_capture(
        model, ids, cache, draft.config["taps"], async_eval=async_eval,
        optimized_attention=optimized_attention,
        compiled_blocks=compiled_blocks)
    choices = _greedy_tokens(model, hidden)
    anchor = choices[-1]
    if anchor in stops:
        return
    yield anchor
    produced = 1
    history = [*ids, anchor]
    if produced >= limit:
        return

    window = draft.config["window"]
    context = draft.project_context([state[:, -window:] for state in captured])
    position = len(ids)
    proposed = accepted = rounds = 0
    while produced < limit:
        remaining = limit - produced
        proposals = _lookup_proposal(history, min(7, remaining))
        if proposals is None:
            proposals = draft.propose(
                anchor, context, position, min(depth, remaining))
        else:
            proposals = proposals[:remaining]
        block = [anchor, *proposals]
        hidden, captured, conv_states = _forward_capture(
            model, block, cache, draft.config["taps"], async_eval=async_eval,
            optimized_attention=optimized_attention,
            compiled_blocks=compiled_blocks)
        choices = _greedy_tokens(model, hidden)
        matches = 0
        while matches < len(proposals) and proposals[matches] == choices[matches]:
            matches += 1

        for value in proposals[:matches]:
            if value in stops:
                return
            yield value
            history.append(value)
            produced += 1
            if produced >= limit:
                return

        _rollback(model, cache, conv_states, matches, len(block))
        anchor = choices[matches]
        position += matches + 1
        context = mx.concatenate(
            [context, draft.project_context(
                [state[:, :matches + 1] for state in captured])],
            axis=1)[:, -draft.config["window"]:]
        proposed += len(proposals)
        accepted += matches
        rounds += 1
        if stats is not None:
            stats.update(proposed=proposed, accepted=accepted, rounds=rounds,
                         acceptance=accepted / max(proposed, 1))

        if anchor in stops:
            return
        yield anchor
        history.append(anchor)
        produced += 1
        if produced >= limit:
            return
        weak_start = fallback_after_zero and rounds == 1 and accepted == 0
        weak_probe = (rounds >= probe_rounds
                      and accepted / max(proposed, 1) < minimum_acceptance)
        if weak_start or weak_probe:
            yield from _target_continue(
                model, anchor, cache, limit - produced, stops)
            return


