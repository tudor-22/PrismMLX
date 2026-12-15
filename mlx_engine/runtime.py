"""Greedy text generation on a single MLX device."""
import mlx.core as mx


def generate(model, ids, limit, eos, chunk_size=256, pipeline=False, decode_chunk=1,
             cache=None, cached_tokens=None, cache_sink=None):
    if model.model_type == "gemma4" and hasattr(model, "language_model"):
        from mlx_vlm.generate.ar import generate_step
        steps = generate_step(mx.array([ids]), model, None, None, max_tokens=limit,
                              temperature=0, repetition_penalty=1.0, prefill_step_size=chunk_size)
        try:
            for token, _ in steps:
                value = int(token)
                if value in eos:
                    break
                yield value
        finally:
            steps.close()
        return
    cache = model.make_cache() if cache is None else cache
    fed_tokens = None
    if cache_sink is not None:
        fed_tokens = [*(cached_tokens or ()), *ids]
    greedy_argmax = getattr(model, "greedy_argmax", None)
    for offset in range(0, len(ids), chunk_size):
        x = mx.array(ids[offset:offset+chunk_size])[None]
        if model.model_type == "lfm3" and not hasattr(model, "_placeholder_ids"):
            h = model.model(x, cache=cache)
            last = h[:, -1]
            if offset + chunk_size >= len(ids):
                token = greedy_argmax(last) if greedy_argmax is not None else None
                if token is None:
                    logits = model.model.embed_tokens.as_linear(last)
        elif model.model_type == "qwen3_5_text" and greedy_argmax is not None:
            out = model(
                x,
                cache=cache,
                return_hidden=True,
                skip_logits=True,
            )
            last = out.hidden_states[-1][:, -1]
            if offset + chunk_size >= len(ids):
                token = greedy_argmax(last)
        else:
            logits = model(x, cache=cache, logits_to_keep=1).logits[:, -1]
            last = logits
        mx.eval(last, [c.state for c in cache])
    if greedy_argmax is None:
        token = logits.argmax(-1)
    elif token is None:
        token = greedy_argmax(logits)

    fast_step = getattr(model, "greedy_decode_step", None)

    def advance(current):
        if fast_step is not None:
            return fast_step(current, cache)
        return model(current.reshape(1, 1), cache=cache).logits[:, -1].argmax(-1)

    if decode_chunk > 1:
        first = token.item()
        if first in eos or limit < 1:
            return
        yield first
        remaining = limit - 1
        while remaining:
            group = []
            for _ in range(min(decode_chunk, remaining)):
                token = advance(token)
                group.append(token)
            values = mx.concatenate(group).tolist()
            for value in values:
                if value in eos:
                    return
                yield value
            remaining -= len(values)
        return

    for index in range(limit):
        following = None
        if pipeline and index + 1 < limit:
            following = advance(token)
            mx.async_eval(following)
        value = token.item()
        if fed_tokens is not None and following is not None:
            fed_tokens.append(value)
        if value in eos:
            break
        yield value
        if index + 1 < limit:
            if pipeline:
                token = following
            else:
                if fed_tokens is not None:
                    fed_tokens.append(value)
                token = advance(token)
    if cache_sink is not None and decode_chunk == 1:
        mx.synchronize()
        cache_sink.append((cache, fed_tokens))


def generate_upstream(root, ids, limit, eos, chunk_size=256,
                      repetition_penalty=1.0, repetition_context_size=64):
    """Use mlx-vlm's runtime for long LFM3 prompts or penalized Qwen chat."""
    from mlx_vlm.generate.ar import generate_step

    steps = generate_step(
        mx.array([ids]), root, None, None, max_tokens=limit, temperature=0,
        repetition_penalty=repetition_penalty,
        repetition_context_size=repetition_context_size,
        prefill_step_size=chunk_size)
    try:
        for token, _ in steps:
            value = int(token)
            if value in eos:
                break
            yield value
    finally:
        steps.close()
