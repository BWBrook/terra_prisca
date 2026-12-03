"""COPSE: the extraction of Figs 3 and 5-9 and the frozen score rules, checked without scoring the model."""

import math
from dataclasses import replace

import numpy as np
import pytest

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_fidelity as fid
from terra_prisca.carbon_cycle import copse2004_vector as vec

HAVE_PDF = vec.PDF.exists()


@pytest.fixture(scope="module")
def pages():
    return {p.page: vec.page_paths(p.page) for p in vec.PANELS}


@pytest.mark.skipif(not HAVE_PDF, reason="AJS scan not in local/")
def test_every_curve_matches_its_legend_row(pages):
    # the label of each curve comes from drawing order; its line width, grey, dots and dash length must
    # match the legend row in the same place
    for p in vec.PANELS:
        assert vec.legend_matches(p, pages[p.page], vec.PANELS) == [True] * len(p.curves), p.name
    # Berner & Canfield's curve in Fig. 7A, drawn right to left, must not lend run 2 its first dot
    assert vec.read_figures()[("fig7a", "run 2")][-1, 1] > 8.5


@pytest.mark.skipif(not HAVE_PDF, reason="AJS scan not in local/")
def test_tick_fits_and_stored_points(pages):
    stored = vec.read_figures()
    for p in vec.PANELS:
        cal = p.calibration(pages[p.page])
        assert max(np.abs(cal[k]).max() for k in cal if k.endswith("resid")) < 0.2, p.name
        for label, rows in p.points(pages[p.page]).items():
            np.testing.assert_allclose(stored[(p.name, label)], rows, atol=1e-4)


def test_repeated_baselines_give_the_drawing_precision():
    # CP-R8: Codex found Figs 3A and 3B 0.00153 PAL RMS apart, up to 0.0104 at 344 Ma
    prec = fid.drawing_precision(vec.read_figures())
    assert prec["O2"] == pytest.approx(0.00153, abs=1e-5)
    assert 0.003 < prec["d13C"] < 0.008 and 0.005 < prec["Corg"] < 0.02


def test_fig5_reads_as_codex_read_it():
    # CP-R9: the baseline's minimum and its plotted present, and run 7's trough
    f = vec.read_figures()
    run1, run7 = f[("fig5", "run 1")], f[("fig5", "run 7")]
    assert run1[:, 1].min() == pytest.approx(14.060, abs=1e-3) and run1[-1, 1] == pytest.approx(15.506, abs=1e-3)
    assert run7[:, 1].min() == pytest.approx(13.507, abs=1e-3)


def _synthetic(quantity_key: str, ages, values) -> dict:
    out = {k: np.zeros(551) for k in ("O", "A", "T", "P", "N", "S", "CAL", "locb", "mocb", "d_mccb", "dS")}
    out["age"] = np.arange(550.0, -1.0, -1.0)
    out[quantity_key] = np.interp(out["age"], ages, values)
    out["depleted"] = None
    return out


def test_figure_score_of_the_figure_itself_is_its_interpolation_error():
    rows = vec.read_figures()[("fig3a", "run 1")]
    a, v = fid._series(rows)
    out = _synthetic("O", a, v)
    s = fid.figure_score(out, m.FAITHFUL, "fig3a", "run 1", "O2", rows, 0.0015)
    assert s["rms"] < 0.003 and s["status"] == "within drawing precision"
    out["depleted"] = {"age": 400.0}
    assert fid.figure_score(out, m.FAITHFUL, "fig3a", "run 1", "O2", rows, 0.0015)["n"] < (rows[:, 0] > 400).sum() + 1


