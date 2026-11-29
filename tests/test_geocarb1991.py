import numpy as np
import pytest

from terra_prisca.carbon_cycle import geocarb1991 as g


def wavy_forcings(delta_o=None):
    """Smooth non-trivial histories, so identities are tested away from unity."""
    return g.Forcings(
        f_A=lambda a: 1 - 0.2 * np.sin(a / 90),
        f_D=lambda a: 1 + 0.3 * np.sin(a / 70),
        f_G=lambda a: 1 + 0.25 * np.sin(a / 110),
        delta_o=delta_o or (lambda a: 1 + 2.5 * np.sin(a / 60) ** 2),
    )


@pytest.fixture(scope="module")
def standard():
    """The standard start, shot once under the primary readings (GC-R22)."""
    shot = g.shoot(wavy_forcings())
    assert shot.ok and shot.roots == 1
    return shot.start


@pytest.fixture(scope="module")
def primary(standard):
    return g.run(wavy_forcings(), g.Readings(), standard)


def test_table1_present_fluxes_close():
    # Eq. 1 with unit factors: inputs 20 + 5 match Table 1 burial 20 + 5;
    # eq. 11 gives 20 - 13.35 = 6.65 against the printed 6.7.
    assert g.K_WC * g.C0 + g.K_MC * g.C0 == pytest.approx(g.F_BC0)
    assert (g.K_WG + g.K_MG) * g.G0 == pytest.approx(g.F_BG0)
    assert g.F_BC0 - g.K_WC * g.C0 == pytest.approx(6.65)


def test_present_day_endpoints_and_their_assumptions():
    # GC-R26. Unit factors and delta_o = +1: 22.5 permil balances the printed
    # burial fluxes in eq. 2, where the coupled F_ws is 6.648, not 6.7.
    x = g.Factors(1, 1, 1, 1, 1, 1.0, 1.0, 22.5)
    fb = g.f_B_closed(g.IDENTITY_START, x)
    assert fb == pytest.approx(0.99219, abs=1e-5)
    assert g.fluxes(g.IDENTITY_START, x, fb).F_ws == pytest.approx(6.64768, abs=1e-5)
    # Primary reading with Table 1 rocks: 25 permil and literal eq. 14.
    fc = g.f_C_eq14(0.0)
    fb = g.present_day_f_B(25.0, fc)
    assert fb == pytest.approx(1.06702, abs=1e-5)
    assert g.rco2(0, fb) == pytest.approx(1.17047, abs=1e-5)
    assert g.present_day_f_B(25.0) == pytest.approx(1.0700, abs=1e-4)
    # The printed Table 3 endpoint, converted through the angiosperm law.
    assert g.rco2(0, g.TABLE3[0]) == pytest.approx(0.93062, abs=1e-5)
    # alpha that returns the printed 0.970 under eq. 14, and the 21.8 endpoint.
    from scipy.optimize import brentq
    alpha = brentq(lambda al: g.present_day_f_B(al, fc) - 0.970, 15, 30)
    assert alpha == pytest.approx(21.9598, abs=1e-4)
    assert g.present_day_f_B(21.8, fc) == pytest.approx(0.96411, abs=1e-5)


@pytest.mark.parametrize("age", [570, 420, 330, 200, 100, 40, 0])
def test_closed_form_satisfies_eqs_1_2_11(age):
    f = wavy_forcings()
    s = g.State(4700.0, 1550.0, 0.8, -24.9)
    x = g.factors(age, f, g.Readings())
    fb = g.f_B_closed(s, x)
    fl = g.fluxes(s, x, fb)
    assert fl.F_wc + fl.F_mc + fl.F_wg + fl.F_mg == pytest.approx(fl.F_bc + fl.F_bg, rel=1e-13)
    lhs = s.dC * (fl.F_wc + fl.F_mc) + s.dG * (fl.F_wg + fl.F_mg)
    rhs = x.delta_o * fl.F_bc + (x.delta_o - x.alpha) * fl.F_bg
    assert lhs == pytest.approx(rhs, rel=1e-12)
    assert fl.F_bc - fl.F_wc == pytest.approx(fl.F_ws, rel=1e-12)
    # Berner's iteration converges to the same value.
    seed = 1.0
    for _ in range(200):
        seed = g.f_B_update(s, x, seed)
    assert seed == pytest.approx(fb, rel=1e-10)


