"""COPSE (Bergman, Lenton & Watson 2004): Tier 1 checks that score nothing (board thread 201)."""

import math
from dataclasses import replace

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from terra_prisca.biosphere_lifespan import ck1992
from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_fidelity as fid
from terra_prisca.carbon_cycle import copse2004_vector as vec

HAVE_PDF = vec.PDF.exists()


def test_ck92_transcription_matches_reconstruction():
    for s, p in [(1368.0, 280e-6), (1300.0, 3e-3), (1340.0, 1e-4), (1310.0, 5.6e-3)]:
        assert abs(m._ck_T(s, p) - ck1992.temperature(s, p)) < 1e-8


def test_atm_reading_reproduces_printed_14_24():
    # p. 405: CK92 "yield[s] a converging value of T = 14.24 C" for today
    assert abs(m._ck_T(ck1992.S0, 280e-6) - 273.15 - 14.193) < 1e-3
    assert abs(m._ck_T(ck1992.S0, 280e-6 * m.ATM) - 273.15 - 14.246) < 1e-3


def test_r3e_gives_both_printed_modern_temperatures():
    # CP-R105: at today's Sun and exactly 1 PAL, CK92 at 280 x 1.013e-6 bar gives 14.24479 C (p. 405 prints 14.24)
    # and, with the later codes' 0.194 K inside the iteration, 14.99972 C (p. 405: 15.0)
    assert m._ck_T(ck1992.S0, 280e-6 * m.ARCHIVE_P_SCALE) - 273.15 == pytest.approx(14.24479, abs=5e-6)
    assert m.temperature(ck1992.S0, 1.0) - 273.15 == pytest.approx(14.99972, abs=5e-6)


@pytest.mark.parametrize("kind", ["offset_exact", "atm", "s0", "greenhouse"])
def test_each_reanchored_amendment_gives_15C_today(kind):
    r = replace(m.FAITHFUL, t_amend=kind)
    assert abs(m.temperature(ck1992.S0, 1.0, r) - 288.15) < 1e-9


def test_declared_offset_is_the_printed_0_76_K():
    # R3(a) as declared in 4058 adds 15.0 - 14.24 K; on our CK92 that leaves today 0.047 K short of 15 C
    r = replace(m.FAITHFUL, t_amend="offset")
    assert abs(m._amendment("offset") - 0.76) < 1e-12
    assert abs(m.temperature(ck1992.S0, 1.0, r) - 273.15 - 14.9527) < 1e-4
    assert abs(m._amendment("offset_exact") - 0.8073) < 1e-4 and abs(m._amendment("atm") - 0.7542) < 1e-4


def test_solar_rise_over_550_myr_is_printed_4_4_percent():
    assert abs(1 - m.solar(550) / m.solar(0) - 0.044) < 0.001


def test_present_state_is_steady():
    # Mass: Tables 1, 4 and 5 close once eqs (31)-(32) divide (R2); what remains is the rounding of
    # k16 = 3.762 (ignit = 0.9975 at o = 1) and k11 = 0.10345. The Friend law is normalised to 1 today.
    # Isotopes (CP-R71): R8(a)'s seeds are in isotopic steady state with present burial; R8(c)'s, the default,
    # are the historical run's starting values and are not, so dA moves at 1.8 permil/Myr there.
    # The tables close at exactly 15.0 C today, so this holds the climate at R3(b); R3(e), the default since
    # CP-R105, is 0.00028 K short of it (test_r3e_gives_both_printed_modern_temperatures).
    for r in (m.FAITHFUL, m.RUNS["4"], m.RUNS["5"]):
        r = replace(r, t_amend="atm")
        res = m.steady_state_residuals(r)
        assert max(abs(res[k]) for k in m.RESERVOIRS) < 2e-4
        steady = m.steady_state_residuals(replace(r, isotopes="steady"))
        assert max(abs(v) for v in steady.values()) < 2e-3
    assert m.steady_state_residuals(replace(m.FAITHFUL, t_amend="atm"))["dA"] == pytest.approx(1.8005, abs=1e-3)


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


