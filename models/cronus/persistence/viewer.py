"""Make a single offline HTML reader for the frozen accuracy grid and time-mixing check."""

import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import beta

PAGE = Path(__file__).resolve().parent
DATA = PAGE / "results"
NAMES = ("release", "count", "quality", "habitat", "delay", "replay", "common")
GROUPS = ("main-240", "main-960", "main-3840", "weak-3840")
DEPTHS = (4, 6, 8, 12, 16)


def read(name):
    with (DATA / f"{name}.csv").open() as f:
        return list(csv.DictReader(f))


def pack():
    settings = {}
    cases = {
        r["id"]: r
        for r in read("cases")
        if r["family"] == "precision" and float(r["depth"]) in DEPTHS
    }
    measurements = {}
    for name in GROUPS:
        rows = read(name + "-instruments")
        x, y = [
            {
                float(r["level"]): round(100 * float(r["error_rms"]), 1)
                for r in rows
                if r["instrument"] == k and r["kind"] == "sd"
            }
            for k in ("abundance", "effort")
        ]
        measurements[name] = {"a": list(x.values()), "e": list(y.values()), "surveys": {}}
        sur = read(name + "-surveys")
        for depth in DEPTHS:
            cells = [
                r
                for r in sur
                if r["survey"] == "endpoint"
                and r["mechanism"] == "release"
                and float(r["depth"]) == depth
            ]
            measurements[name]["surveys"][depth] = [
                round(sum(float(r["mean_finds"]) for r in cells)),
                *[round(100 * float(r["coverage"]), 1) for r in cells],
            ]
    denom = float(0.05 / 102900)
    lookup = {}
    for r in read("calls"):
        if r["id"] not in cases:
            continue
        case = cases[r["id"]]
        tag = f"{r['series']}/{r['pairs']}/{case['depth']}"
        n = int(r["studies"])
        if n not in lookup:
            vals = np.arange(1, n + 1)
            lookup[n] = np.r_[0, beta.ppf(denom, vals, n - vals + 1)]
        cell = settings.setdefault(tag, {"n": n, "z": []})
        a, e = map(float, (case["a"], case["e"]))
        if len(cell["z"]) != len(y) * list(x).index(a) + list(y).index(e):
            raise ValueError("unordered grid")
        nums = [int(r["calls_" + k]) for k in NAMES]
        lo, hi = lookup[n][nums[0]], 1 - lookup[n][n - max(nums[1:])]
        if int(r["joint"]) != (lo >= 0.8 and hi <= 0.1):
            raise ValueError("gate mismatch")
        cell["z"].append(nums + [int(r["rectangle"]), round(lo * 100, 2), round(hi * 100, 2)])
    if len(settings) != 60 or any(len(v["z"]) != 169 for v in settings.values()):
        raise ValueError("missing panels")
    mixing = {}
    for row in read("timing"):
        key = row["a"] + "/" + row["bias"]
        mixing.setdefault(key, []).append(
            [
                float(row["fraction"]) * 100,
                100 * int(row["calls_release"]) / int(row["studies"]),
                int(row["through"]),
                100
                * max(
                    int(v)
                    for k, v in row.items()
                    if k.startswith("calls_") and k != "calls_release"
                )
                / int(row["studies"]),
            ]
        )
    return {"inputs": measurements, "settings": settings, "timing": mixing}


def viewer():
    template = (PAGE / "reader.html.in").read_text()
    return template.replace("/*DATA*/", json.dumps(pack(), separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    (PAGE / "index.html").write_text(viewer())