def test_primary_run_conserves_and_is_admissible(primary):
    C, G, dC, dG = (primary.series(k) for k in ("C", "G", "dC", "dG"))
    assert np.max(np.abs(C + G - 6250.0)) < 1e-9
    assert np.max(np.abs(C * dC + G * dG + 21875.0)) < 1e-8
    assert len(primary.ages) == 571 and primary.ages[0] == 570 and primary.ages[-1] == 0
    assert primary.admissible
    assert max(primary.residuals().values()) < 1e-12


def test_inadmissible_exact_shot_is_reported_not_hidden():
    # GC-R21 regression: under R1d the exact terminal fit needs G(570) < 0.
    shot = g.shoot(wavy_forcings(), g.with_readings(alpha="R1d"))
    assert not shot.ok and shot.roots == 1
    assert shot.start.G == pytest.approx(-84.559, abs=1e-3)
    bad = shot.failures["G<=0"]
    assert len(bad) == 19 and bad[0] == 570 and bad[-1] == 552
    r = g.run(wavy_forcings(), g.with_readings(alpha="R1d"), shot.start)
    assert not r.admissible and "G<=0" in r.failures()


def test_young_alpha_change_on_shared_start_leaves_older_trajectory(standard):
    # GC-R22: alpha differs only below 140 Ma, so with one start everything
    # through the 140 Ma node (and the state it advances to) is identical.
    f = wavy_forcings()
    a = g.run(f, g.Readings(), standard)
    b = g.run(f, g.with_readings(alpha="R1c"), standard)
    old = a.ages >= 140
    np.testing.assert_array_equal(a.series("f_B")[old], b.series("f_B")[old])
    for k in ("C", "G", "dC", "dG"):
        np.testing.assert_array_equal(a.series(k)[: old.sum() + 1], b.series(k)[: old.sum() + 1])
    assert np.any(a.series("f_B")[~old] != b.series("f_B")[~old])
    # Re-shooting the same reading is a different experiment: it moves 520 Ma.
    reshot = g.shoot(f, g.with_readings(alpha="R1c"))
    c = g.run(f, g.with_readings(alpha="R1c"), reshot.start)
    assert a.series("f_B")[50] == pytest.approx(1.14062, abs=1e-5)
    assert c.series("f_B")[50] == pytest.approx(3.13514, abs=1e-5)


def test_table1_control_holds_all_four_and_ties_at_present(primary):
    # GC-R23: the control freezes Table 1 whatever start other runs use, and it
    # meets the primary run (shot exactly to Table 1) at 0 Ma.
    c = g.table1_control(wavy_forcings())
    for k, v in (("C", g.C0), ("G", g.G0), ("dC", g.DELTA_C0), ("dG", g.DELTA_G0)):
        assert np.all(c.series(k) == v)
    assert c.series("f_B")[-1] == pytest.approx(primary.series("f_B")[-1], rel=1e-12)
    assert c.series("f_B")[0] == pytest.approx(3.31386, abs=1e-5)


@pytest.mark.parametrize("kw", [
    {"alpha": "R1e"}, {"f_C": "eq41"}, {"solve": "newton"}, {"mix": "blend"},
    {"forcing_point": "midpont"},
    {"forcing_point": "midpoint", "solve": "lagged"},
    {"forcing_point": "midpoint", "solve": "two_pass"},
    {"first_seed": 1.0}, {"dt": 4}, {"dt": 11}, {"dt": 0}, {"dt": -1},
    {"alpha_knots": (25.0,) * 7}, {"alpha": "R1e", "alpha_knots": (25.0,) * 6},
    {"alpha": "R1e", "alpha_knots": (30.5,) * 7},
])
def test_unsupported_readings_raise(kw):
    # GC-R24, R30, R31, R32: a mislabel or an undefined combination never runs.
    with pytest.raises(ValueError):
        g.with_readings(**kw)


