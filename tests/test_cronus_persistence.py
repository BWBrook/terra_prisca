"""Analytic checks and an independent direct-method replay of the tree sampler."""

from math import atanh, tanh

import numpy as np
import pytest
from scipy.stats import binom, t

from terra_prisca.cronus.persistence.design import (
    A_INPUT,
    BLOCK,
    CASES,
    COLUMNS,
    E_INPUT,
    PAIRS,
    SURVEYS,
)
from terra_prisca.cronus.persistence.dynamics import census, path
from terra_prisca.cronus.persistence.experiment import load, save
from terra_prisca.cronus.persistence.records import (
    chunk,
    histogram,
    instruments,
    lost_counts,
)
from terra_prisca.cronus.persistence.report import (
    checks,
    identify,
    limits,
    orient,
    rectangles,
    report,
)
from terra_prisca.cronus.persistence.score import (
    INDEPENDENT,
    MATCHED,
    lower,
    predict,
    unseen,
)
from terra_prisca.cronus.release.process import (
    COUNT,
    DELAY,
    HABITAT,
    QUALITY,
    RELEASE,
    REPLAY,
)

generator = np.random.default_rng


def direct(seed, w, r, killed, model, tape):
    """Recompute every living hazard and each focal exposure at every event.

    No binary tree, lazy integration or calls to the production hazard routine.
    Same random variates and actor order allow a pathwise comparison.
    """
    rng = generator(seed)
    k, q = len(w), len(w) // 5
    mass = np.zeros(2 * k)
    quality = mass.copy()
    mass[:k] = quality[:k] = w
    mass[:k][killed] = 0
    original = mass.sum()
    mp, mm = np.sqrt(w).mean(), (1 / np.sqrt(w)).mean()
    times, signs = [], []
    exposure = np.zeros(q)
    nxt = k
    for year in range(2):
        now = year
        while now < year + 1:
            ids = np.flatnonzero(mass > 0)
            if not len(ids):
                break
            n = len(ids)
            shares = k * mass / mass.sum()
            if model == REPLAY:
                step = len(times)
                time = tape[0][step] if step < len(tape[0]) else np.inf
            else:
                if model in (COUNT, HABITAT):
                    u = (n / k) ** 0.5
                    if model == HABITAT:
                        u = tanh(atanh(0.5**0.5) + r * (year + 0.5) / 2)
                    b = np.full(n, r / u)
                    d = np.full(n, r * u)
                else:
                    x = shares[ids]
                    if model == QUALITY:
                        x = quality[ids] * k / n
                    if model == DELAY:
                        x *= 2 * original / k
                    b = r * np.sqrt(x) / mp
                    d = r / np.sqrt(x) / mm
                total = np.sum(b + d)
                time = now + rng.exponential(1 / total)
            exposure += np.sqrt(shares[:q]) * (min(time, year + 1) - now)
            if time >= year + 1:
                break
            now = time
            if model == REPLAY:
                sign = tape[1][step]
                probs = np.ones(n)
            else:
                sign = 1 if rng.random() < b.sum() / total else -1
                probs = b if sign == 1 else d
            cdf = np.cumsum(probs / probs.sum())
            actor = ids[np.searchsorted(cdf, rng.random(), side="right")]
            if sign == 1:
                frac = rng.uniform(0.2, 0.8)
                mass[nxt] = mass[actor] * frac
                mass[actor] *= 1 - frac
                if model == QUALITY:
                    quality[nxt] = w[rng.integers(k)]
                nxt += 1
            else:
                mass[actor] = 0
            times.append(time)
            signs.append(sign)
    y = mass[:q] * k / mass.sum() if mass.sum() > 0 else np.zeros(q)
    return y, exposure / 2, np.array(times), np.array(signs), np.count_nonzero(mass)


def empty_tape():
    return np.empty(0), np.empty(0, np.int8)


@pytest.mark.parametrize("size", (20, 240, 960, 3840))
def test_from_scratch_replay(size):
    w, r, masks = census(generator(231 + size), size)
    for arm, killed in enumerate(masks):
        tape = empty_tape()
        for model in range(6):
            seed = 202 + arm + 2 * model
            exact = direct(seed, w, r, killed, model, tape)
            fast = path(generator(seed), w, r, killed, model, *tape, 2 * size)
            for a, b in zip(exact, fast, strict=True):
                np.testing.assert_allclose(a, b, atol=1e-11, rtol=1e-11)
            if model == RELEASE:
                tape = fast[2:4]