def test_r7_mask_and_edge_rules():
    rows = np.array([[350.0, 5.0, 0], [300.0, 5.0, 0], [282.0, 5.0, 0], [100.0, 0.0, 1]])
    out = _synthetic("locb", [0, 550], [5e12, 5e12])
    masked = fid.figure_score(out, m.FAITHFUL, "fig7b", "land", "Corg_land", rows, 0.02, masked=True)
    assert masked["n"] == 2  # 350 and 282 Ma masked; the zero on the bottom edge kept for land burial
    full = fid.figure_score(out, m.FAITHFUL, "fig7b", "land", "Corg_land", rows, 0.02)
    assert full["n"] == 4 and full["status"] == "calibrated on (R7(a))"
    step = fid.figure_score(out, replace(m.FAITHFUL, cpland_ages=m.R7_STEP), "fig7b", "land", "Corg_land", rows, 0.02)
    assert step["n"] == 4 and step["status"] != "calibrated on (R7(a))"
    marine = fid.figure_score(_synthetic("mocb", [0, 550], [5e12, 5e12]), m.FAITHFUL, "fig7b", "marine",
                              "Corg_marine", rows, 0.02)
    assert marine["n"] == 3  # not calibrated on, so unmasked; an edge point is dropped


def test_printed_rules_round_at_the_printed_precision():
    p = next(x for x in fid.PRINTED if x.id == "1.5")  # 1.08 PAL at present
    assert fid.printed_score(_synthetic("O", [0, 550], [1.084, 1.084]), p)["status"] == "agrees"
    miss = fid.printed_score(_synthetic("O", [0, 550], [1.09, 1.09]), p)
    assert miss["status"] == "differs" and miss["distance"] == pytest.approx(0.005)
    r = next(x for x in fid.PRINTED if x.id == "1.6")  # pCO2 ~14 to 18 PAL
    early = lambda lo: _synthetic("A", [0, 443, 444, 550], [3.0, 3.0, lo, 18.4])
    assert fid.printed_score(early(13.6), r)["status"] == "agrees"
    assert fid.printed_score(early(13.4), r)["status"] == "differs"
    stopped = _synthetic("O", [0, 550], [0.01, 0.01])
    stopped["depleted"] = {"age": 545.28}
    three = next(x for x in fid.PRINTED if x.id == "3.1")
    assert fid.printed_score(stopped, three)["status"].startswith("missing")


def test_every_target_has_a_case_and_every_case_a_known_run():
    cases = fid.cases()
    runs = {run for run, _ in cases.values()}
    assert {t[2] for t in fid.FIGURE_TARGETS} | {p.run for p in fid.PRINTED} <= runs
    assert runs <= set(m.RUNS)
    assert all(math.isfinite(p.lo) or math.isfinite(p.hi) for p in fid.PRINTED)


def test_scoring_runs_end_to_end_on_stubbed_runs(monkeypatch, tmp_path):
    # the frozen pipeline must run without error before any real score: every case, both supports,
    # the figure beside the print, a stopped run, and the files written
    def stub(r=m.FAITHFUL, **kw):
        age = np.arange(600.0, -1.0, -1.0)
        out = {k: np.ones_like(age) for k in fid.MODEL_FIELDS} | {"age": age, "depleted": None}
        out["T"] = out["T"] * 288.15
        out["locb"] = out["mocb"] = out["locb"] * 4.5e12
        if not r.oxidw_o2:
            keep = age >= 546
            out = {k: v[keep] for k, v in out.items() if k != "depleted"} | {
                "depleted": {"age": 545.28, "reservoir": "O", "state": {}}}
        return out
    monkeypatch.setattr(fid.m, "run", stub)
    fig_rows, printed_rows, residuals = fid.score()
    fid.write(fig_rows, printed_rows, residuals, tmp_path)
    assert {r["support"] for r in fig_rows if (r["panel"], r["curve"]) in fid.CALIBRATED} == {"masked", "full"}
    assert any(r["status"] == "calibrated on (R7(a))" for r in fig_rows)
    assert all(r["status"].startswith("missing") for r in printed_rows if r["check"] == "3.1")
    assert sum("figure_status" in r for r in printed_rows if r["case"] == "run 1") == 11  # all but CO2
    assert (tmp_path / "figure_scores.csv").exists() and (tmp_path / "run1_residuals.csv").exists()
