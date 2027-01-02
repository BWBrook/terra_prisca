"""Independent invariants for the one-realm experiment."""

from dataclasses import fields
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.stats import rankdata

from terra_prisca.cronus.release.experiment import decode, design, manifest, verify
from terra_prisca.cronus.release.observation import (
    BINS,
    TIERS,
    collect,
    combine,
    ranges,
    repeats,
    survey,
    tagged,
    views,
)
from terra_prisca.cronus.release.panel import panel
from terra_prisca.cronus.release.process import (
    AFTER,
    ARMS,
    BEFORE,
    COUNT,
    DELAY,
    FOCAL,
    HABITAT,
    LOSS,
    MODELS,
    QUALITY,
    RELEASE,
    REPLAY,
    N,
    census,
    evolve,
)
from terra_prisca.cronus.release.score import (
    cutoffs,
    decide,
    evaluate,
    group,
    predict,
    ranking,
    train,
)

rng = np.random.default_rng


@pytest.mark.parametrize("phi", (0.0, 0.5, 1.0))
def test_balanced_shocks_and_rates(phi):
    c = census(rng(802), phi)
    np.testing.assert_allclose(c.before.sum(axis=0), np.sum(c.weight**phi))
    for kill in c.victims:
        assert len(np.unique(kill)) == LOSS
        assert min(kill) >= FOCAL
    f = c.weight[c.victims].sum(axis=1) / N
    assert 0 < f[0] < f[1] < f[2] < 1
    for m in (RELEASE, COUNT, QUALITY, HABITAT, DELAY):
        h = [evolve(c, a, m, rng(424 + a)) for a in range(len(ARMS))]
        odds = [x.immediate[:FOCAL, 0] / x.immediate[:FOCAL, 1] for x in h]
        target = (1 - f[0]) / (1 - f[2]) if m == RELEASE else 1
        np.testing.assert_allclose(odds[2] / odds[0], target, rtol=1e-12)
        if m == RELEASE:
            # Undo the reallocation. Census-mean birth and death must both equal r.
            all_rates = np.full((N, 2), np.nan)
            for a, x in enumerate(h):
                ids = np.flatnonzero(x.death[:N] > 0)
                factor = np.sqrt(1 - f[a])
                all_rates[ids] = x.immediate * [factor, 1 / factor]
            # Some non-focals died in all arms. Use the known census law there.
            missing = np.isnan(all_rates[:, 0])
            root = np.sqrt(c.weight)
            all_rates[missing] = (
                c.rate * np.c_[root / root.mean(), (1 / root) / (1 / root).mean()][missing]
            )
            np.testing.assert_allclose(all_rates.mean(axis=0), c.rate)


@pytest.mark.parametrize("phi", (0.0, 0.5, 1.0))
def test_identical_limit_and_sampling(phi):
    c = census(rng(20), phi, equal=True)
    s = survey(rng(136), c)
    for arm in range(3):
        a, b = [evolve(c, arm, m, rng(87)) for m in (RELEASE, COUNT)]
        for field in fields(a):
            np.testing.assert_array_equal(getattr(a, field.name), getattr(b, field.name))
        samples = [collect(c, s, h, rng(126)) for h in (a, b)]
        for x, y in zip(*samples, strict=True):
            np.testing.assert_array_equal(x, y)
        full, sparse, dense = samples[0]
        assert (sparse <= dense).all() and not dense[~full].any()
        assert not full[c.victims[arm], BEFORE:].any()


@pytest.mark.parametrize("phi", (0.0, 1.0))
def test_event_ledger_and_integrals(phi):
    c = census(rng(421), phi)
    donor = None
    for m in range(len(MODELS)):
        h = evolve(c, 2, m, rng(10 + m), donor=donor if m == REPLAY else None)
        if m == RELEASE:
            donor = h
        if m == REPLAY:
            np.testing.assert_array_equal(h.times, donor.times)
            np.testing.assert_array_equal(h.signs, donor.signs)
            assert np.any(h.actor != donor.actor)
        assert (np.diff(h.times) > 0).all()
        assert len(h.birth) - N == (h.signs == 1).sum()
        assert (h.birth[h.actor] < h.times).all()
        np.testing.assert_array_equal(h.birth[N:], h.times[h.signs == 1])
        np.testing.assert_array_equal(h.death[h.actor[h.signs == -1]], h.times[h.signs == -1])
        assert (h.death[h.actor[h.signs == 1]] > h.times[h.signs == 1]).all()
        # Independently integrate the overlap of [birth,death) and each bin.
        edges = np.arange(AFTER)
        duration = np.maximum(
            0, np.minimum(h.death[:, None], edges + 1) - np.maximum(h.birth[:, None], edges)
        )
        np.testing.assert_array_equal(duration > 0, h.exposure > 0)
        if phi == 0:
            np.testing.assert_allclose(h.exposure, duration, atol=1e-13)
        else:
            np.testing.assert_allclose(h.exposure.sum(axis=0), N)


def test_extinction_and_capacity_are_never_silently_omitted():
    c = census(rng(5), 1)
    times = (np.arange(N - LOSS) + 0.5) / (N - LOSS)
    donor = SimpleNamespace(times=times, signs=-np.ones(len(times), dtype=np.int8))
    h = evolve(c, 0, REPLAY, rng(2), donor=donor)
    assert np.isfinite(h.death).all() and h.death.max() == h.times[-1]
    assert h.exposure.sum() == pytest.approx(times[-1] * N)
    with pytest.raises(OverflowError):
        evolve(c, 1, COUNT, rng(36), limit=N + 1)


