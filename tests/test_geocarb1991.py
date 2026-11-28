import numpy as np
import pytest

from terra_prisca.carbon_cycle import geocarb1991 as g


def wavy_forcings():
    """Smooth non-trivial histories, so identities are tested away from unity."""
    return g.Forcings(
        f_A=lambda a: 1 - 0.2 * np.sin(a / 90),
        f_D=lambda a: 1 + 0.3 * np.sin(a / 70),
        f_G=lambda a: 1 + 0.25 * np.sin(a / 110),
        delta_o=lambda a: 1 + 2.5 * np.sin(a / 60) ** 2,
    )


def test_table1_present_fluxes_close():
    # Eq. 1 with unit factors: inputs 20 + 5 match Table 1 burial 20 + 5;
    # eq. 11 gives 20 - 13.35 = 6.65 against the printed 6.7.
    assert g.K_WC * g.C0 + g.K_MC * g.C0 == pytest.approx(g.F_BC0)
    assert (g.K_WG + g.K_MG) * g.G0 == pytest.approx(g.F_BG0)
    assert g.F_BC0 - g.K_WC * g.C0 == pytest.approx(6.65)


def test_present_day_alpha_closure():
    # Eq. 2 balances Table 1's burial fluxes only at alpha_c = 22.5 permil, and
    # Table 3's 0.97 at 0 Ma is matched by the lower end of Arthur's range.
    assert g.present_day_f_B(22.5) == pytest.approx(0.9922, abs=1e-4)
    assert round(g.present_day_f_B(21.8), 2) == 0.97
    assert g.present_day_f_B(25.0) == pytest.approx(1.070, abs=1e-3)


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


def test_rock_invariants_conserved_every_step():
    r = g.run(wavy_forcings(), g.with_readings(alpha="R1d"))
    C, G, dC, dG = (r.series(k) for k in ("C", "G", "dC", "dG"))
    assert np.max(np.abs(C + G - 6250.0)) < 1e-9
    assert np.max(np.abs(C * dC + G * dG + 21875.0)) < 1e-8
    assert len(r.ages) == 571 and r.ages[0] == 570 and r.ages[-1] == 0


def test_fixed_reservoir_control_holds_rocks():
    r = g.run(wavy_forcings(), fixed_reservoirs=True)
    assert np.all(r.series("C") == g.C0) and np.all(r.series("dG") == g.DELTA_G0)


def test_shooting_hits_table1_today():
    start = g.shoot(wavy_forcings())
    end = g.run(wavy_forcings(), start=start).states[-1]
    assert end.C == pytest.approx(g.C0, abs=1e-6)
    assert end.dC == pytest.approx(g.DELTA_C0, abs=1e-8)
    assert end.G == pytest.approx(g.G0, abs=1e-6)
    assert end.dG == pytest.approx(g.DELTA_G0, abs=1e-8)


def test_pre_plant_f_E_enters_only_with_f_B():
    # GC-R6: f_E multiplies f_B wherever it appears, so the rock trajectory is
    # unchanged and RCO2 before 350 Ma (linear law) scales as 1/f_E.
    f = wavy_forcings()
    a = g.run(f, g.with_readings(pre_plant_f_E=0.15))
    b = g.run(f, g.with_readings(pre_plant_f_E=0.30))
    np.testing.assert_allclose(a.series("C"), b.series("C"), rtol=1e-12)
    np.testing.assert_allclose(a.series("F_bg"), b.series("F_bg"), rtol=1e-12)
    old = a.ages >= 350
    np.testing.assert_allclose(b.rco2[old], a.rco2[old] / 2, rtol=1e-10)


def test_fertilisation_exponent_changes_only_young_rco2():
    # GC-R16: f_B is identical; RCO2 differs only once the angiosperm law enters.
    f = wavy_forcings()
    a = g.run(f, g.with_readings(fert=0.4))
    b = g.run(f, g.with_readings(fert=1.0))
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
    # GC-R7: the 340 Ma interior age under both mixing readings.
    assert r[340] == pytest.approx(3.9294, abs=1e-4)
    assert g.rco2(340, 3.54, "blend_inverse") == pytest.approx(5.3383, abs=1e-4)


def test_blag_only_inversion_of_cretaceous_grid():
    # GC-R17: the largest Cretaceous f_B on the printed grid cannot give RCO2 > 100.
    fb = g.TABLE3[120]
    assert fb ** (1 / 0.22) == pytest.approx(36.0, abs=0.05)
    assert g._invert(g.law_blag, fb) == pytest.approx(47.7, abs=0.05)


def test_time_scale_has_23_printed_intervals_plus_quaternary():
    assert len(g.TIME_SCALE_RONOV1976) - 1 == 24


def test_printed_570_isotopes_force_identity_masses():
    # Berner (1990), Table 2 prints dC(570) = 1.5 and dG(570) = -23.5. With both
    # invariants and an exact return to Table 1, C(570) must then be 5000, so
    # those printed values and exact retrieval cannot both hold under forcing.
    C = (-21875.0 - 6250.0 * g.DELTA_G0) / (g.DELTA_C0 - g.DELTA_G0)
    assert C == pytest.approx(5000.0)


def test_default_run_shoots_and_identity_misses():
    f = wavy_forcings()
    shot = g.run(f).states[-1]
    ident = g.run(f, g.with_readings(start="identity")).states[-1]
    assert shot.C == pytest.approx(g.C0, abs=1e-6)
    assert abs(ident.C - g.C0) > 1.0
