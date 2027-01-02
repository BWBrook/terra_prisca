"""Post hoc arithmetic of the primary release contrast. No fitting, resampling or new panels.

Separate fixed focal lineages from the *different* sets of 72 other survivors.
Reconstruct the census alone, and check it against the original simulation.
"""

import json
from argparse import ArgumentParser
from pathlib import Path

import numpy as np

from .experiment import decode, verify
from .observation import TIERS
from .panel import LAYOUTS, METRICS
from .process import COUNT, FOCAL, MODELS, RELEASE, N, census
from .report import mean_interval, table
from .score import METHODS, REPLICATES, group


def parts(c, arm):
    alive = np.ones(N, dtype=bool)
    alive[c.victims[arm]] = False
    w = c.weight[alive]
    a = w * (N / w.sum())
    rates = np.column_stack(
        [
            a,
            c.rate * np.sqrt(a) / np.sqrt(c.weight).mean(),
            c.rate / np.sqrt(a) / (1 / np.sqrt(c.weight)).mean(),
        ]
    )
    return np.stack([rates[:FOCAL].mean(0), rates[FOCAL:].mean(0), rates.mean(0)])


def decisions(run, out, receipt):
    """Partition missed release cases using the frozen thresholds, never refit a rule."""
    predicted = receipt["predictions"]
    verify(run / "scores", predicted["scores"])
    rows = []
    order = np.load(run / "sealed" / "test" / "order.npy")
    for tier in TIERS:
        a = np.load(run / "scores" / f"test_{tier}.npy")
        margins = decode(a, order)[..., 0]
        for i, method in enumerate(METHODS):
            for j, layout in enumerate(LAYOUTS):
                for size in REPLICATES:
                    scores = group(margins[i, j].T, size)
                    limits = [
                        predicted["cutoffs"][f"{tier}/{method}/{layout}/{rival}/{size}"]
                        for rival in MODELS[1:]
                    ]
                    lower, upper = np.array(limits).T
                    rejects_self = (scores < lower).any(axis=1)
                    rival_retained = (scores <= upper).any(axis=1)
                    rows.append(
                        {
                            "tier": tier,
                            "method": method,
                            "layout": layout,
                            "units": size,
                            "n": len(scores),
                            "positive": int((~rejects_self & ~rival_retained).sum()),
                            "self_only": int((rejects_self & ~rival_retained).sum()),
                            "rival_only": int((~rejects_self & rival_retained).sum()),
                            "both": int((rejects_self & rival_retained).sum()),
                        }
                    )
    table(out / "decisions.csv", rows)


def decompose(run, out):
    receipt = json.loads((run / "results" / "receipt.json").read_text())
    inputs = receipt["generation"]
    sealed = run / "sealed" / "test"
    verify(sealed, inputs["sealed"]["test"])
    metrics = np.load(sealed / "metrics.npy")
    n = len(metrics)
    rates = np.empty((n, 2, 3, 3))
    for i in range(n):
        stream = np.random.default_rng([inputs["base"] + 200, i, 0])
        c = census(stream, (i // 8 % 3) / 2)
        for j, arm in enumerate((0, 2)):
            rates[i, j] = parts(c, arm)
    np.testing.assert_allclose(rates[:, :, -1], metrics[:, RELEASE, :, 1:4][:, [0, 2]], atol=1e-12)
    rows = []
    for k, population in enumerate(("same_focal", "other_survivors", "all")):
        for j, name in enumerate(("allocation", "birth", "death")):
            a, b = rates[:, 0, k, j], rates[:, 1, k, j]
            rows.append(
                {
                    "group": population,
                    "measure": name,
                    "rare": a.mean(),
                    "dominant": b.mean(),
                    **mean_interval(b - a),
                }
            )
    out.mkdir(parents=True, exist_ok=False)
    table(out / "composition.csv", rows)

    # Within each matched root subtract the count control's own contrast.
    rows = []
    for name in (
        "first_bud",
        "first_death",
        "focal_dead",
        "focal_seen",
        "early_births",
        "early_deaths",
        "recovered",
        "restricted_time",
        "final_richness",
    ):
        v = metrics[..., METRICS.index(name)]
        diff = v[:, :, 2] - v[:, :, 0]
        for k in (None, 0, 1, 2):
            x = diff if k is None else diff[np.arange(n) // 8 % 3 == k]
            rows.append(
                {
                    "measure": name,
                    "phi": "all" if k is None else k / 2,
                    "n": len(x),
                    "release": x[:, RELEASE].mean(),
                    "count": x[:, COUNT].mean(),
                    **mean_interval(x[:, RELEASE] - x[:, COUNT]),
                }
            )
    table(out / "contrasts.csv", rows)
    decisions(run, out, receipt)
    random_f = metrics[:, RELEASE, 1, METRICS.index("freed")]
    table(
        out / "random_dose.csv",
        [
            {
                "n": len(random_f),
                "mean": random_f.mean(),
                "sd": random_f.std(ddof=1),
                "min": random_f.min(),
                "max": random_f.max(),
            }
        ],
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    decompose(args.run, args.out)
