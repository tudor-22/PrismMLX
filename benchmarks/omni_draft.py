"""Evaluate a pretrained LFM3 block drafter on the Omni text backbone."""
import argparse
import copy
import json
from pathlib import Path
from time import perf_counter

import mlx.core as mx
from mlx_vlm.models.base import create_attention_mask, create_ssm_mask
from tokenizers import Tokenizer

from mlx_engine.loading import load_text_model


class BlockDraft:
    def __init__(self, path, target):
        self.w = mx.load(str(path / "model.safetensors"))
        self.cfg = json.loads((path / "config.json").read_text())
        self.vocab = mx.array(json.loads((path / "draft_vocab.json").read_text()))
        self.embed = target.model.embed_tokens
        self.head = [a[self.vocab] for a in (self.embed.weight, self.embed.scales, self.embed.biases)]
        mx.eval(self.head, self.w)

    def project_context(self, taps):
        x = mx.concatenate([mx.fast.rms_norm(h, None, 1e-6) for h in taps], axis=-1)
        return mx.fast.rms_norm(x @ self.w["fc.weight"].T, self.w["hidden_norm.weight"], 1e-5)

    def propose(self, anchor, ctx, pos):
        w, cfg = self.w, self.cfg
        h = self.embed(mx.array([[anchor]])) + w["ctx_gain"] * ctx[:, -1:] + w["mask"]
        width = cfg["head_dim"]

        def heads(x, n):
            return x.reshape(1, -1, n, width).transpose(0, 2, 1, 3)

        def rope(x, offset):
            return mx.fast.rope(x, width, traditional=False, base=cfg["theta"], scale=1, offset=offset)

        for i in range(cfg["layers"]):
            prefix = f"layers.{i}."
            def norm(x, name):
                return mx.fast.rms_norm(x, w[prefix + name + ".weight"], 1e-5)
            def linear(x, name):
                return x @ w[prefix + name + ".weight"].T
            x = norm(h, "n1")
            source = mx.concatenate([ctx, x], axis=1)
            q = rope(norm(heads(linear(x, "q"), cfg["heads"]), "q_norm"), pos)
            k = rope(norm(heads(linear(source, "k"), cfg["kv_heads"]), "k_norm"), pos - ctx.shape[1])
            v = heads(linear(source, "v"), cfg["kv_heads"])
            a = mx.fast.scaled_dot_product_attention(q, k, v, scale=width**-0.5)
            h = h + linear(a.transpose(0, 2, 1, 3).reshape(h.shape), "o")
            x = norm(h, "n2")
            gate = linear(x, "gate")
            h = h + linear((gate * mx.sigmoid(gate)) * linear(x, "up"), "down")
        h = mx.fast.rms_norm(h[:, 1:], w["norm.weight"], 1e-5)
        scores = mx.quantized_matmul(h, *self.head, bits=self.embed.bits,
                                     group_size=self.embed.group_size, mode=self.embed.mode)
        return self.vocab[scores.argmax(-1)][0].tolist()


def forward(model, tokens, cache, tap_ids):
    h = model.model.embed_tokens(mx.array([tokens]))
    taps = []
    for index, (layer, state) in enumerate(zip(model.layers, cache)):
        if layer.is_attention_layer:
            window = model.config.sliding_window if layer.layer_type == "sliding_attention" else None
            mask = create_attention_mask(h, state, window_size=window)
        else:
            mask = create_ssm_mask(h, state)
        h = layer(h, mask, state)
        if index in tap_ids:
            taps.append(h)
    logits = model.model.embed_tokens.as_linear(model.model.embedding_norm(h))
    logits[..., model._placeholder_ids] = -mx.inf
    return logits.argmax(-1)[0].tolist(), taps


def decode(model, draft, ids, stops, limit, depth, single_step=False):
    cache = model.make_cache()
    tap_ids = draft.cfg["taps"]
    choices, taps = forward(model, ids, cache, tap_ids)
    anchor = choices[-1]
    output = []
    accepted = []
    context = draft.project_context(taps)
    pos = len(ids)
    while anchor not in stops and len(output) < limit:
        output.append(anchor)
        if len(output) == limit:
            break
        proposals = draft.propose(anchor, context, pos)[:min(depth, limit-len(output))]
        block = [anchor, *proposals]
        if single_step:
            positions = []
            choices = []
            n = 0
            for i, candidate_input in enumerate(block):
                choice, one_tap = forward(model, [candidate_input], cache, tap_ids)
                positions.append(one_tap)
                choices.append(choice[0])
                if i == len(proposals) or choice[0] != proposals[i]:
                    break
                if choice[0] in stops:
                    return output, accepted
                output.append(choice[0])
                n += 1
            taps = [mx.concatenate(parts, axis=1) for parts in zip(*positions)]
        else:
            snapshot = copy.deepcopy(cache)
            choices, taps = forward(model, block, cache, tap_ids)
            n = 0
            while n < len(proposals) and proposals[n] == choices[n]:
                if proposals[n] in stops:
                    return output, accepted
                output.append(proposals[n])
                n += 1
            if len(output) == limit:
                break
            if n < len(proposals):
                cache = snapshot
                choices, taps = forward(model, block[:n+1], cache, tap_ids)
        accepted.append(n)
        if len(output) == limit:
            break
        anchor = choices[n]
        context = mx.concatenate([context, draft.project_context(taps)], axis=1)[:, -draft.cfg["window"]:]
        pos += n+1
    return output, accepted


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    parser.add_argument("draft", type=Path)
    parser.add_argument("--depth", type=int, default=3, choices=range(1, 8))
    parser.add_argument("--single-step", action="store_true")
    args = parser.parse_args()
    model, config = load_text_model(args.model)
    draft = BlockDraft(args.draft, model)
    prompt = json.loads(Path("benchmarks/neo-lfm3-omni-text.jsonl").read_text().splitlines()[-1])["prompt"]
    ids = Tokenizer.from_file(str(args.model/"tokenizer.json")).encode(prompt, add_special_tokens=False).ids
    eos = config["eos_token_id"]
    stops = {eos} if isinstance(eos, int) else set(eos)
    for limit in [4, 96]:
        start = perf_counter()
        tokens, rounds = decode(model, draft, ids, stops, limit, args.depth, args.single_step)
        print(json.dumps(dict(tokens=tokens, seconds=perf_counter()-start,
                              accepted=rounds, depth=args.depth)), flush=True)


if __name__ == "__main__":
    main()
