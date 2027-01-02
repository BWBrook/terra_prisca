"""Checks of the independently seeded temporal mixing challenge."""

import numpy as np
from scipy.stats import t

from terra_prisca.cronus.persistence.mixing import (
    BIAS,
    FOCAL,
    FRACTIONS,
    INTENSITY,
    NA,
    NC,
    NF,
    PAIRS,
    PRACTICE,
    anonymous,
    differences,
    mix,
    score,
)


def test_linear_mixture_and_final_status():
    # Living in both, dead in both, discordant status in either direction.
    rng = np.random.default_rng(440)
    q = 8000
    end = np.broadcast_to(np.array([[[1.0, 0, 1, 0]], [[4.0, 0, 0, 4]]]), (2, 6, 4))
    end = np.repeat(end, q, axis=2)
    avg = np.ones_like(end) * 0.4
    y, dead, early, found = mix(rng, end, avg, np.ones(2), np.ones(4 * q))
    assert np.all(dead == 2 * q)
    assert np.all(early[0] == 0)
    assert (early <= found).all()
    assert (np.diff(early, axis=0) >= 0).all()
    np.testing.assert_array_equal(y[:, :, 6, :q], y[:, :, 0, :q])
    np.testing.assert_array_equal(y[:, :, 7, : 2 * q], y[:, :, 0, : 2 * q])
    assert not y[:, :, 6, q:].any() and not y[:, :, 7, 2 * q :].any()
    rho = np.array(FRACTIONS)[:, None, None, None]
    target = INTENSITY * ((1 - rho) * np.sqrt(end[:, :, ::q]) + rho * 0.4)
    avg = y[:, :, :6].reshape(NF, 2, 6, 4, q).mean(axis=(2, 4))
    np.testing.assert_allclose(avg, target[:, :, 0], atol=0.09)


def test_explicit_mixed_contrasts():
    records, sealed = anonymous(PRACTICE, 552, roots=PAIRS)
    got = differences(**records)
    reverse = {k: v for k, v in records.items()}
    reverse["measured"] = records["measured"].copy()
    reverse["measured"][:, :, 1, 0] += 1e-4
    assert np.isfinite(differences(**reverse)).all()
    observed = records["hits"].shape
    for i in range(PAIRS):
        for j in range(NA):
            a, e = records["measured"][i, j]
            logu = e + 0.5 * np.logaddexp(0, a)
            r = np.exp(logu.min() - logu)
            for v in (0, 2, NF - 1):
                for c in (0, 3, NC - 1):
                    values = []
                    for arm in (0, 1):
                        ix = np.ravel_multi_index((i, v, arm, c), observed)
                        lo, hi = records["edge"][ix : ix + 2]
                        h = records["data"][lo:hi]
                        values.append(np.sum(h * (1 - (1 - r[arm]) ** np.arange(1, len(h) + 1))))
                    expected = np.sign(a[1] - a[0]) * (values[1] - values[0]) / FOCAL
                    np.testing.assert_allclose(got[i, v, j, c], expected, atol=2e-14)
    # Anonymous orientation flips the direction of bias, never its magnitude.
    b = np.diff(records["measured"][:, : len(BIAS), 1, :], axis=2)
    np.testing.assert_allclose(abs(b[:, 2] - b[:, 0]), 0.1)
    scored = score(records)
    test = got.mean(0) - 0.01 > t.isf(0.05, PAIRS - 1) * got.std(0, ddof=1) / np.sqrt(PAIRS)
    np.testing.assert_array_equal(test, scored["votes"][0])
    means = scored["means"][0][:, :, np.argsort(sealed["keys"][0])]
    np.testing.assert_allclose(means[0, :, 6], means[0, :, 7])
    assert (sealed["early"][0] == 0).all()
