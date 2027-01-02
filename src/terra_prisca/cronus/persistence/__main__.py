"""Run from the project root under uv. See models/cronus/persistence/protocol.md."""

import argparse
from pathlib import Path

from .experiment import decode, generate, score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "decode"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--practice", action="store_true")
    args = parser.parse_args()
    if args.stage != "generate" and args.practice:
        parser.error("the generation receipt determines the seed")
    if args.stage == "generate":
        generate(args.directory, args.workers, args.practice)
    elif args.stage == "score":
        score(args.directory, args.workers)
    else:
        decode(args.directory)


if __name__ == "__main__":
    main()
