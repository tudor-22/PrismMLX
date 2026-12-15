from pathlib import Path
import unittest
from unittest.mock import patch

from mlx_engine import server
from mlx_engine.hardware import is_a18_pro


class HardwareProfileTests(unittest.TestCase):
    def test_detects_only_apple_a18_pro(self):
        self.assertTrue(is_a18_pro("Apple A18 Pro"))
        self.assertFalse(is_a18_pro("Apple M1 Max"))
        self.assertFalse(is_a18_pro(""))

    def _served_options(self, a18):
        with (
            patch.object(server, "is_a18_pro", return_value=a18),
            patch.object(server, "resolve_model", return_value=Path("/tmp/model")),
            patch.object(server, "serve") as serve,
        ):
            server.main(["model"])
        return serve.call_args.kwargs

    def test_a18_enables_compiled_conv_and_attention_by_default(self):
        options = self._served_options(True)
        self.assertTrue(options["compile_conv"])
        self.assertTrue(options["optimized_attention"])
        self.assertTrue(options["auto_qwen_mtp"])
        self.assertEqual(options["launch_args"]["hardware_profile"], "a18-pro")

    def test_other_hardware_keeps_previous_defaults(self):
        options = self._served_options(False)
        self.assertFalse(options["compile_conv"])
        self.assertFalse(options["optimized_attention"])
        self.assertFalse(options["auto_qwen_mtp"])
        self.assertEqual(options["launch_args"]["hardware_profile"], "default")

    def test_a18_defaults_can_be_disabled(self):
        with (
            patch.object(server, "is_a18_pro", return_value=True),
            patch.object(server, "resolve_model", return_value=Path("/tmp/model")),
            patch.object(server, "serve") as serve,
        ):
            server.main([
                "model",
                "--no-compile-conv",
                "--no-optimized-attention",
            ])
        options = serve.call_args.kwargs
        self.assertFalse(options["compile_conv"])
        self.assertFalse(options["optimized_attention"])


if __name__ == "__main__":
    unittest.main()
