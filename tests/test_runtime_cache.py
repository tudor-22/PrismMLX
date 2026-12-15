from types import SimpleNamespace
import unittest

import mlx.core as mx

from mlx_engine.runtime import generate


class ToyCache:
    def __init__(self):
        self.offset = 0

    @property
    def state(self):
        return mx.array([self.offset])


class ToyEmbedding:
    def __init__(self, vocab_size):
        self.vocab_size = vocab_size

    def as_linear(self, hidden):
        next_token = (hidden[..., 0].astype(mx.int32) + 1) % self.vocab_size
        return mx.eye(self.vocab_size)[next_token]


class ToyInner:
    def __init__(self, vocab_size):
        self.embed_tokens = ToyEmbedding(vocab_size)

    def __call__(self, inputs, cache=None):
        state = cache[0] if isinstance(cache, list) else cache
        state.offset += inputs.shape[1]
        return inputs[..., None].astype(mx.float32)


class ToyModel:
    model_type = "lfm3"

    def __init__(self):
        self.model = ToyInner(32)

    def make_cache(self):
        return [ToyCache()]

    def __call__(self, inputs, cache=None, **_):
        hidden = self.model(inputs, cache=cache)
        return SimpleNamespace(
            logits=self.model.embed_tokens.as_linear(hidden),
            hidden_states=hidden,
        )


class RuntimeCacheTests(unittest.TestCase):
    def test_tracks_exactly_the_tokens_fed_into_the_cache(self):
        model = ToyModel()
        sink = []
        output = list(generate(
            model, [1, 2], 5, set(), 16, True, cache_sink=sink
        ))
        self.assertEqual(output, [3, 4, 5, 6, 7])
        cache, cached_tokens = sink[0]
        self.assertEqual(cached_tokens, [1, 2, 3, 4, 5, 6])
        self.assertEqual(cache[0].offset, 6)

    def test_suffix_prefill_matches_cold_generation(self):
        model = ToyModel()
        sink = []
        list(generate(model, [1, 2], 5, set(), 16, True, cache_sink=sink))
        cache, cached_tokens = sink[0]
        ids = [*cached_tokens, 10]
        cold = list(generate(model, ids, 4, set(), 16, True))
        warm_sink = []
        warm = list(generate(
            model,
            ids[len(cached_tokens):],
            4,
            set(),
            16,
            True,
            cache=cache,
            cached_tokens=cached_tokens,
            cache_sink=warm_sink,
        ))
        self.assertEqual(warm, cold)
        self.assertEqual(warm_sink[0][1][:len(ids)], ids)


if __name__ == "__main__":
    unittest.main()
