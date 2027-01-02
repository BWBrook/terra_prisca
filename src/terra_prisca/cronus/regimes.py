"""Check the simulator against theory: biotic feedback, and the pace of recovery.

    uv run python -m terra_prisca.cronus.regimes

Writes models/cronus/results/regimes.csv (richness against g, with and without external
shocks) and models/cronus/results/recovery.csv (time to recover halfway from a 70% loss).
"""

from __future__ import annotations

from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

from . import theory
from .model import Params, simulate

OUT = Path("models/cronus/results")
BASE = Params(c=0.5, s=0.7, lam0=0.05, mu0=0.05, K=2000, kappa=0.5, sig_env=0.1, T=500.0)
G = np.sort(np.append(np.round(np.arange(-3.0, 3.01, 0.5), 2), [-1.25, -0.75]))


def crises(rich, dt, window=5.0, loss=0.3):
    """Count separate episodes in which richness falls by `loss` or more within `window` Myr."""
    k = int(window / dt)
    x = np.asarray(rich, float)
    peak = np.array([x[max(0, i - k):i + 1].max() for i in range(len(x))])
    hit = x < (1 - loss) * peak
    return int((hit[1:] & ~hit[:-1]).sum() + hit[0])


def feedback_job(a):
    g, shocks, seed = a
    w = simulate(BASE.with_(g=float(g), shock_rate=0.02 if shocks else 0.0, shock_mean=1.2), seed)
    x = w.pops / w.p_ref
    return dict(g=g, external_shocks=shocks, seed=seed, mean_fullness=x.mean(), min_fullness=x.min(),
                cv_richness=w.richness.std() / w.richness.mean(),
                crises=crises(w.richness, w.params.dt), mean_energy=w.energy.mean())


def recovery_job(a):
    c, lam = a
    p = Params(c=c, s=0, m=0, R=1, K=3000, lam0=lam, mu0=lam, T=100, init=0.3,
               shock_rate=0.0, sig_env=0.0, g=0.0)
    runs = [simulate(p, i) for i in range(12)]
    eq = simulate(p.with_(init=1.0, T=300), 99)
    turnover = eq.n_spec.sum() / eq.richness.sum() / p.dt
    t = runs[0].t
    x = np.mean([np.log(w.richness / w.p_ref) for w in runs], axis=0)
    pred = theory.recovery_curve(x[0], c, turnover, t)
    half = lambda y: float(t[np.argmax(y > x[0] / 2)])
    return dict(c=c, lam0=lam, half_recovery_simulated=half(x), half_recovery_theory=half(pred),
                ratio=half(x) / half(pred))


if __name__ == "__main__":
    with get_context("spawn").Pool(2) as pool:
        df = pd.DataFrame(pool.map(feedback_job, [(g, sh, 100 + r) for g in G for sh in (False, True)
                                                  for r in range(12)], chunksize=4))
        rec = pd.DataFrame(pool.map(recovery_job, [(c, lam) for c in (0.25, 0.5, 1.0) for lam in (0.05, 0.1)]))
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "regimes.csv", index=False, float_format="%.5g", lineterminator="\n")
    rec.to_csv(OUT / "recovery.csv", index=False, float_format="%.4g", lineterminator="\n")
    print(df.groupby(["external_shocks", "g"])[["mean_fullness", "cv_richness", "crises"]].mean().round(3).to_string())
    print(rec.round(3).to_string())
