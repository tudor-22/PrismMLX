from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import unittest
from unittest.mock import patch

from mlx_engine import server
from mlx_engine.hub import resolve_model


DRAFTER_REPO = "Lottolabs/LFM3-1.7B-DFlash-Drafter"
DRAFTER_REVISION = "12fd1c5b851d49b0b474ca60d52e79d8db912fff"


class DrafterResolutionTests(unittest.TestCase):
    def test_hub_repository_and_revision_are_forwarded_to_snapshot_download(self):
        with patch(
            "mlx_engine.hub.snapshot_download",
            return_value="/tmp/prismmlx-drafter",
        ) as download:
            result = resolve_model(DRAFTER_REPO, DRAFTER_REVISION)
        self.assertEqual(result, Path("/tmp/prismmlx-drafter"))
        download.assert_called_once_with(
            repo_id=DRAFTER_REPO,
            revision=DRAFTER_REVISION,
        )

    def test_server_resolves_hub_drafter_before_loading(self):
        target = Path("/tmp/prismmlx-target")
        drafter = Path("/tmp/prismmlx-drafter")
        with (
            patch.object(server, "resolve_model", side_effect=[target, drafter]) as resolve,
            patch.object(server, "serve") as serve,
        ):
            server.main([
                "tudor-iustin22/LFM3-1.7B-PrismMLX",
                "--draft-model", DRAFTER_REPO,
                "--draft-revision", DRAFTER_REVISION,
            ])
        self.assertEqual(resolve.call_args_list[1].args, (DRAFTER_REPO, DRAFTER_REVISION))
        self.assertIs(serve.call_args.kwargs["dflash_path"], drafter)
        self.assertEqual(
            serve.call_args.kwargs["drafter_label"],
            f"{DRAFTER_REPO}@{DRAFTER_REVISION}",
        )
        self.assertEqual(
            serve.call_args.kwargs["launch_args"]["draft_model"],
            f"{DRAFTER_REPO}@{DRAFTER_REVISION}",
        )
        self.assertEqual(
            serve.call_args.kwargs["launch_args"]["draft_revision"],
            DRAFTER_REVISION,
        )

    def test_local_drafter_directory_is_still_supported(self):
        target = Path("/tmp/prismmlx-target")
        drafter = Path("/tmp/prismmlx-drafter")
        with (
            patch.object(server, "resolve_model", side_effect=[target, drafter]) as resolve,
            patch.object(server, "serve") as serve,
        ):
            server.main([str(target), "--draft-model", str(drafter)])
        self.assertEqual(resolve.call_args_list[1].args, (str(drafter), None))
        self.assertIs(serve.call_args.kwargs["dflash_path"], drafter)

    def test_draft_revision_requires_a_drafter(self):
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            server.main(["/tmp/target", "--draft-revision", DRAFTER_REVISION])


if __name__ == "__main__":
    unittest.main()
