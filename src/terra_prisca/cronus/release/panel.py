"""Matched panels, deterministic random streams, and privileged checks kept out of scoring."""

import numpy as np

from .observation import TIERS, collect, survey, views
from .process import (
    AFTER,
    ARMS,
    BEFORE,
    COUNT,
    FOCAL,
    LOSS,
    MODELS,
    RELEASE,
    REPLAY,
    TARGET,
    WINDOW,
    N,
    census,
    evolve,
)

LAYOUTS = ("single", "paired", "both")
METRICS = (
    "freed",
    "budget_per_survivor",
    "birth_hazard",
    "death_hazard",
    "log_focal_ratio",
    "first_bud",
    "first_death",
    "focal_dead",
    "focal_seen",
    "early_births",
    "early_deaths",
    "recovered",
    "restricted_time",
    "extinct",
    "final_richness",
    "sparse_coverage",
    "dense_coverage",
    "sparse_post_finds",
    "dense_post_finds",
    "post_taxa",
    "ledger_size",
)


def diagnostics(c, arm, h, full, sparse, dense):
    """A first event is the focal lineage's own first bud or death in [0,2)."""
    survivor_weight = c.weight.sum() - c.weight[c.victims[arm]].sum()
    living = N - LOSS + np.cumsum(h.signs)
    final = living[-1] if len(living) else N - LOSS
    if final != np.isinf(h.death).sum():
        raise AssertionError("invalid final population")
    if np.any(~np.isfinite(h.exposure)) or np.any(h.exposure < 0):
        raise ArithmeticError("invalid exposure")
    if c.phi == 1 and final > 0 and np.max(np.abs(h.exposure.sum(axis=0) - N)) > 1e-7:
        raise ArithmeticError("budget drift")
    hit = np.flatnonzero(living >= TARGET)
    early = np.searchsorted(h.times, WINDOW)
    which, first = np.unique(h.actor[:early], return_index=True)
    choices = h.signs[first[which < FOCAL]]
    prob = h.immediate[:FOCAL]
    post = np.count_nonzero(full[:, BEFORE:].any(axis=1))
    return (
        1 - survivor_weight / N,
        N / (N - LOSS),
        *h.immediate.mean(axis=0),
        np.log(prob[:, 0] / prob[:, 1]).mean(),
        (choices == 1).sum() / FOCAL,
        (choices == -1).sum() / FOCAL,
        (h.death[:FOCAL] < WINDOW).mean(),
        (sparse[:FOCAL, BEFORE : BEFORE + WINDOW] > 0).any(axis=1).mean(),
        (h.signs[:early] == 1).sum(),
        (h.signs[:early] == -1).sum(),
        bool(len(hit)),
        h.times[hit[0]] if len(hit) else AFTER,
        final == 0,
        final,
        np.count_nonzero(sparse[:, BEFORE:].any(axis=1)) / post,
        np.count_nonzero(dense[:, BEFORE:].any(axis=1)) / post,
        sparse[:, BEFORE:].sum(),
        dense[:, BEFORE:].sum(),
        post,
        len(h.birth),
    )


def panel(seed, index, mode="standard"):
    """Generate one independent root. Repeated panels share no random draws.

    Store the three anonymous feature vectors for each mechanism. The scorer
    constructs the layouts without using any run-level diagnostics.
    """
    equal = mode == "equal"
    if mode not in ("standard", "dip", "tails", "weak", "equal"):
        raise ValueError("bad scenario")
    phi = (index // 8 % 3) / 2

    # Separate RNGs for history, occurrence sampling and each rival/arm.
    def stream(*path):
        return np.random.default_rng([seed, index, *path])

    c = census(stream(0), phi, shift=mode == "tails", equal=equal, weak=mode == "weak")
    s = survey(stream(1), c, shift=mode == "dip")
    models = (RELEASE, COUNT) if equal else range(len(MODELS))
    metrics = np.empty((len(models), len(ARMS), len(METRICS)))
    data = {}
    for arm in range(len(ARMS)):
        donor = None
        for m in models:
            key = RELEASE if equal else m
            h = evolve(c, arm, m, stream(2, arm, key), donor=donor if m == REPLAY else None)
            if m == RELEASE:
                donor = h
            records = collect(c, s, h, stream(3, arm, key))
            metrics[m, arm] = diagnostics(c, arm, h, *records)
            for tier, v in zip(
                TIERS, views(*records, s.effort, h.times, h.signs, h.death), strict=True
            ):
                if tier not in data:
                    data[tier] = np.empty((len(models), len(ARMS), len(v)))
                data[tier][m, arm] = v
    for tier, v in data.items():
        if equal and not np.array_equal(v[0], v[1]):
            raise ArithmeticError("equal-share control failed")
        if tier == "richness" and not equal and not np.array_equal(v[RELEASE], v[REPLAY]):
            raise ArithmeticError("replay path diverged")
    return data, metrics
