"""Exact greedy Qwen verification against single-position MLX target steps."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from time import perf_counter

import mlx.core as mx
from mlx_vlm.speculative import load_drafter


def _load_qwen_mtp(root, target_path, draft_path=None):
    if draft_path is None:
        draft, _ = load_drafter(str(target_path), kind="mtp")
        return draft
    draft_path = Path(draft_path)
    if (draft_path / "config.json").is_file():
        draft, _ = load_drafter(str(draft_path), kind="mtp")
        return draft
    head = draft_path / "mtp.safetensors"
    if not head.is_file():
        raise FileNotFoundError("MTP drafter has no config.json or mtp.safetensors")
    with TemporaryDirectory(prefix="prismmlx-qwen-mtp-") as directory:
        view = Path(directory)
        shutil.copyfile(Path(target_path) / "config.json", view / "config.json")
        (view / "mtp.safetensors").symlink_to(head.resolve())
        draft, _ = load_drafter(str(view), kind="mtp")
    return draft


def make_native_mtp_generator(root, path, *, prefill_step_size=256,
                              draft_path=None, block_size=2):
    """Use mlx-vlm's optimized shared-KV MTP loop for Qwen3.5 text."""
    from mlx_vlm.generate.ar import generate_step

    draft = _load_qwen_mtp(root, path, draft_path)

    def generate(ids, limit, stops):
        if limit <= 0:
            return
        steps = generate_step(
            mx.array([ids]),
            root,
            None,
            None,
            max_tokens=limit,
            temperature=0,
            repetition_penalty=1.0,
            draft_model=draft,
            draft_kind="mtp",
            # A two-token block verifies one proposal plus its bonus token.
            # Longer blocks add more drafter work than they recover on the
            # short, varied replies served by the chat UI.
            draft_block_size=block_size,
            prefill_step_size=prefill_step_size,
        )
        try:
            for token, _ in steps:
                value = int(token)
                if value in stops:
                    return
                yield value
        finally:
            steps.close()

    return generate



def make_mtp_generator(root, path, *, block=False, round_stats=None,
                       fast_readout=False, depth=3, adaptive_depth=False,
                       adaptive_policy="immediate"):
    lm = root.language_model
    if lm.model_type != "qwen3_5_text":
        raise ValueError("exact Qwen verification requires a Qwen3.5 text target")
    verify = make_block_verifier(lm, fast_readout=fast_readout) if block else None
    draft, _ = load_drafter(str(path), kind="mtp")

    def greedy(logits):
        return logits.argmax(axis=-1)

    def generate(ids, limit, stops):
        if limit <= 0:
            return
        cache = lm.make_cache()
        tokens = mx.array([ids])
        prefill = lm(tokens, cache=cache, return_hidden=True, logits_to_keep=1)
        token = greedy(prefill.logits[:, -1]).item()
        if token in stops:
            return
        yield token
        if limit == 1:
            return
        hidden = prefill.hidden_states[-1]
        draft.reset(root)
        draft.prefill_from_target_hidden(tokens, hidden, token, greedy, greedy=True)
        hidden = hidden[:, -1:]
        remaining = limit - 1
        current_depth = depth
        low_streak = 0
        while remaining:
            started = perf_counter() if round_stats is not None else 0
            block_size = min(current_depth + 1, remaining + 1)
            proposals = draft.draft_block(
                token, hidden, None, block_size, greedy, greedy=True)
            if not verify:
                candidates = proposals[0].tolist()
            if verify and round_stats is not None:
                mx.eval(proposals)
            drafted = perf_counter() if round_stats is not None else 0
            if verify:
                inputs = mx.concatenate([mx.array([[token]]), proposals], axis=1)
                hidden_block, target, transaction = verify(inputs, cache)
                try:
                    mx.eval(target, proposals)
                    choices = target[0].tolist()
                    candidates = proposals[0].tolist()
                    accepted = 0
                    while accepted < len(candidates) and candidates[accepted] == choices[accepted]:
                        accepted += 1
                    emitted = choices[:min(accepted + 1, remaining)]
                    transaction.commit(len(emitted))
                finally:
                    transaction.abort()
                if round_stats is not None:
                    round_stats.append((len(candidates), accepted, drafted - started,
                                        perf_counter() - drafted))
                if adaptive_depth:
                    full = accepted == len(candidates)
                    weak = accepted < min(2, len(candidates))
                    if adaptive_policy == "zero":
                        decrease = accepted == 0
                    elif adaptive_policy == "streak":
                        low_streak = low_streak + 1 if weak else 0
                        decrease = low_streak >= 2
                    else:
                        decrease = weak
                    if decrease:
                        current_depth = max(1, current_depth - 1)
                    elif full and current_depth < depth:
                        low_streak = 0
                        current_depth += 1
                for token in emitted:
                    if token in stops:
                        return
                    yield token
                remaining -= len(emitted)
                if not remaining:
                    return
                hidden = hidden_block[:, accepted:accepted + 1]
                draft.accept_verified_tokens(hidden_block, proposals, accepted, emitted, greedy, greedy=True)
                continue
            states = []
            emitted = []
            accepted = 0
            # Only consume committed inputs. Rejection leaves the target cache
            # exactly one token behind emission, just like ordinary decode.
            for index in range(len(candidates) + 1):
                out = lm(mx.array([[token]]), cache=cache, return_hidden=True)
                states.append(out.hidden_states[-1])
                token = greedy(out.logits[:, -1]).item()
                if token in stops:
                    return
                emitted.append(token)
                yield token
                remaining -= 1
                if not remaining:
                    return
                if index == len(candidates) or token != candidates[index]:
                    break
                accepted += 1
            hidden = states[-1]
            draft.accept_verified_tokens(mx.concatenate(states, axis=1), proposals,
                                         accepted, emitted, greedy, greedy=True)

    return generate


def make_block_verifier(lm, *, fast_readout=False):
    """Verify three proposals in one target pass for unpadded Qwen3.5 text."""
    from mlx_vlm.models.qwen3_5.speculative_verifier import Qwen3_5ExactSpeculativeVerifier

    if lm.model_type != "qwen3_5_text":
        raise ValueError("block verification requires Qwen3.5 text")

    class TargetVerifier(Qwen3_5ExactSpeculativeVerifier):
        @staticmethod
        def _normalize_gated_delta_qk(layer, q, k):
            return layer._normalize_qk(q, k)

    verifier = TargetVerifier()

    def verify_hidden(inputs, cache):
        offset = cache[lm.model.fa_idx].offset
        positions = mx.arange(inputs.shape[1])[None, :] + offset
        out = verifier.verify(lm, inputs, cache=cache, position_ids=positions,
                              return_hidden=True, skip_logits=True)
        hidden = out.hidden_states[-1]
        try:
            return hidden, readout(hidden), out.gdn_states
        except BaseException:
            out.gdn_states.abort()
            raise

    def readout(hidden):
        if fast_readout and lm.args.tie_word_embeddings:
            selected = verifier.quantized_argmax(lm.model.embed_tokens, hidden)
            if selected is not None:
                return selected
        project = lm.model.embed_tokens.as_linear if lm.args.tie_word_embeddings else lm.lm_head
        return project(hidden).argmax(-1)

    return verify_hidden


def make_block_generator(root, path, *, fast_readout=False, depth=3,
                         adaptive_depth=False, adaptive_policy="immediate"):
    return make_mtp_generator(
        root, path, block=True, fast_readout=fast_readout, depth=depth,
        adaptive_depth=adaptive_depth, adaptive_policy=adaptive_policy)
