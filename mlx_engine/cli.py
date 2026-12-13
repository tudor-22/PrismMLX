"""PrismMLX command line."""
import sys


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in {"-h", "--help"}:
        print("usage: prism-mlx {serve,generate} ...")
        return 0
    command, *rest = argv
    if command == "serve":
        from .server import main as serve_main
        return serve_main(rest)
    if command == "generate":
        from .__main__ import main as generate_main
        return generate_main(rest)
    raise SystemExit(f"unknown command {command!r}; expected 'serve' or 'generate'")