def test_finite_pass_controls_report_eq11_residuals(standard, primary):
    # GC-R28: eqs 1 and 2 hold by construction; eq. 11 measures stopping early.
    f = wavy_forcings()
    lag = g.run(f, g.with_readings(solve="lagged"), standard).residuals()
    two = g.run(f, g.with_readings(solve="two_pass"), standard).residuals()
    assert primary.residuals()["eq11"] < 1e-12
    assert lag["eq11"] == pytest.approx(0.04282, abs=1e-5)
    assert two["eq11"] == pytest.approx(0.00532, abs=1e-5)
    assert max(lag["eq1"], lag["eq2"], two["eq1"], two["eq2"]) < 1e-12


def test_first_seed_effect_decays(standard):
    # GC-R30, testing p. 351's "initial value assumed for f_B was found to be
    # unimportant": a seed of 1 shifts f_B(570) by 0.088 after one pass; the
    # difference falls below 1e-4 within ten steps and stays there.
    f = wavy_forcings()
    exact = g.run(f, g.with_readings(solve="lagged"), standard).series("f_B")
    one = g.run(f, g.with_readings(solve="lagged", first_seed=1.0), standard).series("f_B")
    assert one[0] == pytest.approx(1.66855, abs=1e-5)
    d = np.abs(one - exact)
    assert d[0] > 0.08 and np.max(d[10:]) < 1e-4
    two = g.run(f, g.with_readings(solve="two_pass", first_seed=1.0), standard)
    assert two.series("f_B")[0] == pytest.approx(1.56770, abs=1e-5)


def test_midpoint_and_fine_step_variants(standard, primary):
    # R7b and R7c run from the same start, conserve, and stay admissible.
    f = wavy_forcings()
    mid = g.run(f, g.with_readings(forcing_point="midpoint"), standard)
    fine = g.run(f, g.with_readings(dt=0.1), standard)
    assert len(fine.ages) == 5701 and abs(fine.ages[-1]) < 1e-9
    for r in (mid, fine):
        assert r.admissible
        C, G, dC, dG = (r.series(k) for k in ("C", "G", "dC", "dG"))
        assert np.max(np.abs(C + G - 6250.0)) < 1e-8
        assert np.max(np.abs(C * dC + G * dG + 21875.0)) < 1e-7
        assert r.series("f_B")[-1] != primary.series("f_B")[-1]
        assert r.series("f_B")[-1] == pytest.approx(primary.series("f_B")[-1], rel=0.05)


def test_pre_plant_f_E_enters_only_with_f_B(standard):
    # GC-R6: f_E multiplies f_B wherever it appears, so the rock trajectory is
    # unchanged and RCO2 before 350 Ma (linear law) scales as 1/f_E.
    f = wavy_forcings()
    a = g.run(f, g.with_readings(pre_plant_f_E=0.15), standard)
    b = g.run(f, g.with_readings(pre_plant_f_E=0.30), standard)
    np.testing.assert_allclose(a.series("C"), b.series("C"), rtol=1e-12)
    np.testing.assert_allclose(a.series("F_bg"), b.series("F_bg"), rtol=1e-12)
    old = a.ages >= 350
    np.testing.assert_allclose(b.rco2[old], a.rco2[old] / 2, rtol=1e-10)


def test_fertilisation_exponent_changes_only_young_rco2(standard):
    # GC-R16: f_B is identical; RCO2 differs only once the angiosperm law enters.
    f = wavy_forcings()
    a = g.run(f, g.with_readings(fert=0.4), standard)
    b = g.run(f, g.with_readings(fert=1.0), standard)
    np.testing.assert_array_equal(a.series("f_B"), b.series("f_B"))
    old = a.ages >= 130
    np.testing.assert_allclose(a.rco2[old], b.rco2[old], rtol=1e-12)
    assert np.all(np.abs(a.rco2[~old] - b.rco2[~old]) > 0)


