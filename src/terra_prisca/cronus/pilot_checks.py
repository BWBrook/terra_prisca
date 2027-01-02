"""Two stress tests of the historical pilot, independent of the one-realm experiment.

Reproduce the step-size and no-budget checks from the 2 January review. This
module reads the whole-record library. It never feeds the new classifier.
"""

import json

import numpy as np

from . import fossil
from .evidence import OUT, regressor
from .library import PATH
from .model import Params, simulate


def grid():
    """A deliberately severe setting. Identical seeds give different paths at different steps."""
    p = Params(
        g=0,
        c=1.1,
        lam0=0.22,
        mu0=0.22,
        kappa=1.4,
        s=1.25,
        sig_env=0.32,
        shock_rate=0.04,
        shock_mean=1.4,
        K=1000,
        T=240,
    )
    rows = []
    for step in (0.5, 0.25, 0.125):
        extinct, errors = 0, 0
        for i in range(10000, 10256):
            w = simulate(p.with_(dt=step), i)
            if w.exploded:
                raise OverflowError("incomplete pilot history")
            founders = np.sum(w.parent == -1)
            errors += int(founders + w.n_spec.sum() - w.n_ext.sum() != w.richness[-1])
            extinct += int(w.richness[-1] == 0)
        rows.append({"step": step, "runs": 256, "extinct": extinct, "ledger_errors": errors})
    return rows


def branching(seed, horizon):
    """Independent critical branching, exponential lives and Poisson budding."""
    rng = np.random.default_rng(seed)
    b = np.zeros(1000)
    births, deaths = [], []
    while len(b):
        d = b + rng.exponential(25, len(b))
        births.append(b)
        deaths.append(np.where(d >= horizon, np.inf, d))
        life = np.minimum(d, horizon) - b
        parents = np.repeat(np.arange(len(b)), rng.poisson(0.04 * life))
        b = b[parents] + rng.random(len(parents)) * life[parents]
    return np.concatenate(births), np.concatenate(deaths)


def controls(z):
    x, c = z["stats"], z["theta"][:, 0]
    keep = np.isfinite(x).all(axis=1)
    train, response = x[keep], c[keep]
    forest = regressor().fit(train, response)
    edges = z["edges"]
    rows = [z["obs"]]
    for seed in range(7_000_000, 7_000_256):
        b, d = branching(seed, edges[-1])
        sampled = fossil.sample_record(
            b, d, edges, 0.07, 0, 0, np.random.default_rng(seed + 1_000_000)
        )
        rows.append(fossil.summary(*sampled, edges))
    if not np.isfinite(rows).all():
        raise ArithmeticError("incomplete control")
    # Compute the same all-row leaf weights as the pilot for 257 queries at once.
    scores = np.zeros(len(rows))
    for tree in forest.estimators_:
        leaf = tree.apply(train)
        hits = tree.apply(rows)
        scores += np.bincount(leaf, weights=response > 0.1)[hits] / np.bincount(leaf)[hits]
    scores /= len(forest.estimators_)
    return {
        "draws": len(c),
        "retained": len(train),
        "fraction_c_gt_0.1_drawn": np.mean(c > 0.1),
        "fraction_c_gt_0.1_retained": np.mean(response > 0.1),
        "fossil_weight": scores[0],
        "control_n": len(scores) - 1,
        "mean_control_weight": scores[1:].mean(),
        "controls_at_least_fossil": int(np.sum(scores[1:] >= scores[0])),
    }


if __name__ == "__main__":
    with np.load(PATH) as z:
        result = {"fixed_step": grid(), "coupling": controls(z)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "pilot_checks.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
