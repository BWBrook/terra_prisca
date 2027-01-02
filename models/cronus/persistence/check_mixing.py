"""Check timing results from anonymised survey records without using the scoring code."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import t

FRACTION = (0, 0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5, 1)
SPECS = [
    (a, e, b) for a, e in ((0, 0), (0.2, 0.05), (0.3, 0.1), (0.4, 0.1)) for b in (-0.05, 0, 0.05)
]
COLS = ("release", "count", "quality", "habitat", "delay", "replay", "common", "concordant")


def check(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"changed {path}")


def rebuild(data, key, spec):
    """Evaluate direct indicator expectations on the supplied positive count histograms."""
    measured, hits, edges = data["measured"], data["hits"], data["edge"]
    base = hits.astype(float)
    z = measured[:, spec]
    logu = z[:, 1] + 0.5 * np.logaddexp(0, z[:, 0])
    high = logu.argmax(axis=1)
    discard = 1 - np.exp(logu.min(1) - logu.max(1))
    idx = np.arange(len(base))
    row = np.arange(len(edges) - 1).reshape(hits.shape)[idx, :, high, :].ravel()
    start, size = edges[row], edges[row + 1] - edges[row]
    label = np.repeat(np.arange(len(row)), size)
    k = np.arange(1, len(label) + 1) - (size.cumsum() - size)[label]
    freq = data["data"][start[label] + k - 1]
    lost = np.bincount(label, weights=freq * discard[label // 96] ** k, minlength=len(row))
    base[idx, :, high, :] -= lost.reshape(len(base), 12, 8)
    sign = np.sign(z[:, 0, 1] - z[:, 0, 0])
    x = (base[:, :, 1] - base[:, :, 0]) * sign[:, None, None] / 768
    y = x.reshape(-1, 8, 12, 8)
    m = y.mean(1)
    votes = m > 0.01 + t.isf(0.05, 7) * y.std(axis=1, ddof=1) / np.sqrt(8)
    decoded = np.empty_like(m)
    passed = np.empty_like(votes)
    for i, perm in enumerate(key):
        decoded[i][:, perm] = m[i]
        passed[i][:, perm] = votes[i]
    return decoded.sum(0), passed.sum(0)


def verify(root):
    out = root / "results"
    r = json.loads((out / "timing.json").read_text())
    check(root / "anonymous.json", r["anonymous"])
    for file, sha in r["tables"].items():
        check(out / file, sha)
    hashes = json.loads((root / "anonymous.json").read_text())
    totals = np.zeros((12, 12, 8), np.int64)
    means = np.zeros_like(totals, float)
    specs = [1, 4, 5, 7]
    for part, entry in enumerate(hashes["parts"]):
        name = f"{part:03d}.npz"
        for category, value in entry.items():
            check(root / category / name, value)
        with np.load(root / "records" / name) as raw, np.load(root / "sealed" / name) as sealed:
            data = dict(raw)
            for j in specs:
                avg, num = rebuild(data, sealed["keys"], j)
                totals[j] += num
                means[j] += avg
    checked = 0
    with (out / "timing.csv").open() as f:
        for row in csv.DictReader(f):
            spec = SPECS.index(tuple(float(row[k]) for k in ("a", "e", "bias")))
            level = FRACTION.index(float(row["fraction"]))
            if spec not in specs:
                continue
            for k, field in enumerate(COLS):
                if int(row["calls_" + field]) != totals[spec, level, k]:
                    raise ValueError("inconsistent decision count")
                np.testing.assert_allclose(
                    float(row["mean_" + field]),
                    means[spec, level, k] / int(row["studies"]),
                    atol=1e-10,
                )
                checked += 1
    if checked != 384:
        raise ValueError("missing timing records")
    print(f"Recomputed {checked} decision totals and mean contrasts from time-mixed surveys")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    verify(p.parse_args().directory)
