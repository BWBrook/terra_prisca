"""Turn a simulated world into a fossil record, and any fossil record into statistics.

The pilot computes the same summaries for both records. How closely simulated
sampling reproduces actual preservation biases is a separate question.
"""
from __future__ import annotations

import numpy as np

STAT_NAMES = [
    "ln_q_med", "ln_p_med", "ln_q_sd", "ln_p_sd", "ln_q_max", "ln_q_skew",
    "r_D_q", "r_D_p", "slope_D_q", "slope_D_p", "slope_D_net",
    "r_q_p0", "r_q_p1", "r_q_p2", "ac_q", "ac_p",
    "ln_D_med", "ln_D_slope", "ln_D_sd", "ac_D", "ln_q_slope", "ln_p_slope",
    "r_dD_next", "one_bin_frac",
]


ENV_NAMES = ["env_ar1", "env_ar5", "env_ar1_x_D", "env_bimodality", "env_ln_kurt",
             "env_sign_changes", "r_env_D", "r_env_q", "r_env_p"]


def perfect_record(birth, death, edges):
    """True ranges in the same bins, as if every lineage left a fossil throughout its life."""
    nb = len(edges) - 1
    first = np.clip(np.searchsorted(edges, birth, "right") - 1, 0, nb - 1)
    last = np.where(np.isinf(death), nb, np.clip(np.searchsorted(edges, death, "right") - 1, 0, nb - 1))
    return first, last


