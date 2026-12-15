import unittest
from unittest.mock import patch

from mlx_engine.qwen_verifier import make_native_mtp_generator


class _Steps:
    def __init__(self):
        self.closed = False

    def __iter__(self):
        yield 42, None

    def close(self):
        self.closed = True


class QwenVerifierTests(unittest.TestCase):
    def test_native_mtp_uses_short_verification_blocks(self):
        steps = _Steps()
        with (
            patch("mlx_engine.qwen_verifier._load_qwen_mtp", return_value=object()),
            patch(
                "mlx_vlm.generate.ar.generate_step", return_value=steps
            ) as generate_step,
        ):
            generated = make_native_mtp_generator(object(), "target")
            outputs = list(generated([1, 2], 8, set()))

        self.assertEqual([42], outputs)
        self.assertEqual(generate_step.call_args.kwargs["draft_block_size"], 2)
        self.assertTrue(steps.closed)


if __name__ == "__main__":
    unittest.main()
