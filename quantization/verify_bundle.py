"""Command-line wrapper for the PrismMLX bundle validator."""
import argparse
from pathlib import Path

from mlx_engine.bundle import verify


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    print(f"Verified {verify(parser.parse_args().bundle)} packed tensor bytes")