def test_observation_does_not_use_unseen_rows_or_gaps_in_ranges():
    x = np.zeros((3, BINS), dtype=np.int64)
    x[0, [0, 3, 10, 14]] = 3
    x[1, 10] = 1
    expected = [1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0]
    np.testing.assert_array_equal(ranges(x, 4), expected)
    observed = x[[1, 0]]
    for measure in (lambda z: ranges(z, 1), lambda z: repeats(z, np.ones(BINS))):
        np.testing.assert_array_equal(measure(x), measure(observed))
    altered = x.copy()
    altered[0, 3] = 0
    np.testing.assert_array_equal(ranges(x, 1), ranges(altered, 1))
    assert not np.array_equal(repeats(x, np.ones(BINS)), repeats(altered, np.ones(BINS)))
    assert tagged(x).sum() == tagged(observed).sum()
    assert tagged(x)[0:5].tolist() == [0, 0, 4, 3, 0]


def test_anonymous_features_and_identifier_linkage():
    c = census(rng(202), 0.5)
    h = evolve(c, 1, RELEASE, rng(31))
    s = survey(rng(19), c)
    full, sparse, dense = collect(c, s, h, rng(222))
    # Pre-only extinct occupants never get a post-only daughter's range.
    assert not full[N : len(c.before), BEFORE:].any()
    assert not full[len(c.before) :, :BEFORE].any()
    assert full.shape == (len(h.birth) + len(c.before) - N, BINS)
    assert combine(c.before > 0, h.exposure > 0).sum() == full.sum()
    actual = views(full, sparse, dense, s.effort, h.times, h.signs, h.death)
    shuffled = rng(49).permutation(len(full))
    altered = views(
        ~full,
        sparse[shuffled],
        dense[shuffled],
        s.effort,
        np.empty(0),
        np.empty(0, dtype=int),
        np.zeros_like(h.death),
    )
    for tier, x, y in zip(TIERS, actual, altered, strict=True):
        if tier.startswith(("sparse", "dense")):
            np.testing.assert_allclose(x, y)


def test_ranking_thresholds_no_forced_choice():
    raw = rng(43).integers(0, 10, size=(111, 2))
    n = len(raw)
    truth = (rankdata(raw.T.ravel())[:n].sum() - n * (n + 1) / 2) / n**2
    assert ranking(*raw.T)[0] == pytest.approx(truth)
    assert cutoffs(np.tile(np.arange(99)[:, None], (1, 2))) == (4, 94)
    np.testing.assert_array_equal(decide(np.array([-2, -1, 0, 1, 2]), -1, 1), [-1, 0, 0, 0, 1])
    np.testing.assert_array_equal(decide(np.array([-2, 0, 2]), 1, -1), [-1, 2, 1])
    fit = np.repeat(rng(3).normal(size=(100, 1, 5)), 2, axis=1)
    for method in ("linear", "tree"):
        scores = predict(train(fit, method), fit)
        result = evaluate(scores, *cutoffs(scores))
        assert result["auc"] == 0.5 and result["ambiguous"] == 1.0


def test_concealment_and_grouping(tmp_path):
    values = rng(203).normal(size=(3, 4, 16, 6))
    order = np.array([rng(i).permutation(6) for i in range(16)])
    hidden = np.take_along_axis(values, order[None, None], axis=-1)
    decoded = decode(hidden, order)
    np.testing.assert_array_equal(values, decoded)
    np.testing.assert_allclose(group(decoded[0, 0], 8)[1], values[0, 0, 8:].mean(axis=0))
    with pytest.raises(ValueError):
        decode(hidden, order * 0)
    np.save(tmp_path / "input.npy", order)
    receipt = manifest(tmp_path)
    np.save(tmp_path / "input.npy", order[:, ::-1])
    with pytest.raises(ValueError):
        verify(tmp_path, receipt)


def test_layouts_and_replay():
    v, _ = panel(381, 0)
    for tier, x in v.items():
        values = x[None]
        np.testing.assert_array_equal(design(values, "single")[0], x[:, 1])
        np.testing.assert_array_equal(design(values, "paired")[0], x[:, 2] - x[:, 0])
        np.testing.assert_array_equal(design(values, "both")[0], np.c_[x[:, 0], x[:, 2]])
        if tier == "richness":
            np.testing.assert_array_equal(x[0], x[REPLAY])


def test_clock_and_first_event_against_analytic_count_law():
    # The count generator at half richness has P(bud)=2/3 and an
    # exponential waiting time even if we resample the clock at bin edges.
    c = census(rng(209), 0.5)
    stream = rng(520)
    times, signs = [], []
    for _ in range(1024):
        h = evolve(c, 1, COUNT, stream)
        times.append(h.times[0])
        signs.append(h.signs[0])
    hazard = (N - LOSS) * c.rate * (np.sqrt(2) + 1 / np.sqrt(2))
    assert abs(np.mean(times) * hazard - 1) < 5 / np.sqrt(len(times))
    assert abs(np.mean(np.array(signs) > 0) - 2 / 3) < 5 * np.sqrt(2 / (9 * len(signs)))


def test_difference_in_sampling_is_separate_from_hazard():
    # Same biological paths, prehistory and recorded effort. Only the
    # unrecorded sampling dip changes between these two synthetic records.
    a, x = panel(921, 17, "standard")
    b, y = panel(921, 17, "dip")
    for tier in ("richness", "full1", "full4", "tag_full"):
        np.testing.assert_array_equal(a[tier], b[tier])
    assert not np.array_equal(a["sparse4"], b["sparse4"])
    np.testing.assert_array_equal(x[..., :8], y[..., :8])
