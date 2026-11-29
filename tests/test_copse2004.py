"""COPSE (Bergman, Lenton & Watson 2004): Tier 1 checks that score nothing (board thread 201)."""

import math
from dataclasses import replace

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from terra_prisca.biosphere_lifespan import ck1992
from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_vector as vec

HAVE_PDF = vec.PDF.exists()


def test_ck92_transcription_matches_reconstruction():
    for s, p in [(1368.0, 280e-6), (1300.0, 3e-3), (1340.0, 1e-4), (1310.0, 5.6e-3)]:
        assert abs(m._ck_T(s, p) - ck1992.temperature(s, p)) < 1e-8


def test_atm_reading_reproduces_printed_14_24():
    # p. 405: CK92 "yield[s] a converging value of T = 14.24 C" for today
    assert abs(m._ck_T(ck1992.S0, 280e-6) - 273.15 - 14.193) < 1e-3
    assert abs(m._ck_T(ck1992.S0, 280e-6 * m.ATM) - 273.15 - 14.246) < 1e-3


@pytest.mark.parametrize("kind", ["offset", "atm", "s0", "greenhouse"])
def test_each_amendment_gives_15C_today(kind):
    r = replace(m.FAITHFUL, t_amend=kind)
    assert abs(m.temperature(ck1992.S0, 1.0, r) - 288.15) < 1e-9


def test_solar_rise_over_550_myr_is_printed_4_4_percent():
    assert abs(1 - m.solar(550) / m.solar(0) - 0.044) < 0.001


def test_present_state_is_steady():
    # Tables 1, 4 and 5 close once eqs (31)-(32) divide (R2); what remains is the rounding of
    # k16 = 3.762 (ignit = 0.9975 at o = 1) and k11 = 0.10345.
    res = m.steady_state_residuals()
    assert max(abs(v) for v in res.values()) < 2e-3
    assert max(abs(res[k]) for k in m.RESERVOIRS) < 2e-4


def test_printed_exact_values():
    v_T = lambda Tc: 1 - ((Tc - 25) / 25) ** 2
    v_C = lambda ppm: (ppm - m.P_MIN) / (m.P_HALF + ppm - m.P_MIN)
    assert abs(v_T(15) * v_C(280) - 0.5) < 1e-6                     # p. 407
    assert abs(1 - v_T(15) / v_T(20) - 0.125) < 1e-9                # p. 418, 12.5 percent
    assert abs(1 / (1 + m.K16) - 0.21) < 1e-4                       # eq. (6)
    assert abs(586.2 / (1 + m.K16) - 122.102 - 1.0) < 3e-3          # eq. (7) at o = 1
    assert abs(1 / m.K1 - 1.16) < 0.005                             # p. 412, anox = 0 at 1.16 PAL
    for pal, db in ((3, 27.8), (5, 29.0), (20, 31.0)):              # p. 415
        assert abs(m.DB0 - 9 / math.sqrt(pal) - db) < 0.05
    assert abs(m.NEWP0 - 225.96) < 0.005                            # Table 5


def test_forcings_are_one_today_and_b_is_eq1():
    f = m.forcings(0.0)
    assert all(abs(f[k] - 1.0) < 1e-12 for k in ("D", "U", "E", "W", "CPland"))
    assert abs(f["B"] - (0.75 + 0.25 * (1 - math.exp(-4.5)))) < 1e-12
    assert m.forcings(400.0)["B"] == 0.75


def test_cpland_readings():
    r = m.FAITHFUL
    assert m.cpland(360.0, r) == 1.0 and m.cpland(350.0, r) == 1.5 and m.cpland(300.0, r) == 2.0
    assert m.cpland(285.0, r) == 1.5 and m.cpland(270.0, r) == 1.0
    step = replace(r, cpland_ages=m.R7_STEP)
    assert m.cpland(359.0, step) == 2.0 and m.cpland(251.5, step) == 2.0 and m.cpland(250.0, step) == 1.0


