"""What does Sepkoski's record say about c and g, and what evidence would settle them?

    uv run python -m terra_prisca.cronus.evidence      # needs library.py's output; about 3 minutes

Writes to models/cronus/results/:
  posterior.csv          prior and posterior quantiles for eight parameters
  probabilities.csv      probability of each feedback class and of coupling, before and after the data
  feedback_density.csv   prior and posterior density of g, for the figure
  evidence.csv           variance in c and g recovered from three kinds of evidence, with intervals
  confusion.csv          how often each kind of evidence identifies Medea, Cronus and Gaia
  coverage.csv           interval coverage on 500 held-out worlds
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from . import inference as inf
from .library import PATH

OUT = Path("models/cronus/results")
Q = [0.025, 0.25, 0.5, 0.75, 0.975]
LOGGED = {"lam0", "kappa", "psi", "shock_rate"}
CLASSES = ["Medea (g < -1)", "Cronus (-1 to 1)", "Gaia (g > 1)"]


def regressor(seed=0, oob=True):
    return RandomForestRegressor(500, min_samples_leaf=5, max_features=1 / 3, oob_score=oob,
                                 n_jobs=2, random_state=seed)


def r2(y, f):
    return 1 - ((y - f) ** 2).mean() / y.var()


def bootstrap_r2(y, f, n=400, seed=0):
    """95% interval for out-of-bag R2, resampling worlds."""
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        draws.append(r2(y[i], f[i]))
    return np.quantile(draws, [0.025, 0.975])


def write(name, rows):
    with (OUT / name).open("w", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    print(f"\n{name}")
    for r in rows:
        print("  ", {k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    z = np.load(PATH)
    theta, stats, obs = z["theta"], z["stats"], z["obs"]
    col = inf.PARAM_NAMES.index

    # The real record
    posterior, prob, density = [], [], []
    for k, record in enumerate(["whole record", "to end-Cretaceous"]):
        ok = np.isfinite(stats[:, k]).all(axis=1)
        X, th = stats[ok, k], theta[ok]
        for p in ["c", "g", "s", "lam0", "kappa", "psi", "sig_bin", "shock_rate"]:
            y = np.log(th[:, col(p)]) if p in LOGGED else th[:, col(p)]
            back = np.exp if p in LOGGED else (lambda v: v)
            rf = regressor().fit(X, y)
            w = inf.rf_weights(rf, X, obs[k])
            row = dict(record=record, parameter=p, worlds=int(ok.sum()), oob_r2=float(rf.oob_score_))
            row |= {f"prior_{q}": float(v) for q, v in zip(Q, back(np.quantile(y, Q)))}
            row |= {f"posterior_{q}": float(v) for q, v in zip(Q, back(inf.weighted_quantile(y, w, Q)))}
            posterior.append(row)
            if p == "c":
                prob.append(dict(record=record, statement="c > 0.1", prior=float((y > 0.1).mean()),
                                 posterior=float(w[y > 0.1].sum())))
            if p == "g":
                for name, m in zip(CLASSES, (y < -1, abs(y) <= 1, y > 1)):
                    prob.append(dict(record=record, statement=name, prior=float(m.mean()),
                                     posterior=float(w[m].sum())))
                if k == 0:
                    bins = np.linspace(-3, 3, 9)
                    pr, _ = np.histogram(y, bins, density=True)
                    po, _ = np.histogram(y, bins, weights=w, density=True)
                    density = [dict(g_low=float(a), g_high=float(b), prior=float(u), posterior=float(v))
                               for a, b, u, v in zip(bins[:-1], bins[1:], pr, po)]
    write("posterior.csv", posterior)
    write("probabilities.csv", prob)
    write("feedback_density.csv", density)

    # The same worlds under three kinds of evidence. g means little without coupling, so its
    # scores use worlds with c > 0; c is scored on every usable world.
    sets = {"fossil ranges": stats[:, 0], "perfect ranges": z["perfect"],
            "fossil ranges + environmental proxy": np.hstack([stats[:, 0], z["env"]])}
    ok = np.all([np.isfinite(v).all(axis=1) for v in sets.values()], axis=0)
    coupled = ok & (theta[:, col("c")] > 0)
    evidence, confusion = [], []
    for name, X in sets.items():
        for p, rows in (("g", coupled), ("c", ok)):
            y = theta[rows, col(p)]
            f = regressor().fit(X[rows], y).oob_prediction_
            lo, hi = bootstrap_r2(y, f)
            evidence.append(dict(evidence=name, parameter=p, worlds=int(rows.sum()), r2=float(r2(y, f)),
                                 low=float(lo), high=float(hi)))
        lab = np.digitize(theta[coupled, col("g")], [-1, 1])
        rc = RandomForestClassifier(500, min_samples_leaf=5, class_weight="balanced", oob_score=True,
                                    n_jobs=2, random_state=0).fit(X[coupled], lab)
        pred = rc.oob_decision_function_.argmax(1)
        for a in range(3):
            confusion.append(dict(evidence=name, truth=CLASSES[a]) |
                             {f"called {CLASSES[b]}": float((pred[lab == a] == b).mean()) for b in range(3)})
    write("evidence.csv", evidence)
    write("confusion.csv", confusion)

    # Do the intervals mean what they say?
    ok = np.isfinite(stats[:, 0]).all(axis=1)
    X, th = stats[ok, 0], theta[ok]
    idx = np.random.default_rng(0).permutation(len(th))
    test, train = idx[:500], idx[500:]
    coverage = []
    for p in ("c", "g"):
        y = th[:, col(p)]
        rf = regressor(seed=1, oob=False).fit(X[train], y[train])
        hit = np.zeros(2)
        for i in test:
            lo, a, b, hi = inf.weighted_quantile(y[train], inf.rf_weights(rf, X[train], X[i]), [0.025, 0.25, 0.75, 0.975])
            hit += [a <= y[i] <= b, lo <= y[i] <= hi]
        coverage.append(dict(parameter=p, held_out_worlds=len(test), covered_by_50=float(hit[0] / len(test)),
                             covered_by_95=float(hit[1] / len(test))))
    write("coverage.csv", coverage)


if __name__ == "__main__":
    main()
