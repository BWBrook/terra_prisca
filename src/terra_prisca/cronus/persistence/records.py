"""Generate independent measurements, anonymous occurrence histograms and a separate key."""

import numpy as np
from numba import njit

from ..release.process import MODELS, RELEASE, REPLAY
from .design import (
    A_INPUT,
    ALTERNATE,
    AUDIT_DEPTH,
    BLOCK,
    CHUNK,
    COLUMNS,
    DEPTH,
    E_INPUT,
    SURVEYS,
)
from .dynamics import census, path

NMODELS = len(MODELS)
NCOL = len(COLUMNS)
NSURVEY = len(SURVEYS)


def lost_counts(rng, groups, weights, n):
    """Shared catalogue, binned only by membership in the two victim sets."""
    masses = np.bincount(groups, weights, minlength=4)
    counts = rng.multinomial(n, masses / masses.sum())
    return counts[[2, 1]] + counts[3]


def instruments(rng, w, victims, effort):
    """Log lost/retained mass and log effort. No endpoint data enter either."""
    log_e = np.log(effort)
    mass = victims @ w
    ratio = np.log(mass / (w.sum() - mass))
    za, ze = rng.standard_normal((2, 2))
    z = rng.standard_normal(len(w))
    groups = 2 * victims[0] + victims[1]
    previous = 0
    lost = np.zeros(2)
    direction = np.array([-0.5, 0.5])
    a = np.empty((2, len(A_INPUT)))
    for j, (kind, x) in enumerate(A_INPUT):
        if kind == "sd":
            a[:, j] = ratio + x * za
        elif kind == "taxon":
            measured = w * np.exp(np.log(x) * z)
            loss = victims @ measured
            a[:, j] = np.log(loss / (measured.sum() - loss))
        elif kind == "bias":
            a[:, j] = ratio + x * direction
        elif kind == "finds":
            lost += lost_counts(rng, groups, w, x - previous)
            a[:, j] = np.log((lost + 0.5) / (x - lost + 0.5))
            previous = x
        elif kind == "tilt":
            tilted = lost_counts(rng, groups, w**x, 400)
            a[:, j] = np.log((tilted + 0.5) / (400 - tilted + 0.5))
        elif kind == "swap":
            # Keep focal tags correct and preserve the known total number lost.
            wrong = victims.copy()
            count = round(x * len(w) / 2)
            possible = np.arange(len(w)) >= len(w) // 5
            for arm in range(2):
                for victim in (True, False):
                    ids = np.flatnonzero((victims[arm] == victim) & possible)
                    wrong[arm, rng.choice(ids, count, replace=False)] = not victim
            loss = wrong @ w
            a[:, j] = np.log(loss / (w.sum() - loss))
        else:
            raise ValueError(kind)
    e = np.empty((2, len(E_INPUT)))
    previous = 0
    controls = np.zeros(2)
    for j, (kind, x) in enumerate(E_INPUT):
        if kind == "sd":
            e[:, j] = log_e + x * ze
        elif kind == "bias":
            e[:, j] = log_e + x * direction
        elif kind == "absent":
            e[:, j] = 0
        elif kind in ("same", "opposite"):
            e[:, j] = log_e + (x if kind == "same" else -x) * za
        elif kind == "controls":
            controls += rng.poisson((x - previous) * effort)
            e[:, j] = np.log((controls + 0.5) / x)
            previous = x
        else:
            raise ValueError(kind)
    return a, e


