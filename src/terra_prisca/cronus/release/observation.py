"""From time-integrated exposures to fossils and anonymous, observable summaries."""

from dataclasses import dataclass

import numpy as np
from numba import njit

from .process import AFTER, BEFORE, FOCAL, LOSS, N

BINS = BEFORE + AFTER
MULTIPLE = 8
TIERS = (
    "richness",
    "full1",
    "full4",
    "sparse8",
    "sparse4",
    "sparse1",
    "sparse_repeat",
    "dense4",
    "dense1",
    "dense_repeat",
    "tag_full",
    "tag_sparse",
    "tag_dense",
)


@dataclass(frozen=True)
class Survey:
    effort: np.ndarray
    modifier: np.ndarray
    scale: float
    propensity: np.ndarray
    dense: np.ndarray
    sparse: np.ndarray


def propensities(rng, n):
    return rng.lognormal(-0.5 * 0.6**2, 0.6, size=n)


def sample(rng, exposure, multiplier, rates):
    """Thin one realised rich collection. Coarsening never resamples a taxon."""
    dense = rng.poisson(exposure * multiplier[:, None] * (MULTIPLE * rates))
    return dense, rng.binomial(dense, 1 / MULTIPLE)


def survey(rng, c, *, shift=False):
    scale = np.exp(rng.uniform(np.log(0.05), np.log(0.2)))
    rho = 0.7
    z = rng.normal(size=BINS)
    for j in range(1, BINS):
        z[j] = rho * z[j - 1] + np.sqrt(1 - rho**2) * z[j]
    effort = np.exp(0.5 * z - 0.125)
    modifier = np.ones(BINS)
    modifier[BEFORE : BEFORE + 3] = 0.35
    if shift:
        # Unrecorded collection loss and recovery, in addition to known effort.
        modifier[BEFORE : BEFORE + 5] = (0.12, 0.15, 0.2, 0.3, 0.5)
    p = propensities(rng, len(c.before))
    dense, sparse = sample(rng, c.before, p, scale * effort[:BEFORE])
    return Survey(effort, modifier, scale, p[:N], dense, sparse)


def combine(before, after):
    """Only the original census can link a pre-crisis ID to a later record."""
    out = np.zeros((len(before) + len(after) - N, BINS), dtype=before.dtype)
    out[: len(before), :BEFORE] = before
    out[:N, BEFORE:] = after[:N]
    out[len(before) :, BEFORE:] = after[N:]
    return out


def collect(c, s, h, rng):
    p = np.r_[s.propensity, propensities(rng, len(h.birth) - N)]
    rates = s.scale * s.effort[BEFORE:] * s.modifier[BEFORE:]
    dense, sparse = sample(rng, h.exposure, p, rates)
    full = combine(c.before > 0, h.exposure > 0)
    return full, combine(s.sparse, sparse), combine(s.dense, dense)


@njit(cache=True)
def ranges(counts, width):
    """Counts of first, last, confined and pre-shock lineages spanning each bin.

    These four sets depend only on observed range endpoints. The fourth
    counts taxa seen before the crisis whose last sighting is in or after
    a given post-crisis bin. No gaps, total IDs or row positions enter.
    """
    bins = BINS // width
    out = np.zeros(3 * bins + AFTER // width)
    for i in range(len(counts)):
        first, last = BINS, -1
        for j in range(BINS):
            if counts[i, j] > 0:
                first = min(first, j)
                last = j
        if last < 0:
            continue
        f, l = first // width, last // width
        out[f] += 1
        out[bins + l] += 1
        if f == l:
            out[bins * 2 + f] += 1
        if first < BEFORE:
            for k in range(BEFORE // width, l + 1):
                out[3 * bins + k - BEFORE // width] += 1
    return out


@njit(cache=True)
def repeats(counts, effort):
    """Counts and effort in 4 Myr windows. Predict later sightings from earlier ones."""
    windows = BINS // 4
    features = np.zeros((windows, 12))
    for k in range(windows):
        e = 0.0
        for j in range(4 * k, 4 * k + 4):
            e += effort[j]
        features[k, 0] = e
        for i in range(len(counts)):
            here, next_window, occupied = 0, 0, 0
            for j in range(4 * k, 4 * k + 4):
                here += counts[i, j]
                occupied += counts[i, j] > 0
                if k + 1 < windows:
                    next_window += counts[i, j + 4]
            if here == 0:
                continue
            features[k, 1] += here / e
            features[k, 2] += 1
            features[k, 3] += occupied > 1
            # Absolute early abundance proxy. Later recapture is a separate
            # outcome, never interpreted as a direct measurement of survival.
            group = 0 if here / e < 0.25 else (1 if here / e < 1 else 2)
            features[k, 4 + group] += 1
            features[k, 7 + group] += next_window > 0
        features[k, 10] = features[k, 1] / max(features[k, 2], 1)
        features[k, 11] = features[k, 3] / max(features[k, 2], 1)
    return features.flatten()


def tagged(counts):
    """Supplementary experiment where focal identities are known independently.

    The same 48 lineages are followed. Count observed taxa and finds by
    successive windows, then observed taxa in each window or later.
    """
    windows = (0, 1, 2, 4, 8, AFTER)
    c = counts[:FOCAL, BEFORE:]
    bins = np.add.reduceat(c, windows[:-1], axis=1)
    return np.r_[
        bins.sum(axis=0),
        (bins > 0).sum(axis=0),
        (np.cumsum(bins[:, ::-1], axis=1)[:, ::-1] > 0).sum(axis=0),
    ]


def views(full, sparse, dense, effort, times, signs, deaths):
    """Only the richness and tagged survival controls access event times."""
    richness = N - LOSS + np.r_[0, signs.cumsum()][np.searchsorted(times, np.arange(1, AFTER + 1))]
    thin, rich = ranges(sparse, 1), ranges(dense, 1)
    return (
        richness,
        ranges(full, 1),
        ranges(full, 4),
        ranges(sparse, 8),
        ranges(sparse, 4),
        thin,
        np.r_[thin, repeats(sparse, effort)],
        ranges(dense, 4),
        rich,
        np.r_[rich, repeats(dense, effort)],
        (deaths[:FOCAL, None] > np.array([1, 2, 4, 8, AFTER])).sum(axis=0),
        tagged(sparse),
        tagged(dense),
    )
