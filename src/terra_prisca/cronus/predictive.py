"""Do worlds that resemble the real record reproduce it?

    uv run python -m terra_prisca.cronus.predictive      # needs library.py's output; about 1 minute

Re-simulates, with fresh seeds, the 100 library worlds whose statistics lie nearest the real
record's. Writes models/cronus/results/predictive_stats.csv and genus_curve.csv. The worlds are
chosen on the statistics then checked, so agreement on them is a weak test.
"""

from __future__ import annotations

from multiprocessing import get_context
from pathlib import Path

import numpy as np

from . import fossil, inference as inf
from .evidence import write
from .library import PATH

OUT = Path("models/cronus/results")


def job(a):
    theta, edges, seed = a
    rec, _ = inf.fossilise(theta, edges, seed)
    if rec is None or len(rec[0]) < 100:
        return None
    s = fossil.summary(*rec, edges)
    return (s, fossil.rates(*rec, edges)[0]) if np.isfinite(s).all() else None


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    z = np.load(PATH)
    theta, stats, obs, edges, ma = z["theta"], z["stats"][:, 0], z["obs"][0], z["edges"], z["ma"]
    ok = np.flatnonzero(np.isfinite(stats).all(axis=1))
    near = ok[np.argsort((((stats[ok] - obs) / stats[ok].std(0)) ** 2).sum(1))[:100]]
    jobs = [(theta[i], edges, 9_000_000 + 10 * int(i) + k) for i in near for k in range(4)]
    with get_context("fork").Pool(2) as pool:
        out = [r for r in pool.map(job, jobs, chunksize=8) if r is not None]
    S, N = np.array([r[0] for r in out]), np.array([r[1] for r in out])
    write("predictive_stats.csv", [
        dict(statistic=n, real=float(obs[j]), low=float(np.quantile(S[:, j], 0.025)),
             high=float(np.quantile(S[:, j], 0.975)), percentile=float((S[:, j] < obs[j]).mean() * 100),
             simulations=len(out)) for j, n in enumerate(fossil.STAT_NAMES)])
    real = fossil.rates(z["first"], z["last"], edges)[0]
    q = np.quantile(N, [0.025, 0.25, 0.75, 0.975], axis=0)
    write("genus_curve.csv", [
        dict(boundary_ma=float(ma[j]), genera=int(real[j]), q025=float(q[0, j]), q25=float(q[1, j]),
             q75=float(q[2, j]), q975=float(q[3, j])) for j in range(2, len(ma) - 1)])


if __name__ == "__main__":
    main()