def test_friend_feedback_printed_losses():
    # p. 418: cooling from 20 to 15 C costs 28 percent of V at present O2 and CO2, and more than 40 percent
    # at high CO2 (Appendix 2, Table 6); run 5 fixes eq. (55) at 15 C, so V no longer sees T
    r = m.RUNS["4"]
    loss = lambda a: 1 - m.friend_npp(288.15, a, 1.0, r) / m.friend_npp(293.15, a, 1.0, r)
    assert abs(loss(1.0) - 0.28) < 0.005 and 0.40 < loss(10.0) < 0.45
    assert abs(m.friend_npp(288.15, 1.0, 1.0, r) - 1.0) < 1e-12
    r5 = m.RUNS["5"]
    assert m.friend_npp(300.0, 2.0, 1.3, r5) == m.friend_npp(280.0, 2.0, 1.3, r5)
    mixing = replace(r, o2_ppm="mixing")
    assert abs(m.friend_npp(288.15, 1.0, 1.0, mixing) - 1.0) < 1e-12
    assert m.friend_npp(288.15, 1.0, 2.0, mixing) > m.friend_npp(288.15, 1.0, 2.0, r)  # R16 differs off present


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
def test_fig2_extraction_by_drawing_order():
    paths = vec.page_paths(vec.FIG2.page)
    cal = vec.FIG2.calibration(paths)
    assert np.abs(cal["x_resid"]).max() < 0.2 and np.abs(cal["y_resid"]).max() < 0.001
    runs = vec.fig2_runs(paths)
    assert tuple(vec.run_style(r) for r in runs) == vec.DRAWING_ORDER
    c = vec.fig2_curves(paths)
    assert abs(c["D"][:, 1].min() - 0.98) < 0.005 and abs(c["D"][:, 1].max() - 1.73) < 0.01   # Table 2
    assert abs(c["U"][:, 1].min() - 0.53) < 0.005 and abs(c["U"][:, 1].max() - 1.17) < 0.005
    # eq. (1) played no part in the classification, so it is now an independent check on B
    assert np.abs(c["B"][:, 1] - vec.b_formula(c["B"][:, 0])).max() < 0.0025

    def has(k, age, value=None):
        hit = np.abs(c[k][:, 0] - age) < 0.002
        return hit.any() if value is None else (hit & (np.abs(c[k][:, 1] - value) < 0.0002)).any()
    # CP-R5's disputed vertices: B's dots at 19.065 and 23.538 Ma, U's last dash from 1.171 to 0.054 Ma
    assert has("B", 19.0646) and has("B", 23.5378) and not has("D", 19.0646) and not has("D", 23.5378)
    assert has("U", 1.1714) and has("U", 0.0544, 1.0005) and not has("W", 1.1714)
    assert has("D", 0.0544, 1.0005) and c["B"][-1, 0] == pytest.approx(1.1714, abs=1e-3)
    assert c["B"][-1, 1] == pytest.approx(0.99724, abs=2e-5)
    stored = vec.read_fig2()
    for k in "DUEWB":
        assert np.allclose(stored[k], c[k], atol=1e-4)


def test_forcings_keep_observations_and_anchor_separate():
    pts = vec.read_fig2()
    for k in "DUEW":
        assert pts[k][:, 0].min() > 0.05                     # observed points stop at 0.054 Ma
        a, v = m._fig2()[k]
        assert a[0] == 0.0 and v[0] == 1.0                    # the anchor, p. 401
        assert abs(m.forcing_value(k, 0.0544) - min(pts[k][-1, 1], 1.0 if k in "EW" else 9.0)) < 1e-9


def test_r5_switches_time_the_formula_forcings_within_each_myr():
    # CP-R111, R116: under R5(c) the Sun and CP_land follow the solver's age and B takes the Myr's younger end, while
    # U, D, W and E stay at the older end; a recorded whole Ma takes the forcings of the Myr it starts
    c = replace(m.FAITHFUL, **m.R5C)
    seg = m._segment_forcings(350, c, False)
    held = m.forcings(350.0)
    assert seg(349.5)["I"] == m.solar(349.5) and seg(349.5)["CPland"] == m.cpland(349.5) != held["CPland"]
    assert all(seg(349.5)[k] == held[k] for k in m.TABLE_FORCINGS)
    young = m._segment_forcings(100, c, False)
    assert young(100.0)["B"] == young(99.2)["B"] == m.b_forcing(99.0) != m.b_forcing(100.0)
    assert m._segment_forcings(100, replace(m.FAITHFUL, b_step="continuous", b_lag=-0.5), False)(99.5)["B"] == \
        m.b_forcing(99.0)  # CP-R116's countercheck
    a = m._segment_forcings(350, replace(m.FAITHFUL, **m.R5A), False)
    assert a(349.5)["I"] == m.solar(350.0) and a(349.5)["B"] == m.b_forcing(350.0)  # R5(a): all at the older end
    assert m.forcings(100.0, c)["B"] == m.b_forcing(100.0)  # B as a forcing keeps its labelled age (CP-R125)
    with pytest.raises(ValueError, match="R5"):  # a switch with R5(b)'s interpolation conflicts
        replace(m.FAITHFUL, forcing_steps="linear", sun_step="continuous")
    over = replace(c, forcing_override=(("I", ck1992.S0), ("CPland", 1.0)))  # overrides still win (CP-R6)
    assert m._segment_forcings(350, over, False)(349.5)["I"] == ck1992.S0
    assert m._segment_forcings(350, over, False)(349.5)["CPland"] == 1.0