def test_f_C_prescriptions_endpoints():
    assert g.f_C_eq14(150) == 0.75 and g.f_C_eq14(0) == pytest.approx(0.99722, abs=1e-5)
    assert g.f_C_table2(149.999) == pytest.approx(1.0, abs=1e-4)
    assert g.f_C_table2(0) == pytest.approx(0.75278, abs=1e-5)


def test_table3_transcription():
    assert sorted(g.TABLE3) == list(range(0, 571, 10))
    assert (g.TABLE3[570], g.TABLE3[520], g.TABLE3[300], g.TABLE3[160], g.TABLE3[0]) == (
        5.28, 17.82, 0.90, 2.25, 0.97)


def test_table3_rco2_identities():
    r = g.table3_rco2()
    for a, fb in g.TABLE3.items():
        if a >= 350:
            assert r[a] == pytest.approx(fb)
        elif 130 <= a <= 300:
            assert r[a] == pytest.approx(fb ** 2)
    assert r[160] == pytest.approx(5.0625)
    # GC-R7, R27: the two mixing readings differ most at 340 Ma, then 110, 120.
    b = g.table3_rco2("blend_inverse")
    gaps = sorted(((abs(b[a] - r[a]), a) for a in g.TABLE3), reverse=True)
    assert [a for _, a in gaps[:3]] == [340, 110, 120]
    assert gaps[0][0] == pytest.approx(1.40889, abs=1e-5)
    assert r[340] == pytest.approx(3.9294, abs=1e-4) and b[340] == pytest.approx(5.3383, abs=1e-4)


def test_blag_only_inversion_of_cretaceous_grid():
    # GC-R17: the largest Cretaceous f_B on the printed grid cannot give RCO2 > 100.
    fb = g.TABLE3[120]
    assert fb ** (1 / 0.22) == pytest.approx(36.0, abs=0.05)
    assert g._invert(g.law_blag, fb) == pytest.approx(47.7, abs=0.05)


def test_time_scale_has_23_printed_intervals_plus_quaternary():
    assert len(g.TIME_SCALE_RONOV1976) - 1 == 24


def test_printed_570_isotopes_with_exact_retrieval_force_identity_masses():
    # GC-R25: Berner (1990), Table 2 prints dC(570) = 1.5 and dG(570) = -23.5.
    # With both invariants and an exact return to Table 1, C(570) must be 5000.
    # Whether that start is compatible with the 1991 forcings is an empirical
    # question about the forcing history, tested on the digitised inputs.
    C = (-21875.0 - 6250.0 * g.DELTA_G0) / (g.DELTA_C0 - g.DELTA_G0)
    assert C == pytest.approx(5000.0)


def test_identity_start_returns_exactly_under_constant_delta_o():
    # GC-R25: with delta_o = +1.5 and alpha = 25 throughout, carbonate burial
    # carries the carbonate ratio and organic burial the organic one, so Table 1
    # is a fixed point whatever the geographic forcing does to f_B.
    r = g.run(wavy_forcings(lambda a: 1.5), g.Readings(), g.IDENTITY_START)
    assert np.max(np.abs(r.series("C") - g.C0)) < 1e-9
    assert np.max(np.abs(r.series("dG") - g.DELTA_G0)) < 1e-9
    assert r.series("f_B").min() < 1.0 and r.series("f_B").max() > 5.7


def test_identity_start_misses_under_varying_delta_o():
    end = g.run(wavy_forcings(), g.Readings(), g.IDENTITY_START).states[-1]
    assert abs(end.C - g.C0) > 1.0


def test_digitised_forcings_start_findings():
    # On the frozen traces the exact shot is admissible but needs a tiny,
    # isotopically absurd organic reservoir at 570 Ma; the identity start ends
    # within 2.5% of Table 1's carbonate mass (p. 351: "close").
    from terra_prisca.carbon_cycle import geocarb1991_fidelity as fid
    F = fid.forcings()
    shot = g.shoot(F)
    assert shot.ok and shot.start.G < 200 and shot.start.dG < -80
    end = g.run(F, g.Readings(), g.IDENTITY_START).states[-1]
    assert abs(end.C / g.C0 - 1) < 0.025


