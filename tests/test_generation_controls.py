import unittest
from unittest.mock import patch

from mlx_engine.completion_endpoint import (
    DEFAULT_QWEN_CHAT_REPETITION_PENALTY,
    generation_controls,
)
from mlx_engine.runtime import generate_upstream


class _Steps:
    def __init__(self):
        self.closed = False

    def __iter__(self):
        yield 7, None

    def close(self):
        self.closed = True


class GenerationControlTests(unittest.TestCase):
    def test_qwen_chat_enables_a_mild_repetition_penalty_by_default(self):
        self.assertEqual(
            generation_controls({}, is_chat=True, is_qwen=True),
            DEFAULT_QWEN_CHAT_REPETITION_PENALTY,
        )

    def test_raw_qwen_generation_keeps_greedy_default(self):
        self.assertEqual(
            generation_controls({}, is_chat=False, is_qwen=True), 1.0)

    def test_explicit_penalty_can_be_enabled_or_disabled(self):
        self.assertEqual(
            generation_controls(
                {"repetition_penalty": 1.15}, is_chat=True, is_qwen=True),
            1.15,
        )
        self.assertEqual(
            generation_controls(
                {"repetition_penalty": 1}, is_chat=True, is_qwen=True),
            1.0,
        )

    def test_penalty_is_rejected_for_other_models_and_invalid_values(self):
        with self.assertRaises(ValueError):
            generation_controls(
                {"repetition_penalty": 1.1}, is_chat=True, is_qwen=False)
        for value in (0.9, 2.1, True, "1.1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                generation_controls(
                    {"repetition_penalty": value}, is_chat=True, is_qwen=True)
        with self.assertRaises(ValueError):
            generation_controls(
                {"temperature": 0.5}, is_chat=True, is_qwen=True)

    def test_upstream_generator_forwards_repetition_controls(self):
        steps = _Steps()
        with patch(
            "mlx_vlm.generate.ar.generate_step", return_value=steps
        ) as generate_step:
            outputs = list(generate_upstream(
                object(), [1, 2], 8, set(), 128,
                repetition_penalty=1.08, repetition_context_size=64))

        self.assertEqual([7], outputs)
        self.assertEqual(generate_step.call_args.kwargs["repetition_penalty"], 1.08)
        self.assertEqual(
            generate_step.call_args.kwargs["repetition_context_size"], 64)
        self.assertTrue(steps.closed)


if __name__ == "__main__":
    unittest.main()