E_FREE = ("ccdeg", "ocdeg", "oxidw", "pyrw", "mocb", "mopb", "monb", "nfix", "denit", "fepb", "capb", "mpsb", "mgsb",
          "anox", "newp")  # fluxes that do not depend on plant evolution E


def test_the_archived_readout_moves_only_the_reported_fluxes(staggered_baseline, staggered_run3):
    # CP-R113, R126: the archived-style readout takes E one Myr older in the reported fluxes and leaves the states, V,
    # T and every flux that does not depend on E, carbonate degassing under R5(c) included, as the run made them, in
    # run 1 and in run 3, whose oxidative weathering has its own law; it needs the run's reading
    for out, r in ((staggered_baseline, replace(m.FAITHFUL, **m.R5C)), (staggered_run3, replace(m.RUNS["3"], **m.R5C))):
        read = m.archived_fluxes(out, r)
        assert np.array_equal(read["V"], out["V"]) and np.array_equal(read["O"], out["O"])
        for k in E_FREE:
            np.testing.assert_allclose(read[k], out[k], rtol=1e-11, atol=0, err_msg=k)
        moved = np.array([m.forcings(a + 1.0, r)["E"] != m.forcings(a, r)["E"] for a in out["age"]])
        assert moved.sum() > 100 and (read["locb"][moved] != out["locb"][moved]).all()
        np.testing.assert_allclose(read["locb"][~moved], out["locb"][~moved], rtol=1e-11, atol=0)
    with pytest.raises(TypeError):
        m.archived_fluxes(staggered_baseline)
    with pytest.raises(ValueError, match="e_lag"):
        m.archived_fluxes(staggered_baseline, replace(m.FAITHFUL, **m.R5C, e_lag=1))


def test_overrides_reach_the_integrator():
    # CP-R6: a held forcing must survive the evolving spin-up sun and every R5 timing (CP-R129: each R5 mode is
    # directly selectable, whatever the default)
    held = (("I", ck1992.S0), ("CPland", 1.0), ("B", 1.0))
    for kw, age_hi, age, spinup in (({"spinup_sun": "evolving"}, 551, 550.5, True),
                                    ({"forcing_steps": "linear"}, 500, 499.5, False),
                                    ({"forcing_steps": "held"}, 350, 349.5, False),
                                    ({"forcing_steps": "staggered"}, 350, 349.5, False)):
        r = replace(m.FAITHFUL, **kw, forcing_override=held)
        assert all(m._segment_forcings(age_hi, r, spinup)(age)[k] == v for k, v in held), kw
    for mode in ("held", "linear", "staggered"):
        assert m.Reading(forcing_steps=mode).forcing_steps == mode
    c = m.controls()
    assert dict(c["present_I"].forcing_override)["I"] == ck1992.S0
    assert dict(c["held550"].forcing_override)["I"] == m.solar(550)
    assert m._segment_forcings(300, c["cpland1"], False)(299.5)["CPland"] == 1.0


