"""Reconstruct selected decisions from occurrence histograms, never loading saved scores.

This file deliberately does not import the simulator, scoring code or panel builder.
Run with uv run --locked python models/cronus/persistence/verify.py DIRECTORY
after decoding. It also checks the identity of all raw and derived files.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import t

MECHANISMS = ("release", "count", "quality", "habitat", "delay", "replay", "common")
# Each entry selects (family, depth, abundance input, effort input) in output tables.
# Values are positions of the survey and *observed* log measurements in raw records.
CASES = {
    ("truth", 0, 0, 0): (19, 0, 0),
    ("raw", 8, 0, 0): (8, 0, 0),
    ("precision", 4, 0, 0): (6, 0, 0),
    ("precision", 6, 0.2, 0.05): (7, 4, 2),
    ("precision", 8, 0.2, 0.05): (8, 4, 2),
    ("precision", 8, 0.4, 0.1): (8, 7, 4),
    ("calibration", 8, 400, 400): (8, 13 + 6 + 4 + 18 + 4, 13 + 18 + 3 + 4),
    ("independent", 8, 0.2, 0.05): (8, 4, 2),
}


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check(path, expected):
    if sha(path) != expected:
        raise ValueError(f"checksum mismatch at {path}")


def expand(raw, survey):
    """Expand just one sensor to explicit (row, positive count, multiplicity) triples."""
    edges = raw["offsets"]
    rows = np.arange(len(edges) - 1).reshape(raw["hits"].shape)[:, :, survey, :].ravel()
    start = edges[rows]
    lengths = edges[rows + 1] - start
    labels = np.repeat(np.arange(len(rows)), lengths)
    k = np.arange(1, len(labels) + 1) - (lengths.cumsum() - lengths)[labels]
    index = start[labels] + k - 1
    return labels, k, raw["data"][index]


def contrasts(raw, key, size):
    data = {}
    inspected = {}
    length = len(raw["hits"])
    for choice, (sensor, mass, effort) in CASES.items():
        if sensor not in inspected:
            inspected[sensor] = expand(raw, sensor)
        labels, k, frequency = inspected[sensor]
        family = choice[0]
        stride = 2 if family == "independent" else 1
        left = np.arange(0, length, stride)
        right = left + stride - 1
        R = np.exp(raw["a"][:, :, mass])
        U = np.exp(raw["e"][:, :, effort]) * np.sqrt(1 + R)
        keep = np.ones_like(U)
        if family not in ("truth", "raw"):
            target = np.minimum(U[left, 0], U[right, 1])
            keep[left, 0] = target / U[left, 0]
            keep[right, 1] = target / U[right, 1]
        # Direct powers, no Horner recurrence or code shared with the scoring program.
        seen = np.bincount(
            labels,
            weights=frequency * (1 - (1 - keep.ravel()[labels // 7]) ** k),
            minlength=length * 2 * 7,
        ).reshape(length, 2, 7)
        observed = (seen[right, 1] - seen[left, 0]) / (size // 5)
        observed *= np.sign(R[right, 1] - R[left, 0])[:, None]
        decoded = np.empty_like(observed)
        for g, columns in enumerate(key["keys"]):
            sl = slice(g * 32 // stride, (g + 1) * 32 // stride)
            decoded[sl, columns] = observed[sl]
        if family == "truth":
            survival = key["ledger"][..., 3].astype(float)
            expected = (survival[:, 1] - survival[:, 0]) / (size // 5)
            true_ratio = R.copy()
            swapped = key["flip"]
            true_ratio[swapped] = true_ratio[swapped, ::-1]
            expected *= np.sign(true_ratio[:, 1] - true_ratio[:, 0])[:, None]
            np.testing.assert_allclose(decoded[:, :6], expected, atol=1e-14)
            np.testing.assert_array_equal(decoded[:, 6], 0)
        data[choice] = decoded
    return data


def compare(values, out, prefix):
    nchecked = 0
    for pairs in (8, 16, 32):
        with (out / f"{prefix}-{pairs}.csv").open() as f:
            for row in csv.DictReader(f):
                spec = row["family"], float(row["depth"]), float(row["a"]), float(row["e"])
                if spec not in values:
                    continue
                x = np.concatenate(values[spec]).reshape(-1, pairs, 7)
                mu = x.mean(axis=1)
                cut = mu - t.isf(0.05, pairs - 1) * x.std(axis=1, ddof=1) / np.sqrt(pairs)
                if int(row["studies"]) != len(x):
                    raise ValueError("wrong denominator")
                for i, col in enumerate(MECHANISMS):
                    if i == 6 and spec[0] == "independent":
                        continue
                    np.testing.assert_allclose(
                        float(row["mean_" + col]), mu[:, i].mean(), atol=1e-10
                    )
                    for label, delta in (("calls_", 0.01), ("zero_", 0)):
                        actual = np.count_nonzero(cut[:, i] > delta)
                        if int(row[label + col]) != actual:
                            raise ValueError(f"failed {prefix}, {pairs}, {spec}, {col}, {label}")
                        nchecked += 1
    if nchecked != 2 * (7 * 7 * 3 + 6 * 2):
        raise ValueError("missing comparisons")
    print(f"{prefix} verified {nchecked} separate decision totals")


def verify(root):
    out = root / "results"
    result = json.loads((out / "receipt.json").read_text())
    raw = json.loads((root / "generation.json").read_text())
    pred = json.loads((root / "predictions.json").read_text())
    check(root / "generation.json", result["generation"])
    check(root / "predictions.json", result["predictions"])
    if result["generation"] != pred["generation"] or raw["source"] != pred["source"]:
        raise ValueError("broken input linkage")
    for name, expected in result["tables"].items():
        check(out / name, expected)
    for split, size, parts in raw["plan"]:
        prefix = f"{split}-{size}"
        values = {c: [] for c in CASES}
        for j in range(parts):
            name = f"{prefix}-{j:03d}.npz"
            obs = root / "records" / name
            key = root / "sealed" / name
            check(obs, raw["records"][name])
            check(key, raw["sealed"][name])
            check(root / "scores" / name, pred["scores"][name])
            with (
                np.load(obs, allow_pickle=False) as records,
                np.load(key, allow_pickle=False) as keys,
            ):
                for spec, v in contrasts(dict(records), dict(keys), size).items():
                    values[spec].append(v)
        compare(values, out, prefix)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    verify(parser.parse_args().directory)
