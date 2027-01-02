"""Compact public tables. Full diagnostics regenerate from the fixed protocol."""

import argparse
import csv
import hashlib
import json
import shutil
from pathlib import Path

ARMS = ("release", "count", "quality", "habitat", "delay", "replay", "common")
DESIGN = (
    "id",
    "family",
    "depth",
    "a",
    "e",
    "exponent",
    "survey",
    "abundance",
    "effort",
    "layout",
    "method",
)
KEYS = ("series", "pairs", "id", "studies")
CALLS = KEYS + tuple("calls_" + name for name in ARMS) + ("joint", "rectangle")
ZERO = ("series", "pairs", "id") + tuple("zero_" + name for name in ARMS)
EFFECTS = ("series", "id") + tuple("mean_" + name for name in ARMS)


def write(file, rows, fields):
    with file.open("x", newline="") as f:
        stream = csv.DictWriter(f, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        stream.writeheader()
        stream.writerows(rows)


def compact(src, dst):
    receipt = json.loads((src / "receipt.json").read_text())
    for filename, expected in receipt["tables"].items():
        if hashlib.sha256((src / filename).read_bytes()).hexdigest() != expected:
            raise ValueError(f"changed table {filename}")
    dst.mkdir(parents=True)
    specs, calls, effects = {}, [], []
    for group in receipt["design"]:
        for pairs in (8, 16, 32):
            with (src / f"{group}-{pairs}.csv").open() as f:
                for row in csv.DictReader(f):
                    spec = {name: row[name] for name in DESIGN}
                    if specs.setdefault(row["id"], spec) != spec:
                        raise ValueError("case numbering")
                    row.update(series=group, pairs=pairs)
                    calls.append(row)
                    if pairs == 8:
                        effects.append(row)
        for x in ("instruments", "surveys", "balance"):
            filename = f"{group}-{x}.csv"
            shutil.copyfile(src / filename, dst / filename)
    write(dst / "cases.csv", specs.values(), DESIGN)
    write(dst / "calls.csv", calls, CALLS)
    write(dst / "zero.csv", calls, ZERO)
    write(dst / "effects.csv", effects, EFFECTS)
    shutil.copyfile(src / "receipt.json", dst / "receipt.json")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    compact(args.results, args.destination)