def test_marine_cp_law_endmembers():
    # CP-R2: LW1 eq. (19) and the prose of p. 412 put 217 under oxic and 4340 under anoxic water, and
    # about 250 today (anox 0.14); eq. (33) as printed reverses the endmembers
    lw, printed = m.RUNS["2"], replace(m.RUNS["2"], cp_law="printed")
    assert m.cp_sea(0.0, lw) == pytest.approx(217.0) and m.cp_sea(1.0, lw) == pytest.approx(4340.0)
    assert m.cp_sea(0.14, lw) == pytest.approx(250.288, abs=1e-3)
    assert m.cp_sea(0.0, printed) == pytest.approx(4340.0) and m.cp_sea(1.0, printed) == pytest.approx(217.0)
    assert m.cp_sea(0.14, printed) == pytest.approx(1185.79, abs=1e-2)
    assert m.cp_sea(0.9, m.FAITHFUL) == 250.0
    # at present stocks the printed law buries a fifth of the organic P, adding 4.58 ocean P stocks per Myr;
    # LW1's law leaves only the gap between 250.288 and Table 4's 250
    assert abs(m.steady_state_residuals(lw)["P"]) < 0.01
    assert m.steady_state_residuals(printed)["P"] == pytest.approx(4.58, abs=0.01)


PAPER = {"forcing_source": "fig2", "ocdeg_taper": False, "t_amend": "atm"} | m.R5A  # the defaults before CP-R86
PRODUCT = replace(m.FAITHFUL, anox="printed", spinup_sun="held", **PAPER)  # R1(a) and R4(a), defaults at the freeze
HELD = replace(m.FAITHFUL, spinup_sun="held", **PAPER)  # the quotient, the spin-up Sun held: the default before CP-R56


def test_r8c_takes_the_seeds_of_the_later_codes():
    # Tier 3: both later implementations seed the rocks "from COPSE 5_14 code"; R8(c) is that, the default since CP-R70
    d = m.present_isotopes(replace(m.FAITHFUL, isotopes="code"))
    assert d == {"A": 0.0, "C": 1.0, "G": -26.0, "S": 20.0, "GYP": 20.0, "PYR": -15.0}
    steady = m.present_isotopes(replace(m.FAITHFUL, isotopes="steady"))
    assert {k: steady[k] for k in ("A", "S", "GYP")} == {"A": 0.0, "S": 20.0, "GYP": 20.0}
    assert steady["PYR"] == pytest.approx(-15.0)
    assert m.FAITHFUL.isotopes == "code" and m.present_isotopes() == d  # the default since CP-R70


def test_the_public_default_evolves_the_sun_and_the_frozen_cases_hold_it():
    # CP-R56: R4(b) is the reconstruction default for every run; CP-R57: every frozen family keeps R4(a)
    from terra_prisca.carbon_cycle import copse2004_archive as arc
    from terra_prisca.carbon_cycle import copse2004_fig4 as f4
    assert m.FAITHFUL.spinup_sun == "evolving" and {r.spinup_sun for r in m.RUNS.values()} == {"evolving"}
    for family in (fid.cases(), f4.cases(), {k: ("1", r) for k, r in arc.cases().items()}):
        for name, (_, r) in family.items():
            assert r.spinup_sun == ("evolving" if "R4(b)" in name else "held"), name
            assert r.isotopes == ("sources" if "R8(b)" in name else "steady"), name
            assert r.nfix_units == "concentrations", name
    assert fid.FROZEN.spinup_sun == "held"


def test_the_public_default_takes_the_table_and_the_taper_and_the_frozen_cases_do_not():
    # CP-R86 and R90: R11(c) and R17(b) are the reconstruction defaults; CP-R99: every frozen family keeps
    # Fig. 2's forcings and eq. (11) as printed
    from terra_prisca.carbon_cycle import copse2004_archive as arc
    from terra_prisca.carbon_cycle import copse2004_fig4 as f4
    from terra_prisca.carbon_cycle import copse2004_forcing_table as ft
    assert {(r.forcing_source, r.ocdeg_taper) for r in m.RUNS.values()} == {("table", True)}
    for family in (fid.cases(), f4.cases(), {k: ("1", r) for k, r in arc.cases().items()}):
        for name, (_, r) in family.items():
            assert (r.forcing_source, r.ocdeg_taper) == ("fig2", False), name
    assert (ft.FREEZE.forcing_source, ft.as_reading().forcing_source) == ("fig2", "table")
    assert not ft.FREEZE.ocdeg_taper and not ft.as_reading().ocdeg_taper


