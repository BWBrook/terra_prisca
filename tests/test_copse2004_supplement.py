"""COPSE: the post-freeze diagnostics that bear on readings (CP-R25, R31, R32)."""

import numpy as np
import pytest

from terra_prisca.carbon_cycle import copse2004_fidelity as fid
from terra_prisca.carbon_cycle import copse2004_supplement as sup
from terra_prisca.carbon_cycle import copse2004_vector as vec


def test_ties_span_the_drawn_vertices():
    # CP-R25: Fig. 9's minimum is a flat segment between two drawn vertices, not the oldest whole Ma
    p = next(x for x in fid.PRINTED if x.id == "1.15")
    ages = np.array([0.0, 295.8947, 304.0918, 550.0])
    s = sup.series_stat(ages, np.array([20.0, 10.80274, 10.80274, 30.0]), p)
    assert s["span"] == (304.0918, 295.8947)


def test_paired_fig8d_comparisons():
    # CP-R31: run 11 minus run 1 separates R15's readings; CP-R32: run 10's miss sits at the three switches
    figs = vec.read_figures()
    one = sup.run(sup.reading("1"))
    marine, both = sup.reading("11", j_o2_land=sup.m.J_O2), sup.reading("11", j_o2_land=0.0)
    _, a, nothing = sup.paired(figs, "fig8d", "run 11", "run 1", "d13C", sup.run(marine), one)
    _, b, _ = sup.paired(figs, "fig8d", "run 11", "run 1", "d13C", sup.run(both), one)
    assert sup.rms(a) == pytest.approx(0.192, abs=2e-3) and sup.rms(b) == pytest.approx(0.0089, abs=5e-4)
    assert sup.rms(nothing) == pytest.approx(0.552, abs=2e-3)
    g, e, _ = sup.paired(figs, "fig8d", "run 10", "run 1", "d13C", sup.run(sup.reading("10")), one)
    switch = np.isin(g, (335.0, 180.0, 30.0))
    assert (e[switch] ** 2).sum() / (e ** 2).sum() > 0.99 and sup.rms(e[~switch]) < 0.01
