"""COPSE CP-R16: the frozen strontium integration and page manifest, checked before any curve is traced.

Codex's figures in CP-R149 and CP-R150 are the expected values: the present equilibrium 0.709255924, the response
time 2.962 Myr and the 0.51% bound on a start offset after 20 Myr. The page test needs the PDFs in ``local/`` and
Poppler, and skips without them.
"""

import shutil
from pathlib import Path

import numpy as np
import pytest

from terra_prisca.carbon_cycle import copse2004_upstream as up

WIGGLE_AGE = np.arange(570, -1, -10)
WIGGLE_F = 1.0 + 0.4 * np.sin(WIGGLE_AGE / 37.0) * np.exp(-WIGGLE_AGE / 900.0) + 0.002 * WIGGLE_AGE / 10.0
WIGGLE_F = WIGGLE_F / WIGGLE_F[-1]


def test_codex_figures_for_eq14():
    assert up.equilibrium(1.0) == pytest.approx(0.709255924, abs=5e-10)
    assert up.response_time(1.0) == pytest.approx(2.962, abs=5e-4)
    for f in (0.0, 1.0, 2.0):
        start = up.equilibrium(f) + 1e-3
        b = up.basalt_ratio([20, 0], [f, f], start=start)[1]
        assert (b[-1] - up.equilibrium(f)) / 1e-3 <= np.exp(-20 * up.F_RIV / up.M_SR) + 1e-12
    assert np.exp(-20 * up.F_RIV / up.M_SR) == pytest.approx(0.0051, abs=5e-5)


def test_the_integration_has_converged_and_starts_in_equilibrium():
    ages, b = up.basalt_ratio(WIGGLE_AGE, WIGGLE_F)
    assert ages[0] == 570 and ages[-1] == 0 and len(ages) == 571
    assert b[0] == up.equilibrium(WIGGLE_F[0])
    fine = up.basalt_ratio(WIGGLE_AGE, WIGGLE_F, dt=0.005)[1]
    assert np.max(np.abs(fine - b)) < 1e-10


def test_the_anchors_impose_the_present_ratio():
    m0 = up.BURKE_MODERN
    assert up.equilibrium(1.0, up.river_ratio_steady(m0)) == pytest.approx(m0, abs=1e-12)
    for reading in "cd":
        b = up.anchored(WIGGLE_AGE, WIGGLE_F, reading, m0)[1]
        assert b[-1] == pytest.approx(m0, abs=1e-11)
    shifted, printed = up.anchored(WIGGLE_AGE, WIGGLE_F, "c", m0)[1], up.anchored(WIGGLE_AGE, WIGGLE_F, "a", m0)[1]
    assert np.ptp(shifted - printed) < 1e-12
    r_d = up.anchored(WIGGLE_AGE, WIGGLE_F, "d", m0, start=0.7090)[2]
    assert up.basalt_ratio(WIGGLE_AGE, WIGGLE_F, r_d, start=0.7090)[1][-1] == pytest.approx(m0, abs=1e-11)
    with pytest.raises(ValueError):
        up.anchored(WIGGLE_AGE, WIGGLE_F, "e", m0)


def test_eq16_and_its_inverse():
    b = np.array([0.7085, 0.7090, 0.7093])
    m = np.array([0.7075, 0.7090, 0.7091])
    assert up.uplift(b, b) == pytest.approx(np.ones(3))
    assert up.implied_seawater(b, up.uplift(b, m)) == pytest.approx(m, abs=1e-15)
    assert up.uplift(0.709, 0.708) == pytest.approx(1 - 2 * 0.001 / 0.009)
    assert up.SRM987_SHIFT == pytest.approx(0.000108, abs=1e-12)


def test_the_manifest_tiles_mcarthur_and_names_every_page():
    owned = [a for lo, hi in up.MCARTHUR_PANELS.values() for a in range(lo, hi + 1)]
    assert owned == list(range(510))
    assert {c.page for c in up.CURVES.values()} == set(up.PAGES)
    assert up.NODES[0] == 570 and up.NODES[-1] == 0 and len(up.NODES) == 58
    assert all(c.kind in ("markers", "line") for c in up.CURVES.values())


@pytest.mark.skipif(shutil.which("pdfimages") is None or not all(Path(p.pdf).exists() for p in up.PAGES.values()),
                    reason="needs the source PDFs in local/ and Poppler")
def test_the_page_images_match_the_manifest(tmp_path):
    for pid in up.PAGES:
        assert up.extract(pid, tmp_path).exists()