def test_the_public_default_takes_r3e_and_the_frozen_cases_keep_r3b():
    # CP-R105: R3(e) is the default in every run; CP-R108: every frozen family keeps R3(b) unless its name says
    # another R3 reading, and so do the supplement's historical cases
    from terra_prisca.carbon_cycle import copse2004_archive as arc
    from terra_prisca.carbon_cycle import copse2004_fig4 as f4
    from terra_prisca.carbon_cycle import copse2004_forcing_table as ft
    from terra_prisca.carbon_cycle import copse2004_supplement as sup
    assert {r.t_amend for r in m.RUNS.values()} == {"code"}
    named = {"R3(a)": "offset", "R3(a')": "offset_exact", "R3(c)": "s0", "R3(d)": "greenhouse"}
    for family in (fid.cases(), f4.cases(), {k: ("1", r) for k, r in arc.cases().items()}):
        for name, (_, r) in family.items():
            assert r.t_amend == next((v for k, v in named.items() if k in name), "atm"), name
    assert {sup.Q.t_amend, sup.P.t_amend, sup.reading("9").t_amend, ft.FREEZE.t_amend} == {"atm"}
    assert sup.R82["t_amend"] == "atm"


def test_the_public_default_takes_r5c_and_the_frozen_cases_keep_r5a():
    # CP-R120: R5(c) is the default in every run; every frozen family and the supplement's historical readings bind
    # R5(a) by value with no switch set, so they keep the timing they were scored with
    from terra_prisca.carbon_cycle import copse2004_archive as arc
    from terra_prisca.carbon_cycle import copse2004_fig4 as f4
    from terra_prisca.carbon_cycle import copse2004_forcing_table as ft
    from terra_prisca.carbon_cycle import copse2004_supplement as sup
    older = {"I": "older", "CPland": "older", "B": "older"}
    assert {r.forcing_steps for r in m.RUNS.values()} == {"staggered"}
    assert m.steps(m.FAITHFUL) == {"I": "continuous", "CPland": "continuous", "B": "younger"}
    for family in (fid.cases(), f4.cases(), {k: ("1", r) for k, r in arc.cases().items()}):
        for name, (_, r) in family.items():
            assert r.forcing_steps == ("linear" if "R5(b)" in name else "held"), name
            assert (r.sun_step, r.cpland_step, r.b_step) == (None, None, None), name
    for r in (sup.Q, sup.reading("1"), ft.FREEZE, replace(m.FAITHFUL, **sup.SINCE_R105)):
        assert m.steps(r) == older
    assert m.steps(replace(m.FAITHFUL, **sup.SINCE_R120)) == m.steps(m.FAITHFUL)


def test_the_table_is_read_verbatim():
    # CP-R87 and R98: the table's W is 0.750 through 115 Ma and 0.767 at 114 Ma, at the public entry point, and
    # R12(b), a correction to Fig. 2's drawing, cannot be combined with it
    t = m.forcing_table()
    assert len(t["age"]) == 552 and (t["age"][0], t["age"][-1]) == (600.0, 0.0)
    for age in (300.0, 200.0, 115.0, 114.0, 50.0, 0.0):  # plateau ages and ramp ages
        f = m.forcings(age)
        i = int(np.where(t["age"] == age)[0][0])
        assert all(f[k] == t[k][i] for k in m.TABLE_FORCINGS), age
    assert (m.forcings(200.0)["W"], m.forcings(115.0)["W"], m.forcings(114.0)["W"]) == (0.75, 0.75, 0.767)
    with pytest.raises(ValueError, match="R12"):
        replace(m.FAITHFUL, w_plateau="text")
    lagged = replace(m.FAITHFUL, e_lag=1)  # CP-R97's countercheck: E alone read one Myr older
    assert m.forcings(400.0, lagged)["E"] == m.forcings(401.0)["E"] != m.forcings(400.0)["E"]
    assert all(m.forcings(400.0, lagged)[k] == m.forcings(400.0)[k] for k in ("U", "D", "W"))


def test_a_caller_cannot_change_the_table_later_runs_read():
    # CP-R109: the table a caller receives is a copy; the one every run reads is read-only
    t = m.forcing_table()
    i = int(np.where(t["age"] == 200.0)[0][0])
    t["W"][i] = 0.5
    assert m.forcings(200.0)["W"] == 0.75 and m.forcing_table()["W"][i] == 0.75
    with pytest.raises(ValueError, match="read-only"):
        m._table()["W"][i] = 0.5


