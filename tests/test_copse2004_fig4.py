"""COPSE Fig. 4: the raster trace and the frozen comparison rules, checked without scoring the model."""

import json

import numpy as np
import pytest

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_fidelity as fid
from terra_prisca.carbon_cycle import copse2004_fig4 as f4
from terra_prisca.carbon_cycle import copse2004_raster as ras
from terra_prisca.carbon_cycle import copse2004_vector as vec

HAVE_PDF = vec.PDF.exists()
BLIND = ras.OUT / "codex_copse2004_fig4.json"


@pytest.mark.skipif(not HAVE_PDF, reason="AJS scan not in local/")
def test_trace_regenerates_from_the_pdf():
    rows, cal = ras.trace()
    stored = ras.read()
    assert len(rows) == len(stored)
    for a, b in zip(rows, stored):
        assert (a["curve"], a["status"], a["steep"]) == (b["curve"], b["status"], b["steep"])
        assert abs(a["age_Ma"] - b["age_Ma"]) < 1e-4 and abs(a["ppmv"] - b["ppmv"]) < 0.01
    assert max(abs(t["resid_px"]) for t in cal["x_ticks"] + cal["y_ticks"]) < 0.5
    f = cal["frame"]  # the left frame is the model's 550 Ma, the right one the present
    assert abs(cal["age"][0] + cal["age"][1] * f["left"] - 550) < 0.5
    assert abs(cal["age"][0] + cal["age"][1] * f["right"]) < 0.5


def test_precision_is_half_a_point_of_the_axis():
    cal = json.loads(ras.FIG4_JSON.read_text())
    assert f4.PRECISION == pytest.approx(0.5 * abs(cal["ppmv"][1]) * 300 / 72, rel=2e-3)


def test_blind_trace_agrees_within_the_precision():
    # Codex's blind trace, read every 5 Ma, against this trace's clean, non-steep points within 0.25 Myr
    items = json.loads(BLIND.read_text())["items"]
    t = f4.targets()
    for curve in ("run 1", "run 7", "run 9"):
        pts = t[(curve, "primary")]
        d = []
        for it in items:
            if it["curve"] == curve and it["ppmv"] is not None:
                j = np.argmin(np.abs(pts[:, 0] - it["age_Ma"]))
                if abs(pts[j, 0] - it["age_Ma"]) <= 0.25:
                    d.append(pts[j, 1] - it["ppmv"])
        d = np.array(d)
        assert len(d) >= 10 and np.sqrt(np.mean(d ** 2)) < 0.5 * f4.PRECISION, curve


def test_dashes_are_assigned_by_side_and_mostly_match_the_legend():
    cal = json.loads(ras.FIG4_JSON.read_text())
    off = [d for d in cal["dashes"] if abs(d["length_px"] - d["legend_px"]) > 8]
    assert {d["run"] for d in cal["dashes"]} == {"run 7", "run 9"}
    assert [(d["run"], d["age_Ma"]) for d in off] == [("run 7", 322.06)]  # 37.8 px, below run 1


def test_tied_extrema_are_spans_and_gaps_make_support_incomplete():
    p = next(x for x in fid.PRINTED if x.id == "1.8")  # minimum at ~300 Ma, [250, 350)
    ages = np.arange(360.0, 240.0, -0.5)
    vals = np.where((ages <= 362) & (ages >= 340), 840.0, 1000.0)  # flat trough from 360 to 340 Ma
    s = f4.statistic(ages, vals, p)
    assert (s["hi"], s["lo"]) == (360.0, 340.0) and f4.verdict(s, p) == "agrees"
    assert f4.coverage(ages, fid.PERMO_CARBONIFEROUS)[0]
    holed = ages[(ages > 320) | (ages < 300)]
    assert not f4.coverage(holed, fid.PERMO_CARBONIFEROUS)[0]
    strict = fid.Printed("x", "1", "CO2", "min", (300.0, 0.0), 3.0, np.inf, "> 3", 0)
    assert f4.verdict({"lo": 3.0, "hi": 3.0}, strict) == "differs"


def test_scoring_runs_end_to_end_on_stubbed_runs(monkeypatch, tmp_path):
    # the frozen pipeline must run before any real score: every case, both supports, the figure's printed
    # statistics beside the model's, and the files written
    def stub(r=m.FAITHFUL, **kw):
        age = np.arange(600.0, -1.0, -1.0)
        return {"age": age, "A": np.full_like(age, 3.0), "depleted": None}

    monkeypatch.setattr(f4.m, "run", stub)
    curve_rows, printed = f4.score()
    f4.write(curve_rows, printed, tmp_path)
    assert {r["case"] for r in curve_rows} == set(f4.cases()) and len(f4.cases()) == 25
    assert {(r["curve"], r["support"]) for r in curve_rows} == {
        (c, s) for c in ("run 1", "run 7", "run 9") for s in ("primary", "steep")}
    assert sum(r["case"] == "figure" for r in printed) == 6
    assert all("model_same_ages" in r for r in printed if r["case"] == "run 1 R1(b)" and r["check"] != "drop")
    assert (tmp_path / "fig4_scores.csv").exists() and (tmp_path / "fig4_printed.csv").exists()
