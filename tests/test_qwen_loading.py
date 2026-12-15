import unittest

from mlx_engine.loading import text_executor


class QwenLoadingTests(unittest.TestCase):
    def test_composite_qwen_wrapper_selects_language_model(self):
        language_model = object()

        class Composite:
            pass

        root = Composite()
        root.language_model = language_model
        self.assertIs(text_executor(root), language_model)


if __name__ == "__main__":
    unittest.main()