@pytest.mark.skipif(not HAVE_PDF, reason="AJS scan not in local/")
def test_fig2_extraction_matches_table2_and_eq1():
    paths = vec.page_paths(vec.FIG2.page)
    cal = vec.FIG2.calibration(paths)
    assert np.abs(cal["x_resid"]).max() < 0.2 and np.abs(cal["y_resid"]).max() < 0.001
    c = vec.fig2_curves(paths)
    assert abs(c["D"][:, 1].min() - 0.98) < 0.005 and abs(c["D"][:, 1].max() - 1.73) < 0.01   # Table 2
    assert abs(c["U"][:, 1].min() - 0.53) < 0.005 and abs(c["U"][:, 1].max() - 1.17) < 0.005
    assert np.abs(c["B"][:, 1] - vec.b_formula(c["B"][:, 0])).max() < 0.004
    stored = vec.read_fig2()
    for k in "DUEWB":
        assert np.allclose(stored[k], c[k], atol=1e-4)


@pytest.fixture(scope="module")
def baseline():
    return m.run()


def _moles(out, k):
    return out[k] * m.SIZES[m.RESERVOIRS.index(k)]


def test_mass_and_redox_conservation(baseline):
    o = baseline
    totals = {
        "carbon": _moles(o, "A") + _moles(o, "G") + _moles(o, "C"),
        "sulfur": _moles(o, "S") + _moles(o, "PYR") + _moles(o, "GYP"),
        "redox": _moles(o, "O") - _moles(o, "G") - 2 * _moles(o, "PYR"),
        "calcium+gypsum": _moles(o, "CAL") + _moles(o, "GYP"),
        "13C": _moles(o, "A") * o["dA"] + _moles(o, "G") * o["dG"] + _moles(o, "C") * o["dC"],
        "34S": _moles(o, "S") * o["dS"] + _moles(o, "PYR") * o["dPYR"] + _moles(o, "GYP") * o["dGYP"],
    }
    scale = {"carbon": m.C0, "sulfur": m.GYP0, "redox": m.G0, "calcium+gypsum": m.GYP0,
             "13C": m.G0 * 25, "34S": m.PYR0 * 20}
    for k, v in totals.items():
        assert np.abs(v - v[0]).max() / scale[k] < 1e-6, k


def test_solver_tolerance_does_not_matter(baseline):
    loose = m.run(rtol=1e-6, atol=1e-9)
    for k in ("O", "A", "P", "S", "CAL"):
        assert np.abs(loose[k] / baseline[k] - 1).max() < 1e-3, k
    assert np.abs(loose["d_mccb"] - baseline["d_mccb"]).max() < 0.01


def test_present_state_holds_under_present_forcing():
    f = m.forcings(0.0)
    f.update({"D": 1.0, "U": 1.0, "E": 1.0, "W": 1.0, "B": 1.0, "I": ck1992.S0, "CPland": 1.0})
    x0 = m.initial_state()
    sol = solve_ivp(lambda t, y: m.derivatives(y, f)[0], (0, 100.0), x0, method="Radau", rtol=1e-9, atol=1e-12)
    drift = np.abs(sol.y[:10, -1] - 1.0)
    assert drift.max() < 0.01, dict(zip(m.RESERVOIRS, drift.round(5)))


def test_w_plateau_and_b_today_readings():
    text = replace(m.FAITHFUL, w_plateau="text")
    assert abs(m.forcings(200.0)["W"] - 0.744) < 0.003
    assert abs(m.forcings(200.0, text)["W"] - 0.75 * m.forcings(200.0)["W"] / m.W_PLATEAU) < 1e-12
    assert m.forcings(0.0, text)["W"] == 1.0 and m.forcings(500.0, text)["W"] == m.forcings(500.0)["W"]
    rescaled = replace(m.FAITHFUL, b_today="rescaled")
    assert abs(m.forcings(0.0, rescaled)["B"] - 1.0) < 1e-12 and m.forcings(400.0, rescaled)["B"] > 0.75