def test_anoxia_responds_to_productivity_in_opposite_senses():
    # CP-R3: at 1 PAL, half of today's production gives 0.57 under the product and none under the quotient;
    # double production exchanges them. The quotient is the default since CP-R24.
    q = m.FAITHFUL
    assert q.anox == "quotient" and PRODUCT.anox == "printed"
    assert m.anoxic_fraction(1.0, 0.5, PRODUCT) == pytest.approx(0.57) and m.anoxic_fraction(1.0, 0.5, q) == 0.0
    assert m.anoxic_fraction(1.0, 2.0, PRODUCT) == 0.0 and m.anoxic_fraction(1.0, 2.0, q) == pytest.approx(0.57)
    assert m.anoxic_fraction(1.0, 1.0, PRODUCT) == m.anoxic_fraction(1.0, 1.0, q) == pytest.approx(0.14)


def test_nitrate_surplus_separates_the_fixation_readings():
    # CP-R4: at Table 1 phosphate and twice its nitrate, the printed square gives 38.27 times today's
    # fixation and LW1's switch gives none
    cutoff = replace(m.FAITHFUL, nfix="cutoff")
    conc = replace(m.FAITHFUL, nfix_units="concentrations")
    assert m.nitrogen_fixation(1.0, 2.0, conc) / m.K3 == pytest.approx(38.267, abs=0.001)
    assert m.nitrogen_fixation(1.0, 2.0) / m.K3 == pytest.approx(37.591, abs=0.001)  # stocks, the default
    assert m.nitrogen_fixation(1.0, 2.0, cutoff) == 0.0
    assert m.nitrogen_fixation(1.0, 1.0) == m.nitrogen_fixation(1.0, 1.0, cutoff) == pytest.approx(m.K3)


def test_run11_readings_differ_only_in_the_land_fractionation():
    # CP-R15: Table 3 sets J = 0 in eq. (46) only; the p. 427 text also removes it from eq. (49).
    # CP-R44: run 11's default is (b); the frozen Tier 1 cases keep (a) by value
    both, marine = m.RUNS["11"], replace(m.RUNS["11"], j_o2_land=m.J_O2)
    assert (both.j_o2_marine, both.j_o2_land) == (0.0, 0.0)
    frozen = fid.cases()
    assert (frozen["run 11"][1].j_o2_marine, frozen["run 11"][1].j_o2_land) == (0.0, m.J_O2)
    assert (frozen["run 11 R15(b)"][1].j_o2_marine, frozen["run 11 R15(b)"][1].j_o2_land) == (0.0, 0.0)
    x = m.initial_state()
    x[2] = 2.0
    f = m.forcings(0.0)
    F = m.fluxes(x, f)
    qa, qb, q1 = (m.isotope_terms(x, F, r) for r in (marine, both, m.FAITHFUL))
    assert qa["d_mocb"] == qb["d_mocb"] == pytest.approx(q1["d_mocb"] + 5.0)
    assert qa["d_locb"] == q1["d_locb"] and qb["d_locb"] == pytest.approx(q1["d_locb"] + 5.0)


def test_run3_stops_where_oxygen_is_exhausted():
    # CP-R1: without the sqrt(o) weathering feedback the printed equations exhaust O2 and sulfate at
    # 545.28 Ma (with the Sun held, the default then); the run reports it instead of continuing with
    # negative stocks
    out = m.run(replace(m.RUNS["3"], anox="printed", spinup_sun="held", **PAPER))
    d = out["depleted"]
    assert d["reservoir"] == "O" and 545.25 < d["age"] < 545.32
    assert d["state"]["S"] < 1e-5 and out["age"][-1] == 546 and (out["O"] > 0).all()
    q = m.run(replace(m.RUNS["3"], spinup_sun="held", **PAPER))["depleted"]
    assert q["reservoir"] == "O" and 544.9 < q["age"] < 545.1
    q = m.run(replace(m.RUNS["3"], **PAPER))["depleted"]  # the defaults from CP-R56 to CP-R85
    assert q["reservoir"] == "O" and 544.05 < q["age"] < 544.2
    q = m.run(replace(m.RUNS["3"], ocdeg_taper=False, t_amend="atm"))["depleted"]  # R11(c), eq. (11) as printed, R3(b)
    assert q["reservoir"] == "O" and 544.05 < q["age"] < 544.2
    # the default since CP-R90: degassing tapers below 0.1 PAL and run 3 survives; least O2 0.01592 under R3(b),
    # 0.01596 under R3(e) (CP-R105), and 0.01595 under R5(c) (CP-R120), the defaults since
    out = m.run(m.RUNS["3"])
    assert out["depleted"] is None and 0.015 < out["O"].min() < 0.017