@pytest.mark.parametrize("size", (240, 960, 3840))
def test_census_and_proxies(size):
    w, _, v = census(generator(881), size)
    np.testing.assert_allclose(w.sum(), size)
    assert not v[:, : size // 5].any() and np.all(v.sum(1) == size // 2)
    f = v @ w / size
    assert f[1] > f[0]
    effort = np.array([0.5, 1.33])
    a, e = instruments(generator(170), w, v, effort)
    np.testing.assert_allclose(a[:, 0], np.log(f / (1 - f)))
    np.testing.assert_allclose(e[:, 0], np.log(effort))
    for i, (kind, v0) in enumerate(A_INPUT):
        if kind == "bias":
            assert np.diff(a[:, i] - a[:, 0]).item() == pytest.approx(v0)
    for i, (kind, v0) in enumerate(E_INPUT):
        if kind == "bias":
            assert np.diff(e[:, i] - e[:, 0]).item() == pytest.approx(v0)
        if kind in ("same", "opposite"):
            expected = a[:, A_INPUT.index(("sd", 0.1))] - a[:, 0]
            np.testing.assert_allclose(e[:, i] - e[:, 0], (1 if kind == "same" else -1) * expected)
    # Uniform pre-crisis scaling errors cancel exactly.
    rescaled, _ = instruments(generator(170), w * 5.0, v, effort)
    np.testing.assert_allclose(rescaled, a, atol=1e-11)


def test_pre_sample_overlap_is_preserved():
    for group in range(4):
        cells = np.full(20, group)
        loss = lost_counts(generator(10), cells, np.ones(20), 1600)
        np.testing.assert_array_equal(loss, [1600 * (group // 2), 1600 * (group % 2)])


def test_terminal_death_and_overflow():
    w, r, v = census(generator(405), 20)
    times = np.linspace(0.01, 1.95, 10)
    out = path(generator(11), w, r, v[0], REPLAY, times, -np.ones(10, np.int8), 40)
    assert out[-1] == 0 and np.all(out[0] == 0) and np.all(out[1] > 0)
    with pytest.raises(OverflowError):
        path(generator(11), w, r, v[1], REPLAY, times, np.ones(10, np.int8), 20)
    with pytest.raises(ValueError):
        path(generator(11), w, r, ~v[1], COUNT, *empty_tape(), 40)


def test_exposure_balance_identity():
    # Exact for fixed post-shock shares, including heterogeneous preservability.
    w = np.geomspace(0.02, 14, 600)
    p = generator(5).lognormal(-0.18, 0.6, len(w))
    f = np.array([0.22, 0.73])
    e = np.array([1.4, 0.77])
    for phi in (0, 0.5, 1):
        u = e / (1 - f) ** phi
        q = np.exp(-e[:, None] * (w / (1 - f[:, None])) ** phi * p * (u.min() / u)[:, None])
        np.testing.assert_allclose(q[0], q[1], atol=1e-13)
    # Expected presence after thinning a Poisson draw, calculated by enumeration.
    from scipy.stats import poisson

    for keep in (0.02, 0.4, 1):
        k = np.arange(120)
        got = (poisson.pmf(k, 6.25) * (1 - (1 - keep) ** k)).sum()
        assert got == pytest.approx(1 - np.exp(-keep * 6.25))


def test_horner_recovery_of_expected_incidence():
    x = np.array([[0, 0, 0, 0, 0, 0], [0, 1, 2, 1, 45, 10], [2, 3, 0, 1, 0, 0]], dtype=np.int32)
    data, lengths, hits = histogram(x)
    ix = np.r_[0, lengths.cumsum()]
    for i, row in enumerate(x):
        for keep in (0, 0.001, 0.34, 1):
            y = hits[i] - unseen(data, ix[i], ix[i + 1], 1 - keep)
            assert y == pytest.approx((1 - (1 - keep) ** row).sum())


@pytest.fixture(scope="module")
def example():
    obs, key = chunk(717, "main", 240, 1, roots=BLOCK)
    return obs, predict(obs, 240), key


def reference_contrasts(records, j, column):
    """Read just the selected instrument pair and survey. Expand histograms explicitly."""
    case = CASES[j]
    a = records["a"][:, :, A_INPUT.index((case.abundance, case.a))]
    e = records["e"][:, :, E_INPUT.index((case.effort, case.e))]
    sensor = SURVEYS.index((case.survey, case.depth))
    step = 2 if case.layout == "independent" else 1
    vals = []
    for i in range(0, len(a), step):
        pair = [(i, 0), (i + step - 1, 1)]
        ratio = np.exp([a[x] for x in pair])
        intensity = np.exp([e[x] for x in pair]) * (1 + ratio) ** case.exponent
        change = []
        for arm, item in enumerate(pair):
            k = np.ravel_multi_index((*item, sensor, column), records["hits"].shape)
            lo, hi = records["offsets"][k : k + 2]
            hist = records["data"][lo:hi]
            counts = np.repeat(np.arange(1, len(hist) + 1), hist)
            keep = min(intensity) / intensity[arm] if case.method == "balance" else 1.0
            change.append((1 - (1 - keep) ** counts).sum() / 48)
        vals.append(np.sign(ratio[1] - ratio[0]) * (change[1] - change[0]))
    return np.array(vals)


def test_score_against_explicit_thinning(example):
    obs, pred, _key = example
    assert len({c.code() for c in CASES}) == len(CASES)
    for family in sorted({x.family for x in CASES}):
        indices = [i for i, x in enumerate(CASES) if x.family == family]
        j = indices[len(indices) // 2]
        layout = CASES[j].layout
        row = np.flatnonzero((MATCHED if layout == "matched" else INDEPENDENT) == j).item()
        for k in range(len(COLUMNS)):
            a = reference_contrasts(obs, j, k).reshape(-1, 8)
            got = pred[layout][:, row, k]
            np.testing.assert_allclose(got[:, 0], a.mean(1), atol=1e-14)
            np.testing.assert_allclose(got[:, 1], (a * a).mean(1), atol=1e-14)


def test_observations_keys_and_decisions(example, tmp_path):
    records, pred, key = example
    hits, finds = checks(records, key, 240)
    assert (finds >= hits).all()
    f = orient(records["a"], key["flip"])[:, :, 0]
    assert (f[:, 1] > f[:, 0]).all()
    j = next(j for j in MATCHED if CASES[j].family == "truth" and CASES[j].a == 0)
    diff = np.diff(key["ledger"][..., 3], axis=1)[:, 0] / 48
    ix = np.flatnonzero(MATCHED == j).item()
    restored = identify(pred["matched"][:, ix, :, 0], key["keys"])
    np.testing.assert_allclose(restored[:, :-1], diff.reshape(-1, 8, 6).mean(1), atol=1e-13)
    assert np.all(restored[:, -1] == 0)
    out = report([example], tmp_path, "demo", 240, BLOCK)
    assert out["paths"] == 12 * BLOCK
    other = dict(pred)
    other["matched_8"] = (pred["matched_8"] + 1) % 3
    with pytest.raises(ArithmeticError):
        report([(records, other, key)], tmp_path, "demo", 240, BLOCK)


def test_interval_and_grouping():
    values = generator(36).normal(size=32)
    groups = values.reshape(-1, 8)
    moments = np.c_[groups.mean(1), (groups**2).mean(1)]
    for n in PAIRS:
        m, lo = lower(moments, n)
        x = values.reshape(-1, n)
        np.testing.assert_allclose(m, x.mean(1))
        np.testing.assert_allclose(lo, m - t.ppf(0.95, n - 1) * x.std(1, ddof=1) / np.sqrt(n))
    with pytest.raises(ValueError):
        lower(moments, 12)
    low, high = limits(4096, 0.025)
    assert low[0] == 0 and high[-1] == 1
    for k in (1, 250, 3570, 4095):
        assert binom.sf(k - 1, 4096, low[k]) == pytest.approx(0.025)
        assert binom.cdf(k, 4096, high[k]) == pytest.approx(0.025)


def test_no_cherry_picking_nonmonotone_points():
    rows = [
        {"family": "precision", "depth": 4, "a": a, "e": e, "joint": int((a, e) != (1, 1))}
        for a in range(3)
        for e in range(3)
    ]
    rectangles(rows)
    assert [r["rectangle"] for r in rows] == [1, 1, 1, 1, 0, 0, 1, 0, 0]


def test_regeneration_and_tamper_detection(example, tmp_path):
    records, pred, key = example
    fresh, other = chunk(717, "main", 240, 1, roots=BLOCK)
    for x, y in [(records, fresh), (key, other)]:
        for k in x:
            np.testing.assert_array_equal(x[k], y[k])
    f = tmp_path / "a.npz"
    sha = save(f, pred)
    np.testing.assert_array_equal(load(f, sha)["matched"], pred["matched"])
    with f.open("ab") as stream:
        stream.write(b"x")
    with pytest.raises(ValueError, match="modified data"):
        load(f, sha)
