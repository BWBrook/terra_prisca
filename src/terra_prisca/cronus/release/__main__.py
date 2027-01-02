"""Run the one-realm experiment in explicit, reproducible stages."""

import argparse
from pathlib import Path

from .experiment import generate, reveal, score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "reveal", "all"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--practice", action="store_true", help="generate small independent data")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.stage in ("generate", "all"):
        generate(args.directory, args.workers, args.practice)
    if args.stage in ("score", "all"):
        score(args.directory)
    if args.stage in ("reveal", "all"):
        reveal(args.directory)


if __name__ == "__main__":
    main()
