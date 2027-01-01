"""Simulation-based inference: which kind of world left this fossil record?

A library of worlds is drawn from a broad prior, fossilised, and reduced to the
statistics in `fossil.summary`. Random forests trained on the library then map
statistics to parameters. Weighting library worlds by how often they share a leaf
with the observed record gives an approximate posterior (ABC random forests,
Raynal et al. 2019).
"""
from __future__ import annotations

from multiprocessing import get_context

import numpy as np

from .fossil import ENV_NAMES, STAT_NAMES, env_summary, perfect_record, sample_record, summary
from .model import Params, simulate

PARAM_NAMES = ["c", "g", "s", "lam0", "mu_ratio", "K", "m", "kappa", "sig_env", "shock_rate",
               "shock_mean", "k_trend", "turn_trend", "init", "psi", "sig_bin", "sig_lin"]


def draw_prior(rng, p_decoupled=0.2):
    """One draw from the prior, in PARAM_NAMES order. A fifth of worlds have c = 0 exactly."""
    lu = lambda a, b: float(np.exp(rng.uniform(np.log(a), np.log(b))))
    c = 0.0 if rng.random() < p_decoupled else rng.uniform(0.0, 1.2)
    return np.array([
        c, rng.uniform(-3, 3), rng.uniform(0, 1.5), lu(0.02, 0.3), np.exp(0.1 * rng.standard_normal()),
        lu(500, 6000), lu(0.003, 0.1), lu(0.1, 2.0), rng.uniform(0, 0.4), lu(0.005, 0.1),
        rng.uniform(0.2, 2.0), rng.uniform(-0.001, 0.005), rng.uniform(-0.005, 0.001),
        rng.uniform(0.1, 1.0), lu(0.03, 1.0), rng.uniform(0, 1.0), rng.uniform(0, 1.5)])


def to_params(theta, T, dt=0.5):
    d = dict(zip(PARAM_NAMES, theta))
    return Params(c=d["c"], g=d["g"], s=d["s"], lam0=d["lam0"], mu0=d["lam0"] * d["mu_ratio"], K=d["K"],
                  m=d["m"], kappa=d["kappa"], sig_env=d["sig_env"], shock_rate=d["shock_rate"],
                  shock_mean=d["shock_mean"], k_trend=d["k_trend"], turn_trend=d["turn_trend"],
                  init=d["init"], T=T, dt=dt)


def fossilise(theta, edges, seed, dt=0.5):
    """Simulate one world and return its binned fossil ranges (None if it died out or exploded)."""
    d = dict(zip(PARAM_NAMES, theta))
    w = simulate(to_params(theta, edges[-1], dt), seed)
    if w.exploded or w.pops[-1] == 0:
        return None, w
    rng = np.random.default_rng(seed)
    return sample_record(w.birth, w.death, edges, d["psi"], d["sig_bin"], d["sig_lin"], rng), w


def _one(args):
    seed, edges, tails = args
    theta = draw_prior(np.random.default_rng([seed, 1]))
    rec, w = fossilise(theta, edges, seed)
    if rec is None or len(rec[0]) < 100:
        blank = np.full(len(STAT_NAMES), np.nan)
        return theta, np.tile(blank, (len(tails), 1)), blank, np.full(len(ENV_NAMES), np.nan)
    rng = np.random.default_rng([seed, 2])
    env = env_summary(w.stress, w.params.dt, *rec, edges, rng.uniform(0.1, 0.5), rng)
    return (theta, np.array([summary(*rec, edges, tail=k) for k in tails]),
            summary(*perfect_record(w.birth, w.death, edges), edges), env)


def build_library(n, edges, tails=(2,), seed0=1_000_000, workers=2):
    """Simulate `n` prior worlds; `tails` lists how many late bins each fossil statistic set ignores.

    Returns parameters, fossil statistics (one set per tail), statistics of the same
    worlds' perfect records, and statistics of a noisy environmental proxy.
    """
    jobs = [(seed0 + i, edges, tails) for i in range(n)]
    with get_context("fork").Pool(workers) as pool:
        out = pool.map(_one, jobs, chunksize=20)
    return tuple(np.array([o[k] for o in out]) for k in range(4))


def rf_weights(forest, X, x_obs):
    """Leaf-sharing weights of the training rows X for one observation."""
    leaves = forest.apply(X)
    at = forest.apply(np.atleast_2d(x_obs))[0]
    same = leaves == at
    return (same / same.sum(axis=0)).mean(axis=1)


def weighted_quantile(v, w, q):
    o = np.argsort(v)
    cw = np.cumsum(w[o])
    return np.interp(q, cw / cw[-1], np.asarray(v)[o])
