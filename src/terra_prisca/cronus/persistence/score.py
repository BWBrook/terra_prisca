"""Only measured covariates and one histogram per arm enter each fixed comparison."""

import numpy as np
from numba import njit
from scipy.stats import t

from .design import CASES, COLUMNS, PAIRS, SURVEYS

N = len(COLUMNS)
T = len(SURVEYS)
MIN_PAIRS = min(PAIRS)
SPECS = np.array([case.code() for case in CASES], float)
MATCHED = np.flatnonzero(SPECS[:, 4] == 0)
INDEPENDENT = np.flatnonzero(SPECS[:, 4] == 1)


@njit(cache=True)
def unseen(data, lo, hi, discard):
    """Expected number of detected species lost on thinning, via Horner's rule."""
    p = 0.0
    for i in range(hi - 1, lo - 1, -1):
        p = discard * (data[i] + p)
    return p


@njit(cache=True)
def contrasts(q, specs, a, e, hits, offsets, data, stride):
    """Mean and second moment in disjoint eights. Never estimate a parameter from the panel."""
    groups = len(a) // (stride * MIN_PAIRS)
    moments = np.zeros((groups, len(specs), N, 2))
    for g in range(groups):
        for pair in range(MIN_PAIRS):
            lo = (g * MIN_PAIRS + pair) * stride
            hi = lo + stride - 1
            for c in range(len(specs)):
                survey, ia, ie = int(specs[c, 0]), int(specs[c, 1]), int(specs[c, 2])
                a0, a1 = a[lo, 0, ia], a[hi, 1, ia]
                direction = 1 if a1 > a0 else (-1 if a1 < a0 else 0)
                delta = 0.0
                if not specs[c, 5]:
                    delta = (
                        e[hi, 1, ie]
                        - e[lo, 0, ie]
                        + specs[c, 3] * (np.log1p(np.exp(a1)) - np.log1p(np.exp(a0)))
                    )
                discard = -np.expm1(-abs(delta))
                row = ((hi * 2 + 1 if delta > 0 else lo * 2) * T + survey) * N
                for k in range(N):
                    diff = float(hits[hi, 1, survey, k]) - hits[lo, 0, survey, k]
                    if discard:
                        lost = unseen(data, offsets[row + k], offsets[row + k + 1], discard)
                        diff = diff - lost if delta > 0 else diff + lost
                    value = direction * diff / q
                    moments[g, c, k, 0] += value / MIN_PAIRS
                    moments[g, c, k, 1] += value * value / MIN_PAIRS
    return moments


def score(records, size):
    args = [records[f] for f in ("a", "e", "hits", "offsets", "data")]
    if args[2].shape != (len(args[0]), 2, T, N) or len(args[0]) % (2 * MIN_PAIRS):
        raise ValueError("incompatible records")
    if args[3][-1] != len(args[4]) or len(args[3]) != args[2].size + 1:
        raise ValueError("histogram offsets")
    return {
        "matched": contrasts(size // 5, SPECS[MATCHED], *args, 1),
        "independent": contrasts(size // 5, SPECS[INDEPENDENT], *args, 2),
    }


def lower(moments, n):
    """Study means and one-sided t lower limits across n independent contrasts."""
    g = n // MIN_PAIRS
    if n not in PAIRS or len(moments) % g:
        raise ValueError("invalid group size")
    x = moments.reshape(len(moments) // g, g, *moments.shape[1:]).mean(axis=1)
    means = x[..., 0]
    variance = x[..., 1] - means**2
    if np.any(variance < -1e-12) or not np.isfinite(x).all():
        raise ArithmeticError("invalid moments")
    se = np.sqrt(np.maximum(variance, 0) / (n - 1))
    return means, means - t.ppf(0.95, n - 1) * se


def predict(records, size):
    """Save anonymous contrasts and both decisions before looking at any keys."""
    from .design import BLOCK, MARGIN

    predictions = score(records, size)
    for name, stride in (("matched", 1), ("independent", 2)):
        for n in PAIRS:
            if n * stride <= BLOCK:
                _, cut = lower(predictions[name], n)
                # 0: no call, 1: clears zero only, 2: clears the practical margin.
                predictions[f"{name}_{n}"] = (cut > 0).astype(np.uint8) + (cut > MARGIN)
    return predictions