def hazards_and_survival(rng, w, rate, victims):
    """Return living founder shares, mean integrated exposures and ledger diagnostics."""
    shape = (2, NMODELS, len(w) // 5)
    end, integrated = np.empty(shape), np.empty(shape)
    ledger = np.empty((2, NMODELS, 4), dtype=np.int32)
    for arm, killed in enumerate(victims):
        t, s = np.empty(0), np.empty(0, np.int8)
        for j in range(NMODELS):
            y, avg, times, signs, n = path(rng, w, rate, killed, j, t, s, 2 * len(w))
            if j == RELEASE:
                t, s = times, signs
            if j == REPLAY and (not np.array_equal(times, t) or not np.array_equal(signs, s)):
                raise ArithmeticError("replay changed the richness history")
            end[arm, j], integrated[arm, j] = y, avg
            ledger[arm, j] = n, (signs > 0).sum(), (signs < 0).sum(), (y > 0).sum()
    if np.any(~np.isfinite(end + integrated)) or np.any(end < 0) or np.any(integrated <= 0):
        raise ArithmeticError("bad exposures")
    return end, integrated, ledger


def observe(rng, w, victims, effort, prop, end, integrated):
    """Nested Poisson observations. All alternate survey processes use the same lives."""
    q = len(prop)
    counts = np.empty((2, NSURVEY, NCOL, q), dtype=np.int32)
    living = end > 0
    multiplier = effort[:, None, None] * prop
    initial = w[:q] / (1 - (victims @ w)[:, None] / w.sum())
    surveys = (
        np.sqrt(end),
        np.sqrt(initial[:, None, :]) * living,
        integrated,
        living,
        end,
    )
    j = 0
    for i, value in enumerate(surveys):
        rates = multiplier * value
        last = 0
        for m in DEPTH if i == 0 else AUDIT_DEPTH:
            counts[:, j, :NMODELS] = rng.poisson((m - last) * rates)
            if last:
                counts[:, j, :NMODELS] += counts[:, j - 1, :NMODELS]
            last = m
            j += 1
    if j != NSURVEY - 1 or ALTERNATE != ("initial", "integrated", "neutral", "linear"):
        raise ArithmeticError("survey order changed")
    counts[:, j, :NMODELS] = living
    # No differential survival is possible on this subset. Keep the original
    # denominator by replacing all other focal records with zeros in BOTH arms.
    common = living[:, RELEASE].all(axis=0)
    counts[:, :, -1] = counts[:, :, RELEASE] * common
    if np.any(counts < 0):
        raise OverflowError("invalid count")
    return counts


@njit(cache=True)
def histogram(counts):
    """Store positive multiplicities only. Zero counts follow from the known cohort size."""
    n, q = counts.shape
    lengths = np.empty(n, np.int64)
    hits = np.zeros(n, np.int64)
    for i in range(n):
        lengths[i] = counts[i].max()
    data = np.zeros(lengths.sum(), np.uint16)
    p = 0
    for i in range(n):
        for j in range(q):
            if counts[i, j]:
                hits[i] += 1
                data[p + counts[i, j] - 1] += 1
        p += lengths[i]
    return data, lengths, hits


def chunk(base, split, size, part, roots=CHUNK):
    """Shuffle columns within 32 independent pairs. Independent comparisons use disjoint roots."""
    if size // 5 >= 2**16 or roots % BLOCK or split not in ("main", "weak"):
        raise ValueError("invalid design")
    seed = np.random.SeedSequence([base, int(split == "weak"), size, part])
    start, dynamics, trial, measured, fossil, blind = map(np.random.default_rng, seed.spawn(6))
    keys = np.array([blind.permutation(NCOL) for _ in range(roots // BLOCK)])
    flip = blind.integers(0, 2, size=(roots // 2,)).repeat(2).astype(bool)
    a = np.empty((roots, 2, len(A_INPUT)))
    e = np.empty((roots, 2, len(E_INPUT)))
    ledger = np.empty((roots, 2, NMODELS, 4), np.int32)
    lengths = np.empty((roots, 2, NSURVEY, NCOL), np.int64)
    hits = np.empty_like(lengths)
    values = []
    for i in range(roots):
        w, rate, victims = census(start, size, weak=split == "weak")
        prop = trial.lognormal(-0.18, 0.6, size // 5)
        effort = trial.lognormal(-0.125, 0.5, 2)
        a0, e0 = instruments(measured, w, victims, effort)
        end, avg, ledger[i] = hazards_and_survival(dynamics, w, rate, victims)
        raw = observe(fossil, w, victims, effort, prop, end, avg)
        order = slice(None, None, -1 if flip[i] else 1)
        a[i], e[i] = a0[order], e0[order]
        anonymous = np.take(raw[order], keys[i // BLOCK], axis=2)
        y, l, h = histogram(anonymous.reshape(-1, size // 5))
        values.append(y)
        lengths[i] = l.reshape(lengths[i].shape)
        hits[i] = h.reshape(hits[i].shape)
    if not np.all(np.isfinite(a)) or not np.all(np.isfinite(e)):
        raise ArithmeticError("nonfinite measurement")
    offsets = np.r_[0, np.cumsum(lengths.ravel())]
    records = {"a": a, "e": e, "hits": hits, "offsets": offsets, "data": np.concatenate(values)}
    return records, {"keys": keys, "flip": flip, "ledger": ledger}
