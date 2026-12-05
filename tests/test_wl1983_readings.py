"""Readings, nulls and identified-curve scores for Watson & Lovelock (1983).

The verdict tests read the committed scores, so they run without the scan; the
scan test regenerates the traces and needs local/sources/watson_lovelock_1983.pdf.
"""

import csv
import shutil
from pathlib import Path

import numpy as np
import pytest

from terra_prisca.daisyworld import readings_1983 as R
from terra_prisca.daisyworld.wl1983 import EXPERIMENTS, lifeless_temperature

SCORES = Path("models/daisyworld/fidelity/wl1983_readings.csv")
PDF = Path("local/sources/watson_lovelock_1983.pdf")


@pytest.fixture(scope="module")
def scores():
    with SCORES.open() as fh:
        rows = list(csv.DictReader(fh))
    return {(r["panel"], r["curve"], r["reading"]): r for r in rows}


def test_lifeless_null_has_no_daisies_and_the_bare_planet_temperature():
    up, down = R.lifeless("fig1d_both")
    assert not up["a_w"].any() and not up["a_b"].any()
    np.testing.assert_allclose(up["t_e"], lifeless_temperature(up["lum"], EXPERIMENTS["fig1d_both"]))
    np.testing.assert_allclose(down["lum"], up["lum"][::-1])


def test_no_contrast_daisies_leave_the_temperature_unregulated():
    up, _ = R.no_contrast("fig1d_both")
    np.testing.assert_allclose(up["t_e"], lifeless_temperature(up["lum"], EXPERIMENTS["fig1d_both"]), atol=1e-9)


def test_cloud_local_reading_uses_the_cloud_albedo_in_both_places():
    # With albedo 0.8 locally as well, the black stands behave as very white daisies
    # and establish only under a brighter Sun.
    up, _ = R.cloud_local()
    faithful, _ = R.faithful("fig2_cloud")
    assert up["lum"][up["a_b"] > 0].min() > faithful["lum"][faithful["a_b"] > 0].min() + 0.1


def test_long_fixed_time_steps_reach_the_equilibrium():
    up, _ = R.fixed_time("fig1b_black", 2000.0)
    eq, _ = R.faithful("fig1b_black")
    on = np.isin(np.round(eq["lum"], 6), up["lum"])
    np.testing.assert_allclose(up["a_b"], eq["a_b"][on], atol=2e-3)


def test_slow_neutral_ramp_matches_the_scalar_solution():
    # Neutral daisies obey a scalar logistic equation with the bare planet's temperature.
    # With u = 1/a, du/dt = -(beta - gamma) u + beta, solved here by quadrature. A
    # population that falls far below the solver's tolerance must still recover (DWP-1).
    from scipy.integrate import cumulative_trapezoid

    from terra_prisca.daisyworld.wl1983 import growth_rate

    p, rate = EXPERIMENTS["fig1a_neutral"], 0.001
    up, _ = R.ramp("fig1a_neutral", rate)
    t = np.linspace(0.0, (1.3 - R.SWEEP_START) / rate, 400001)
    lum = R.SWEEP_START + rate * t
    beta = growth_rate(lifeless_temperature(lum, p), p)
    g = cumulative_trapezoid(beta - p.death_rate, t, initial=0.0)
    u = np.exp(-g) * (1 / p.seed + cumulative_trapezoid(beta * np.exp(g), t, initial=0.0))
    on = up["lum"] <= 1.3
    np.testing.assert_allclose(up["a_b"][on], np.interp(up["lum"][on], lum, 1 / u), atol=2e-5)
    assert up["a_b"].max() > 0.69


def test_the_seed_floor_removes_the_cold_interval_delay():
    # Without the floor a seed planted at L = 0.6 decays through the cold interval and regains
    # the seed abundance only when its accumulated per-capita growth offsets the earlier loss,
    # a balance from which the ramp rate nearly cancels while it is rare, so even a slow ramp
    # establishes black late; held at the 0.01 seed it establishes near the equilibrium's 0.713
    # (reviews #4437 and #4448 on board thread 203).
    first = {}
    for floor in (False, True):
        up, _ = R.ramp("fig1b_black", 0.001, floor=floor)
        first[floor] = float(up["lum"][np.argmax(up["a_b"] > 0.05)])
        if floor:
            assert up["a_b"].min() >= R.EXPERIMENTS["fig1b_black"].seed - 1e-12
    assert first[False] > 0.80 and first[True] < 0.74


def test_ramp_is_monotone_in_luminosity():
    up, down = R.ramp("fig1b_black", 0.005)
    assert np.all(np.diff(up["lum"]) > 0) and np.all(np.diff(down["lum"]) < 0)
    assert np.all(up["a_b"] >= 0)