@pytest.fixture(scope="module")
def baseline():
    return m.run()


@pytest.fixture(scope="module")
def product_baseline():
    return m.run(PRODUCT)


@pytest.fixture(scope="module")
def held_baseline():
    return m.run(HELD)


@pytest.fixture(scope="module")
def staggered_baseline():
    return m.run(replace(m.FAITHFUL, **m.R5C))


@pytest.fixture(scope="module")
def staggered_run3():
    return m.run(replace(m.RUNS["3"], **m.R5C))


@pytest.fixture(scope="module")
def linear_baseline():
    return m.run(replace(m.FAITHFUL, forcing_steps="linear"))


def test_drift_today_uses_the_forcings_the_last_row_records(held_baseline, linear_baseline, staggered_baseline):
    # CP-R128: the 0-Ma row starts no Myr, so drift there takes the forcings the run recorded at 0 Ma, under every
    # R5 mode; under R5(c) that is B(0), not B(-1). Rebuilt from the row's own fluxes, d(ln A)/dt agrees.
    for out, r in ((held_baseline, HELD), (linear_baseline, replace(m.FAITHFUL, forcing_steps="linear")),
                   (staggered_baseline, replace(m.FAITHFUL, **m.R5C))):
        assert out["depleted"] is None and out["age"][-1] == 0.0
        f = {k: out[k][-1] for k in ("oxidw", "ocdeg", "carbw", "ccdeg", "locb", "mocb", "mccb")}
        rebuilt = (f["oxidw"] + f["ocdeg"] + f["carbw"] + f["ccdeg"] - f["locb"] - f["mocb"] - f["mccb"]) * 1e6
        assert m.drift(out, r, 0)["A"] == pytest.approx(rebuilt / m.A0 / out["A"][-1], rel=1e-9), r.forcing_steps
    assert m.drift(staggered_baseline, replace(m.FAITHFUL, **m.R5C), 0)["A"] == pytest.approx(-0.017863747, abs=1e-9)


def test_drift_needs_the_runs_own_reading(staggered_run3):
    # CP-R137: run 3's rates, rebuilt from its own stored fluxes, set the sign drift must give: O at 550 Ma and A at
    # 0 Ma. The reading is required, since run 1's equations reverse both; the whole-Ma rule rejects other ages.
    out, r = staggered_run3, replace(m.RUNS["3"], **m.R5C)
    i, j = int(np.where(out["age"] == 550)[0][0]), int(np.where(out["age"] == 0)[0][0])
    f = {k: out[k] for k in ("locb", "mocb", "oxidw", "ocdeg", "mpsb", "pyrw", "carbw", "ccdeg", "mccb")}
    d_o = (f["locb"] + f["mocb"] - f["oxidw"] - f["ocdeg"] + 2 * f["mpsb"] - 2 * f["pyrw"])[i] * 1e6 / m.O0 / out["O"][i]
    d_a = (f["oxidw"] + f["ocdeg"] + f["carbw"] + f["ccdeg"] - f["locb"] - f["mocb"] - f["mccb"])[j] * 1e6 / m.A0
    assert m.drift(out, r, 550)["O"] == pytest.approx(d_o, rel=1e-9) and d_o == pytest.approx(-0.053841, abs=1e-6)
    d_a /= out["A"][j]
    assert m.drift(out, r, 0)["A"] == pytest.approx(d_a, rel=1e-9) and d_a == pytest.approx(-0.0223194, abs=1e-7)
    with pytest.raises(TypeError):
        m.drift(out, age=550)
    with pytest.raises(ValueError, match="whole Ma"):
        m._record_forcings(100.5, r)


def test_the_two_named_anoxia_laws_stay_distinct(baseline, held_baseline, product_baseline):
    # CP-R40: the reconstruction default (quotient) and the literal reading (product) are separate runs.
    # Between 330 and 150 Ma the quotient's ocean is oxic at every age; the product's is anoxic at 161 of
    # the 181 (up to 0.255), so its O2 departs by 0.018 PAL RMS (CP-R39). Held and product differ in R1 alone.
    sel = (baseline["age"] <= 330) & (baseline["age"] >= 150)
    assert (baseline["anox"][sel] == 0).all() and (held_baseline["anox"][sel] == 0).all()
    assert (product_baseline["anox"][sel] == 0).sum() == 20 and product_baseline["anox"][sel].max() > 0.25
    assert np.sqrt(np.mean((held_baseline["O"] - product_baseline["O"]) ** 2)) > 0.015