def env_summary(stress, dt, first, last, edges, noise, rng, step=1.0, skip=2, tail=2):
    """Statistics of a noisy environmental proxy read alongside the fossil record.

    The proxy is the signed stress averaged over `step` Myr, plus white noise of
    `noise` times its own standard deviation. Every statistic is scale-free, since a
    real proxy (temperature, carbon isotopes) comes in units unrelated to the model's.
    """
    k = int(round(step / dt))
    x = stress[: len(stress) // k * k].reshape(-1, k).mean(1)
    x = x + noise * x.std() * rng.standard_normal(len(x))
    x = x / max(x.std(), 1e-9)
    t = (np.arange(len(x)) + 0.5) * step
    N, p, q = rates(first, last, edges)
    lD = np.log(np.maximum(N, 1.0))
    D = np.interp(t, edges[:-1], _detrend(lD, edges[:-1])[0])
    keep = (t > edges[skip]) & (t < edges[-1 - tail])
    x, D, t = x[keep], D[keep], t[keep]
    D = (D - D.mean()) / max(D.std(), 1e-9)
    A = np.column_stack([np.ones(len(x) - 1), x[:-1], x[:-1] * D[:-1]])
    beta, *_ = np.linalg.lstsq(A, x[1:], rcond=None)
    y = (x - x.mean()) / x.std()
    kurt = (y ** 4).mean()
    b = np.digitize(t, edges) - 1
    ub = np.unique(b)
    load = np.array([np.abs(x[b == j]).mean() for j in ub])
    lq, lp = np.log(q[ub] + 1e-3), np.log(p[ub] + 1e-3)
    return np.array([
        beta[1], _r(x[:-5], x[5:]), beta[2], ((y ** 3).mean() ** 2 + 1) / kurt, np.log(kurt),
        np.mean(np.sign(x[1:]) != np.sign(x[:-1])), _r(np.abs(x), D),
        _r(load, _detrend(lq, ub.astype(float))[0]), _r(load, _detrend(lp, ub.astype(float))[0])])


def sample_record(birth, death, edges, psi, sig_bin, sig_lin, rng):
    """Sample lineages into stratigraphic bins.

    edges    bin boundaries in Myr since the start, increasing; the last is the present
    psi      median sampling rate per lineage per Myr
    sig_bin  log-sd of sampling among bins (uneven rock record)
    sig_lin  log-sd of sampling among lineages (some fossilise better)

    Returns (first, last) bin index per recorded lineage. A living lineage with any
    fossil record gets last = number of bins, as for extant genera in Sepkoski's data.
    """
    nb = len(edges) - 1
    keep = death > edges[0]
    b, d = np.asarray(birth)[keep], np.asarray(death)[keep]
    lo = np.maximum(b[:, None], edges[None, :-1])
    hi = np.minimum(d[:, None], edges[None, 1:])
    dur = np.clip(hi - lo, 0.0, None)
    rate = psi * np.exp(sig_bin * rng.standard_normal(nb))[None, :]
    rate = rate * np.exp(sig_lin * rng.standard_normal(len(b)))[:, None]
    hit = rng.random(dur.shape) < -np.expm1(-rate * dur)
    seen = hit.any(axis=1)
    hit, d = hit[seen], d[seen]
    first = hit.argmax(axis=1)
    last = nb - 1 - hit[:, ::-1].argmax(axis=1)
    last = np.where(d > edges[-1], nb, last)
    return first, last


def rates(first, last, edges):
    """Boundary-crosser diversity and per-capita rates per Myr (Foote 2000).

    Returns N at the base of each bin, origination p and extinction q.
    """
    nb = len(edges) - 1
    dt = np.diff(edges)
    first, last = np.asarray(first), np.asarray(last)
    f = np.bincount(first, minlength=nb + 1)
    l = np.bincount(last, minlength=nb + 1)
    # crossing boundary j (between bins j-1 and j): first < j <= last
    N = np.concatenate([[0], np.cumsum(f)[:nb] - np.cumsum(l)[:nb]])  # length nb + 1
    Nb, Nt = N[:-1].astype(float), N[1:].astype(float)
    # through-rangers of bin j: first < j and last > j
    Nbt = Nb - l[:nb] + np.bincount(first[first == last], minlength=nb + 1)[:nb]
    with np.errstate(divide="ignore", invalid="ignore"):
        q = -np.log((Nbt + 0.5) / (Nb + 0.5)) / dt
        p = -np.log((Nbt + 0.5) / (Nt + 0.5)) / dt
    return Nb, np.maximum(p, 0), np.maximum(q, 0)


def _detrend(y, t):
    A = np.column_stack([np.ones_like(t), t])
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    return y - A @ beta, beta[1]


def _r(a, b):
    a, b = a - a.mean(), b - b.mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 0 else 0.0


def _slope(x, y):
    x = x - x.mean()
    v = (x * x).sum()
    return float((x * (y - y.mean())).sum() / v) if v > 0 else 0.0


def summary(first, last, edges, skip=2, tail=2):
    """Whole-record pilot summaries.

    skip and tail trim edge-affected rates. The single-bin fraction describes
    the entire input table. Neither setting implements a temporal holdout.
    """
    N, p, q = rates(first, last, edges)
    nb = len(N)
    sel = slice(skip, nb - tail)
    if (N[sel] < 10).any():
        return np.full(len(STAT_NAMES), np.nan)
    mid = 0.5 * (edges[:-1] + edges[1:])[sel]
    floor = 1e-3
    lq, lp, lD = np.log(q[sel] + floor), np.log(p[sel] + floor), np.log(N[sel])
    dq, sq = _detrend(lq, mid)
    dp, sp = _detrend(lp, mid)
    dD, sD = _detrend(lD, mid)
    net = (p - q)[sel]
    dl = np.diff(dD)
    sdq = dq.std()
    one_bin = np.mean(np.asarray(first) == np.asarray(last))
    return np.array([
        np.median(lq), np.median(lp), sdq, dp.std(), dq.max(),
        ((dq / sdq) ** 3).mean() if sdq > 0 else 0.0,
        _r(dD, dq), _r(dD, dp), _slope(dD, dq), _slope(dD, dp), _slope(dD, net),
        _r(dq, dp), _r(dq[:-1], dp[1:]), _r(dq[:-2], dp[2:]), _r(dq[:-1], dq[1:]), _r(dp[:-1], dp[1:]),
        np.median(lD), sD, dD.std(), _r(dD[:-1], dD[1:]), sq, sp,
        _r(dl[:-1], dl[1:]), one_bin,
    ])