def test_every_curve_that_carries_regulation_rejects_the_nulls(scores):
    regulated = [("fig1b_black", "area black"), ("fig1c_white", "area white"),
                 ("fig1c_white", "temperature, lower"), ("fig1d_both", "area black"),
                 ("fig1d_both", "area white"), ("fig1d_both", "temperature"),
                 ("fig2_cloud", "area black"), ("fig2_cloud", "temperature")]
    for panel, curve in regulated:
        ok = float(scores[(panel, curve, "faithful")]["median_abs"])
        for null in ("null: lifeless", "null: no albedo contrast"):
            assert float(scores[(panel, curve, null)]["median_abs"]) > 18 * ok, (panel, curve, null)
        rmse = float(scores[(panel, curve, "faithful")]["rmse"])
        for null in ("null: shifted +0.05", "null: shifted -0.05"):
            assert float(scores[(panel, curve, null)]["rmse"]) > 2.5 * rmse or panel == "fig2_cloud", (panel, curve, null)


def test_no_contrast_daisies_occupy_part_of_the_range():
    up, _ = R.no_contrast("fig1d_both")
    total = up["a_w"] + up["a_b"]
    assert total.max() > 0.5 and (total == 0).any()


def test_a_shift_ties_on_flat_regulated_temperature(scores):
    # The regulated temperature of Fig. 1d is nearly flat, so a shift in L moves it
    # little: on the median the +0.05 shift beats the faithful reading, which wins on
    # RMSE mostly through the transitions (review DWP-6).
    key = ("fig1d_both", "temperature")
    assert float(scores[(*key, "null: shifted +0.05")]["median_abs"]) < float(scores[(*key, "faithful")]["median_abs"])
    assert float(scores[(*key, "null: shifted +0.05")]["rmse"]) > 5 * float(scores[(*key, "faithful")]["rmse"])


def test_lifeless_branches_and_the_lifeless_null(scores):
    # Fig. 1a's temperature is the bare planet's, so the lifeless null ties exactly.
    key = ("fig1a_neutral", "temperature")
    for col in ("median_abs", "rmse"):
        assert float(scores[(*key, "faithful")][col]) == pytest.approx(float(scores[(*key, "null: lifeless")][col]), abs=1e-3)
    # Fig. 1c's upper branch is lifeless where both are, so the medians agree, but the
    # printed branch stays lifeless down to 1.188 while the model's white daisies return
    # at 1.225, and on RMSE the lifeless null wins (review DWP-5).
    key = ("fig1c_white", "temperature, upper")
    assert abs(float(scores[(*key, "faithful")]["median_abs"]) - float(scores[(*key, "null: lifeless")]["median_abs"])) < 0.05
    assert float(scores[(*key, "null: lifeless")]["rmse"]) < float(scores[(*key, "faithful")]["rmse"]) / 5


def test_fig2_rejects_both_alternative_cloud_readings(scores):
    for curve in ("area black", "temperature"):
        ok = float(scores[("fig2_cloud", curve, "faithful")]["median_abs"])
        for alt in ("reading: no cloud", "reading: cloud in local temperature"):
            assert float(scores[("fig2_cloud", curve, alt)]["median_abs"]) > 20 * ok


def test_no_1a_hypothesis_fits_1a_while_keeping_1b(scores):
    hyps = {k[2] for k in scores if k[2].startswith("1a hypothesis")}
    best = min(float(scores[("fig1a_neutral", "area", h)]["rmse"]) for h in hyps)
    assert best < 10
    for h in hyps:
        if float(scores[("fig1a_neutral", "area", h)]["rmse"]) < 20:
            assert float(scores[("fig1b_black", "area black", h)]["rmse"]) > 25


@pytest.mark.skipif(not PDF.exists() or shutil.which("pdftoppm") is None,
                    reason="needs the scan in local/sources/ and Poppler")
def test_traces_keep_their_identity_where_curves_cross(tmp_path):
    # Black falls and white rises through their crossing near L = 0.95. If either trace
    # switched curves there, black would lie above white on the far side. Values read
    # off the traces at L = 0.88 and 1.04 (review DWP-3).
    import subprocess

    import matplotlib.image as mpimg

    from terra_prisca.daisyworld.fidelity_1983 import INK, PANELS, calibrate, scan_jumps, trace_panel

    subprocess.run(["pdftoppm", "-r", "300", "-f", "4", "-l", "4", "-png", str(PDF), f"{tmp_path}/p"], check=True)
    img = mpimg.imread(next(tmp_path.glob("p-*4.png")))
    ink = img[..., :3].mean(axis=2) < INK
    cal = calibrate(ink, PANELS["fig1d_both"])
    traces = {t["curve"]: t for t in trace_panel(ink, "fig1d_both", cal, scan_jumps(ink, PANELS["fig1d_both"], cal))}
    black, white = traces["area black"], traces["area white"]

    def at(tr, lum):
        return float(np.interp(lum, tr["lum"], tr["value"]))

    assert at(black, 0.88) == pytest.approx(42.7, abs=1.0) and at(white, 0.88) == pytest.approx(25.1, abs=1.0)
    assert at(black, 1.04) == pytest.approx(23.7, abs=1.0) and at(white, 1.04) == pytest.approx(44.0, abs=1.0)
    for tr, sign in ((black, -1), (white, 1)):
        span = (tr["lum"] > 0.85) & (tr["lum"] < 1.10)
        assert sign * np.polyfit(tr["lum"][span], tr["value"][span], 1)[0] > 50
        assert np.max(np.abs(np.diff(tr["value"][span]))) < 2.0