def _moles(out, k):
    return out[k] * m.SIZES[m.RESERVOIRS.index(k)]


def test_baseline_completes_without_nitrate_surplus(baseline):
    assert baseline["depleted"] is None and baseline["age"][-1] == 0
    assert baseline["excess"].min() > 0.5   # R9's cutoff never acts on the baseline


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


OBSERVABLES = ("T", "d_mccb", "dS", "anox", "V")


@pytest.mark.parametrize("kw", [{"rtol": 1e-6, "atol": 1e-9}, {"method": "BDF"}])
def test_solver_does_not_matter(baseline, kw):
    # R6: a looser tolerance, or a second stiff method, moves no stock or observable materially
    other = m.run(**kw)
    for k in m.RESERVOIRS:
        assert np.abs(other[k] / baseline[k] - 1).max() < 1e-3, k
    for k in OBSERVABLES:
        assert np.abs(other[k] - baseline[k]).max() < 0.01, k


def test_spinup_leaves_measured_disequilibrium(baseline, product_baseline, held_baseline):
    # CP-R10: the 50-Myr spin-up of p. 400 is kept; at 550 Ma sulfate still falls 1.43 percent per Myr
    # (measured under the product with the Sun held, the defaults then; the quotient differs only in O2's
    # drift). The evolving Sun of R4(b), the default since CP-R56, leaves nearly the same drift, and the table's
    # forcings (R11(c), the default since CP-R86) and R3(e) (the default since CP-R105) the same at these digits.
    # R5(c) (CP-R120) leaves the spin-up unchanged.
    # Each drift uses its run's reading.
    d = m.drift(product_baseline, PRODUCT)
    assert d["S"] == pytest.approx(-0.01433, abs=5e-5) and d["CAL"] == pytest.approx(0.01074, abs=5e-5)
    assert d["O"] == pytest.approx(-0.00866, abs=5e-5)
    d = m.drift(held_baseline, HELD)
    assert d["S"] == pytest.approx(-0.01435, abs=5e-5) and d["CAL"] == pytest.approx(0.01074, abs=5e-5)
    assert d["O"] == pytest.approx(-0.00883, abs=5e-5)
    d = m.drift(baseline, m.FAITHFUL)
    assert d["S"] == pytest.approx(-0.01424, abs=5e-5) and d["CAL"] == pytest.approx(0.01057, abs=5e-5)
    assert d["O"] == pytest.approx(-0.00896, abs=5e-5)


def test_present_state_holds_for_600_myr_under_present_forcing():
    f = m.forcings(0.0)
    f.update({"D": 1.0, "U": 1.0, "E": 1.0, "W": 1.0, "B": 1.0, "I": ck1992.S0, "CPland": 1.0})
    x0 = m.initial_state()
    sol = solve_ivp(lambda t, y: m.derivatives(y, f)[0], (0, 100.0), x0, method="Radau", rtol=1e-9, atol=1e-12)
    drift = np.abs(sol.y[:10, -1] - 1.0)
    assert drift.max() < 0.01, dict(zip(m.RESERVOIRS, drift.round(5)))
    out = m.run(m.controls(replace(m.FAITHFUL, b_today="rescaled"))["unforced"])
    assert max(np.abs(out[k] - 1.0).max() for k in m.RESERVOIRS) < 1e-4


def test_w_plateau_and_b_today_readings():
    fig2 = replace(m.FAITHFUL, forcing_source="fig2")
    text = replace(fig2, w_plateau="text")
    assert abs(m.forcings(200.0, fig2)["W"] - 0.744) < 0.003
    assert abs(m.forcings(200.0, text)["W"] - 0.75 * m.forcings(200.0, fig2)["W"] / m.W_PLATEAU) < 1e-12
    assert m.forcings(0.0, text)["W"] == 1.0 and m.forcings(500.0, text)["W"] == m.forcings(500.0, fig2)["W"]
    rescaled = replace(m.FAITHFUL, b_today="rescaled")
    assert abs(m.forcings(0.0, rescaled)["B"] - 1.0) < 1e-12 and m.forcings(400.0, rescaled)["B"] > 0.75