def test_plant_f_E_plateau_rescales_f_B_only(standard):
    # GC-R47: with converged feedback f_E * f_B and the rocks are unchanged, so
    # Berner (1990)'s 0.63 alternative rescales f_B exactly on the plateau.
    f = wavy_forcings()
    a = g.run(f, g.Readings(), standard)
    b = g.run(f, g.with_readings(plant_f_E=0.63), standard)
    np.testing.assert_allclose(a.series("C"), b.series("C"), rtol=1e-12)
    plateau = (a.ages <= 300) & (a.ages >= 130)
    np.testing.assert_allclose(b.series("f_B")[plateau], a.series("f_B")[plateau] * 0.75 / 0.63,
                               rtol=1e-10)


def test_r1e_knots_reproduce_r1a_and_r1d(standard):
    # R1e (message 3994): flat knots are R1a and knots on the ramp are R1d.
    f = wavy_forcings()
    flat = g.run(f, g.with_readings(alpha="R1e", alpha_knots=(25.0,) * 7), standard)
    np.testing.assert_array_equal(flat.series("f_B"), g.run(f, g.Readings(), standard).series("f_B"))
    ramp = tuple(21.8 + 3.2 * a / 140 for a in g.R1E_KNOT_AGES[1:])
    e = g.run(f, g.with_readings(alpha="R1e", alpha_knots=ramp), standard)
    d = g.run(f, g.with_readings(alpha="R1d"), standard)
    np.testing.assert_allclose(e.series("f_B"), d.series("f_B"), rtol=1e-12)


def test_ronov1994_transcription_and_matching():
    from terra_prisca.carbon_cycle import geocarb1991_checks as ck
    rows = ck.ronov_table()
    assert len(rows) == 112
    slips = {(s["epoch"], s["column"]): (s["units_sum"], s["printed"])
             for s in ck.ronov_sum_slips(rows)}
    assert slips == {("Paleocene", "erosion"): (100.25, 100.20),
                     ("Late Cretaceous", "seas"): (38.75, 38.72),
                     ("Early Cretaceous", "seas"): (32.94, 33.54),
                     ("Middle Jurassic", "seas"): (28.72, 28.79),
                     ("Middle Triassic", "erosion"): (106.89, 96.89),
                     ("Early Carboniferous", "seas"): (35.56, 35.46),
                     ("Middle Devonian", "erosion"): (78.07, 78.17)}
    for r in rows:  # GC-R86: nearest-integer percentages, except the Pliocene's truncated 5
        if r["unit"] == "whole continent":
            pc = 100 * r["seas"] / (r["erosion"] + r["sedimentation"])
            assert r["seas_pct"] == (np.floor(pc) if r["epoch"] == "Pliocene" else np.round(pc))
    pooled = ck.ronov_rows("1976 names")
    assert [(r["young_Ma"], r["old_Ma"]) for r in pooled] == list(
        zip(g.TIME_SCALE_RONOV1976[1:-1], g.TIME_SCALE_RONOV1976[2:]))
    assert [r["window"] for r in pooled].count("570-140 headline") == 15
    assert len(ck.ronov_rows("1994 ages")) == 28


def test_r6_burial_ordering_on_digitised_forcings():
    # At the standard f_C_old = 0.75 the Cretaceous burial maximum exceeds the
    # Permo-Carboniferous one on every start; f_C_old = 1 restores Berner's order.
    from terra_prisca.carbon_cycle import geocarb1991_checks as ck
    from terra_prisca.carbon_cycle import geocarb1991_fidelity as fid
    F = fid.forcings()
    std = g.shoot(F).start
    for start in ("standard", "identity", "frozen"):
        assert ck.burial_peaks(ck.r6_run(F, start, 0.75, std)["run"])["P_over_K"] < 1
        assert ck.burial_peaks(ck.r6_run(F, start, 1.0, std)["run"])["P_over_K"] > 1
    # GC-R87: at f_C_old = 1 the re-shot start is an exact root that fails the checks.
    pt = ck.r6_run(F, "re-shot", 1.0, std)
    assert pt["exact_root"] and not pt["admissible"] and pt["start"].G < 0