SHARED = Path("models/daisyworld/fidelity/wl1983_common_support.csv")
REGULATED = [("fig1b_black", "area black"), ("fig1c_white", "area white"), ("fig1c_white", "temperature, lower"),
             ("fig1d_both", "area black"), ("fig1d_both", "area white"), ("fig1d_both", "temperature"),
             ("fig2_cloud", "area black"), ("fig2_cloud", "temperature")]
BEST = {"fixed time": "1a hypothesis: fixed time 1", "loose": "1a hypothesis: loose 0.01",
        "ramp": "1a hypothesis: ramp 0.005347", "floored ramp": "1a hypothesis: floored ramp 0.012365"}


@pytest.fixture(scope="module")
def shared():
    with SHARED.open() as fh:
        rows = list(csv.DictReader(fh))
    return {(r["panel"], r["curve"], r["comparison"], r["reading"]): r for r in rows}


def test_the_regulated_curves_reject_the_nulls_on_shared_columns(shared):
    for panel, curve in REGULATED:
        ok = float(shared[(panel, curve, "controls", "faithful")]["median_abs"])
        for null in ("null: lifeless", "null: no albedo contrast"):
            assert float(shared[(panel, curve, "controls", null)]["median_abs"]) > 18 * ok, (panel, curve, null)


def test_fig2_rmse_order_is_set_by_the_transition_columns(shared):
    # Fig. 2's printed temperature continues after the collapse as a hot branch (review
    # #4405). On the regulated segment the +0.05 shift has the lower RMSE and over both
    # segments the faithful reading does; each order rests on the few columns between the
    # printed collapse and a reading's own. Away from them, and on the median throughout,
    # the faithful reading is closer.
    def g(curve, reading, col):
        return float(shared[("fig2_cloud", curve, "controls", reading)][col])

    f, s = "faithful", "null: shifted +0.05"
    assert g("temperature", s, "rmse") < g("temperature", f, "rmse")
    # The area trace ends where the collapse's stroke begins (review #4436), and there the
    # faithful reading has the lower RMSE as well.
    assert g("area black", f, "rmse") < g("area black", s, "rmse")
    assert g("temperature, both segments", f, "rmse") < g("temperature, both segments", s, "rmse")
    for curve in ("temperature", "temperature, after collapse", "temperature, both segments"):
        assert g(curve, f, "rmse_away") < g(curve, s, "rmse_away"), curve
        assert g(curve, f, "median_abs") < g(curve, s, "median_abs"), curve


def test_after_a_collapse_the_faithful_reading_is_the_lifeless_curve(shared):
    for panel in ("fig1c_white", "fig1d_both", "fig2_cloud"):
        key = (panel, "temperature, after collapse", "controls")
        assert shared[(*key, "faithful")]["rmse"] == shared[(*key, "null: lifeless")]["rmse"]
        assert float(shared[(*key, "null: shifted +0.05")]["median_abs"]) > 2 * float(shared[(*key, "faithful")]["median_abs"])


def test_fig1a_hypotheses_ranked_on_shared_columns(scores, shared):
    # Each family's best setting is the same on its own columns and on the columns the whole
    # family keeps. On the columns all five keep, fixed time edges the loose criterion,
    # which drops six columns inside its jump on its own columns (review #4406); the floored
    # ramp, added after review #4437, is closest.
    for family, best in BEST.items():
        on_shared = {k[3]: float(v["rmse"]) for k, v in shared.items()
                     if k[:3] == ("fig1a_neutral", "area", f"1a family: {family}")}
        on_own = {n: float(scores[("fig1a_neutral", "area", n)]["rmse"]) for n in on_shared}
        assert min(on_shared, key=on_shared.get) == best == min(on_own, key=on_own.get)
    group = "1a: faithful and the best of each family"
    rows = {k[3]: v for k, v in shared.items() if k[:3] == ("fig1a_neutral", "area", group)}
    for col in ("rmse", "rmse_area_above_10"):
        order = [BEST["floored ramp"], BEST["ramp"], BEST["fixed time"], BEST["loose"], "faithful"]
        assert sorted(rows, key=lambda n: float(rows[n][col])) == order
    on_1b = {k[3]: float(v["rmse"]) for k, v in shared.items() if k[:3] == ("fig1b_black", "area black", group)}
    assert on_1b["faithful"] < 1 and all(on_1b[n] > 25 for n in BEST.values())