def test_r1e_implied_alpha_on_table1_rocks():
    # Table 3's 0 Ma row needs about 22 permil; its 100 Ma row needs more than 30.
    from terra_prisca.carbon_cycle import geocarb1991_checks as ck
    from terra_prisca.carbon_cycle import geocarb1991_fidelity as fid
    F = fid.forcings()
    assert abs(ck.implied_alpha_frozen(F, 0) - 21.96) < 0.01
    assert ck.implied_alpha_frozen(F, 100) > 30


def test_f_B_130_paths_step_the_model(standard):
    # GC-R92 search: its stepping must reproduce the model core along fixed paths.
    from terra_prisca.carbon_cycle import geocarb1991_checks as ck
    f = wavy_forcings()
    fb = ck.f_B_130_function(f, standard)
    for path, rd in (((30.0,) * 10, g.with_readings(alpha="R1c")), ((25.0,) * 10, g.Readings())):
        assert abs(fb(path) - ck._fb_at(g.run(f, rd, standard), [130])[0]) < 1e-12


def test_period_contrast_comes_from_the_isotope_record():
    # GC-R97: Mesozoic over Permo-Carboniferous median RCO2 at the Fig. 20 markers.
    # GC-G2: holding delta_o at Fig. 15's 1.0 permil removes the contrast.
    from terra_prisca.carbon_cycle import geocarb1991_checks as ck
    rows = {(r["trace"], r["series"]): r for r in ck.period_contrast()}
    for trace in ("claude", "codex"):
        assert rows[(trace, "plotted (Fig. 20)")]["ratio"] > 2.5
        assert rows[(trace, "rocks frozen at Table 1")]["ratio"] > 2.5
        assert rows[(trace, "forcing ratio (control)")]["ratio"] < 1.1
        for start in ("standard start, inherited", "identity start", "rocks frozen"):
            held = rows[(trace, f"delta_o held at 1.0: {start}")]
            assert held["status"] == "ok" and 0.9 < held["ratio"] < 1.2
        assert "ratio" not in rows[(trace, "delta_o held at 1.0: re-shot")]


def test_r6_order_turns_with_alpha_after_140():
    # GC-G1: at 30 permil after 140 Ma (R1c) every start has Berner's burial-peak
    # order at f_C_old = 0.75, the re-shot root included, and the identity start
    # crosses P = K inside 0.4-0.6, the band the declared rule reads as 0.5.
    from dataclasses import replace

    from scipy.optimize import brentq

    from terra_prisca.carbon_cycle import geocarb1991_checks as ck
    from terra_prisca.carbon_cycle import geocarb1991_fidelity as fid
    F = fid.forcings()
    std = g.shoot(F).start
    r1c = replace(g.Readings(), alpha="R1c")
    for start in ("standard", "re-shot", "identity", "frozen"):
        pt = ck.r6_run(F, start, 0.75, std, r1c)
        assert pt["admissible"] and ck.burial_peaks(pt["run"])["P_over_K"] > 1

    def excess(c):
        return ck.burial_peaks(ck.r6_run(F, "identity", c, std, r1c)["run"])["P_over_K"] - 1
    assert 0.4 < brentq(excess, 0.4, 0.6) < 0.6


def test_r6_search_reaches_a_failing_neighbour():
    # GC-R106: on the blind trace at 26.5 permil the re-shot root passes up to
    # 0.89 and fails at 0.90; P = K at 0.8575, inside the 0.85-0.90 interval.
    from functools import cache

    from terra_prisca.carbon_cycle import geocarb1991_checks as ck
    from terra_prisca.carbon_cycle import geocarb1991_fidelity as fid
    F = fid.forcings(source="codex")
    base = ck.r6_alpha_variants()["level 26.5"]
    run = cache(lambda c: ck.r6_run(F, "re-shot", c, None, base))
    root, edge = ck._r6_interval(run, 0.85, 0.90)
    assert abs(root - 0.85748) < 1e-3 and run(root)["admissible"]
    assert 0.89 <= edge < 0.90 and run(edge)["admissible"] and not run(0.90)["admissible"]
