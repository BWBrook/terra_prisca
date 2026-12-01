"""COPSE CP-R16: the frozen strontium integration and page manifest, checked before any curve is traced.

Codex's figures in CP-R149 and CP-R150 are the expected values: the present equilibrium 0.709255924, the response
time 2.962 Myr and the 0.51% bound on a start offset after 20 Myr. The page test needs the PDFs in ``local/`` and
Poppler, and skips without them.
"""

import json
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


# Synthetic traces: two readers draw the same known curves with their own pixel noise, in the sealed format.
TRUE_PAGES = {  # page: (value per px, Ma per px, value at y = 1000)
    "geocarb2_p71": (0.002, 0.63, 0.4), "geocarb2_p63": (4.7e-6, 0.63, 0.706), "engebretson_p95": (0.005, 0.15, 0.0),
    "gaffin_p606": (0.004, 0.2, 2.8), "mcarthur_p159": (0.12, 0.6, -5.0), "burke_p517": (2.5e-6, 0.25, 0.706),
    "mcarthur_p156": (3.0e-6, 0.08, 0.7066)}
EXTENTS = {"engebretson_fig5_subduction": (5.0, 180.0), "gaffin_fig4_rate": (0.0, 550.0),
           "mcarthur_fig2a_halfwidth": (0.0, 509.0), "burke_fig1_line": (0.0, 540.0)}
PANEL_SPAN = {"a": (0, 30), "b": (30, 70), "c": (60, 130), "d": (130, 210), "e": (200, 280), "f": (280, 350),
              "g": (350, 430), "h": (430, 510)}


def f_g(t):
    return 1.0 + 0.4 * np.sin(np.asarray(t, float) / 40.0) ** 2


def sw_true(t):
    return up.MCARTHUR_MODERN - 0.0008 * np.sin(np.asarray(t, float) / 60.0) ** 2


def half_width(t):
    t = np.asarray(t, float)
    return 20.0 + 15.0 * np.sin(t / 70.0) ** 2


def truth():
    n = np.arange(570.0, -1.0, -10.0)
    b_burke = up.anchored(n, f_g(n), "d", up.BURKE_MODERN)
    b_mc = up.anchored(n, f_g(n), "d", up.MCARTHUR_MODERN)
    ages = np.arange(550.0, -1.0, -1.0)
    bm = np.interp(ages, b_mc[0][::-1], b_mc[1][::-1])
    u = np.round(up.uplift(bm, sw_true(ages)), 3)
    d = np.round(f_g(ages), 3)
    tab = {"age": np.concatenate([[600.0], ages]), "U": np.concatenate([[u[0]], u]),
           "D": np.concatenate([[d[0]], d])}
    curves = {
        "geocarb2_fig3_fG": lambda t: f_g(t),
        "geocarb2_fig2_bas": lambda t: np.interp(t, b_burke[0][::-1], b_burke[1][::-1]),
        "geocarb2_fig2_sw": lambda t: up.BURKE_MODERN - 0.0006 * np.sin(np.asarray(t, float) / 50.0) ** 2,
        "engebretson_fig5_subduction": lambda t: 2.0 * f_g(t) + 0.4 * np.clip((np.asarray(t) - 150.0) / 15.0, 0, 1),
        "gaffin_fig4_rate": lambda t: 3.0 * (f_g(t) + 0.15 * np.sin(np.asarray(t) / 8.0)
                                             * np.clip((150.0 - np.asarray(t)) / 15.0, 0, 1)),
        "mcarthur_fig1_centre": sw_true,
        "mcarthur_fig1_upper": lambda t: sw_true(t) + half_width(t) * 1e-6,
        "mcarthur_fig1_lower": lambda t: sw_true(t) - half_width(t) * 1e-6,
        "mcarthur_fig2a_halfwidth": lambda t: np.where((np.asarray(t) > 230) & (np.asarray(t) < 290), 60.0,
                                                       half_width(t)),
        "burke_fig1_line": sw_true}
    return tab, curves


def write_reader(root, name, seed, curves, merged_bounds=("e",), burke_end=540.0):
    rng = np.random.default_rng(seed)
    d = root / name
    d.mkdir(parents=True)
    points, cover = [], []

    def put(curve, panel, node, age, value, page):
        vpp, app, v0 = TRUE_PAGES[page]
        x = 100.0 + age / app + rng.normal(0, 0.3)
        y = 1000.0 - (value - v0) / vpp + rng.normal(0, 0.4)
        points.append([curve, panel, node, f"{x:.1f}", f"{y:.1f}", f"{(x - 100.0) * app:.3f}",
                       f"{v0 + (1000.0 - y) * vpp:.9g}", "clear"])

    for curve in ("geocarb2_fig3_fG", "geocarb2_fig2_bas", "geocarb2_fig2_sw"):
        for node in range(570, -1, -10):
            put(curve, "-", node, node, float(curves[curve](float(node))), up.CURVES[curve].page)
        cover += [[curve, "-", 0, 570, "read"], [curve, "-", 570, 600, "undrawn"]]
    for curve, (lo, hi) in EXTENTS.items():
        page = up.CURVES[curve].page
        hi = burke_end if curve == "burke_fig1_line" else hi
        for age in np.arange(lo, hi + 1e-9, TRUE_PAGES[page][1]):
            if curve == "mcarthur_fig2a_halfwidth" and 230 < age < 290:
                continue
            put(curve, "-", "", age, float(curves[curve](age)), page)
    cover += [["engebretson_fig5_subduction", "-", 0, 5, "undrawn"], ["engebretson_fig5_subduction", "-", 5, 180, "read"],
              ["gaffin_fig4_rate", "-", 0, 550, "read"], ["mcarthur_fig2a_halfwidth", "-", 0, 230, "read"],
              ["mcarthur_fig2a_halfwidth", "-", 230, 290, "clipped"], ["mcarthur_fig2a_halfwidth", "-", 290, 509, "read"],
              ["mcarthur_fig2a_halfwidth", "-", 509, 510, "undrawn"], ["burke_fig1_line", "-", 0, burke_end, "read"],
              ["burke_fig1_line", "-", burke_end, 600, "undrawn"]]
    for panel, (lo, hi) in PANEL_SPAN.items():
        for curve in ("mcarthur_fig1_centre", "mcarthur_fig1_upper", "mcarthur_fig1_lower"):
            end = min(hi, 509)
            bound = curve != "mcarthur_fig1_centre"
            if bound and panel in merged_bounds:
                cover.append([curve, panel, lo, hi, "merged"])
                continue
            for age in np.arange(lo, end + 1e-9, 0.08 * (hi - lo) / 30.0):
                put(curve, panel, "", age, float(curves[curve](age)), "mcarthur_p156")
            cover += [[curve, panel, lo, end, "read"]] + ([[curve, panel, end, hi, "undrawn"]] if end < hi else [])
    with open(d / "points.csv", "w") as fh:
        fh.write(",".join(up.POINT_COLUMNS) + "\n" + "".join(",".join(map(str, p)) + "\n" for p in points))
    with open(d / "coverage.csv", "w") as fh:
        fh.write(",".join(up.COVERAGE_COLUMNS) + "\n" + "".join(",".join(map(str, c)) + "\n" for c in cover))
    strokes = {"gaffin_p606": 7, "engebretson_p95": 4, "burke_p517": 3, "mcarthur_p159": 3, "mcarthur_p156": 4}
    (d / "calibration.json").write_text(json.dumps({"pages": {p: {"-": {"stroke_px": w}} for p, w in strokes.items()}}))


@pytest.fixture(scope="module")
def synthetic(tmp_path_factory):
    root = tmp_path_factory.mktemp("cp_r16")
    tab, curves = truth()
    write_reader(root, "claude", 1, curves)
    write_reader(root, "codex", 2, curves)
    return root, tab, {(r["item"], r["quantity"], r["case"]): r for r in up.score(root, tab, fig2=None,
                                                                                    with_bridged=False)}


def test_the_scoring_finds_a_construction_the_traces_were_drawn_from(synthetic):
    _, _, rows = synthetic
    for per in ("Engebretson period", "Gaffin period"):
        assert rows[("Q1", "verdict", per)]["value"] == "identified"
    for per, tname in (("Engebretson period", "f_G"), ("Gaffin period", "f_G"), ("Gaffin period", "table D")):
        assert rows[("Q2", f"verdict, {tname}", per)]["value"] == "identified", (per, tname)
    assert rows[("Q3", "carried to Q4", "U1")]["note"] == "fit"
    assert "(d)" in rows[("Q3", "carried to Q4", "U1")]["value"]
    for per in ("McArthur period", "Burke period"):
        assert rows[("Q4", "verdict", per)]["value"].startswith("consistent"), rows[("Q4", "verdict", per)]
        assert "U2(b), U1(d)" in rows[("Q4", "verdict", per)]["value"]


def test_the_controls_and_exclusions_are_applied(synthetic):
    _, _, rows = synthetic
    assert rows[("Q1", "control grade against the primary's P", "Gaffin period")]["value"] == "departs"
    q4 = [k for k in rows if k[0] == "Q4" and k[1] == "graded ages"]
    burke = rows[("Q4", "graded ages", "Burke period: table U minus f_R, U2(b), U1(d)")]
    assert int(burke["value"]) == 31  # 540-510 Ma: Burke's line ends at 540 in both synthetic readers
    assert int(rows[("Q4", "graded ages", "Burke period: table U minus f_R, U2(a), U1(d)")]["value"]) == 21
    assert int(rows[("Q4", "graded ages", "McArthur period: table U minus f_R, U2(b), U1(d)")]["value"]) == 509
    assert q4
    inverse = rows[("Q4", "inverse: inside McArthur's band / eligible / indeterminate", "U2(b), U1(d), claude")]
    assert inverse["value"].endswith("/ 50")  # panel e's bounds merged, Fig. 2a clipped over 231-280 Ma


def test_a_departing_forcing_is_graded_departs(synthetic):
    root, tab, _ = synthetic
    shifted = dict(tab, D=np.asarray(tab["D"]) + 0.05)
    rows = {(r["item"], r["quantity"], r["case"]): r for r in up.score(root, shifted, fig2=None,
                                                                       with_bridged=False)}
    for per in ("Engebretson period", "Gaffin period"):
        assert rows[("Q1", "verdict", per)]["value"] == "departs"


def test_the_seals_are_checked(synthetic):
    root, tab, _ = synthetic
    with pytest.raises(ValueError):
        up.score(root, tab, fig2=None, seals={"claude": {"points.csv": "0" * 64}}, with_bridged=False)


def rows_of(root, tab, fig2=None, with_bridged=False):
    return {(r["item"], r["quantity"], r["case"]): r for r in up.score(root, tab, fig2=fig2,
                                                                       with_bridged=with_bridged)}


def test_an_unresolved_uplift_verdict_is_attributed(synthetic):
    root, tab, rows = synthetic
    p = max(float(r["value"]) for k, r in rows.items() if k[0] == "Q4" and k[1] == "P"
            and k[2].startswith("McArthur period: table U minus f_R"))
    for k in (3.0, -3.0, 2.6, -2.6, 3.5, -3.5):  # each candidate's own offset moves where the band falls
        out = rows_of(root, dict(tab, U=np.asarray(tab["U"]) + k * p))
        if out[("Q4", "verdict", "McArthur period")]["value"] == "unresolved":
            break
    assert out[("Q4", "verdict", "McArthur period")]["value"] == "unresolved"
    assert out[("Q4", "attribution", "McArthur period")]["value"] in (
        "the McArthur trace", "the baseline", "the references", "none of the four")


def test_a_failed_baseline_leaves_q4_unrun(tmp_path):
    tab, curves = truth()
    wrong = dict(curves, geocarb2_fig2_bas=lambda t: curves["geocarb2_fig2_bas"](t) + 0.0005)
    write_reader(tmp_path, "claude", 1, wrong)
    write_reader(tmp_path, "codex", 2, wrong)
    out = rows_of(tmp_path, tab)
    assert out[("Q3", "carried to Q4", "U1")]["note"] == "the baseline reconstruction failed"
    for per in ("McArthur period", "Burke period"):
        assert out[("Q4", "verdict", per)]["value"] == "not run: the baseline reconstruction failed"


def test_burke_ages_neither_reader_reads_are_unscorable(tmp_path):
    tab, curves = truth()
    write_reader(tmp_path, "claude", 1, curves, burke_end=505.0)
    write_reader(tmp_path, "codex", 2, curves)
    out = rows_of(tmp_path, tab)
    assert out[("Q4", "verdict", "Burke period")]["value"] == "unscorable"
    assert out[("exclusions", "whole Ma", "Q4: older than Burke's oldest age both readers read (unscorable)")][
        "value"] == 45
    assert out[("Q4", "the 509-Ma splice, Burke minus McArthur", "claude")]["value"].startswith("not reported")


def test_the_real_table_and_fig2_paths_run_on_synthetic_traces(synthetic):
    root, _, _ = synthetic
    out = rows_of(root, None, up.FIG2_FORCINGS)
    assert ("Q1", "verdict", "Gaffin period") in out
    assert any(k[2].startswith("Gaffin period: beside: COPSE's Fig. 2 D") for k in out)


def test_the_format_check_passes_a_good_set_and_names_faults(synthetic, tmp_path):
    root, _, _ = synthetic
    assert up.check_format(root / "claude") == []
    bad = tmp_path / "bad"
    bad.mkdir()
    for name in up.SEALED_FILES:
        (bad / name).write_bytes((root / "claude" / name).read_bytes())
    text = (bad / "points.csv").read_text().replace(",clear\n", ",legible\n", 3)
    (bad / "points.csv").write_text(text)
    assert up.check_format(bad) == ["3 points with an unknown flag"]


def test_coverage_may_list_either_bound_first(synthetic, tmp_path):
    root, tab, rows = synthetic
    for name in ("claude", "codex"):
        (tmp_path / name).mkdir()
        for f in up.SEALED_FILES:
            (tmp_path / name / f).write_bytes((root / name / f).read_bytes())
    lines = (tmp_path / "codex" / "coverage.csv").read_text().splitlines()
    flipped = [lines[0]] + [",".join(c[:2] + [c[3], c[2], c[4]]) for c in (x.split(",") for x in lines[1:])]
    (tmp_path / "codex" / "coverage.csv").write_text("\n".join(flipped) + "\n")
    assert up.check_format(tmp_path / "codex") == []
    out = rows_of(tmp_path, tab)
    for key in (("Q1", "verdict", "Gaffin period"), ("Q4", "verdict", "Burke period")):
        assert out[key]["value"] == rows[key]["value"]


def test_the_amendment_bridges_only_narrow_gaps(synthetic, tmp_path):
    root, tab, _ = synthetic
    for name in ("claude", "codex"):
        (tmp_path / name).mkdir()
        for f in up.SEALED_FILES:
            (tmp_path / name / f).write_bytes((root / name / f).read_bytes())
    pts = (tmp_path / "claude" / "points.csv").read_text().splitlines()
    keep = [pts[0]] + [x for x in pts[1:] if not (x.startswith("gaffin_fig4_rate,")
                                                  and 399.7 < float(x.split(",")[5]) < 400.3)]
    (tmp_path / "claude" / "points.csv").write_text("\n".join(keep) + "\n")
    cov = (tmp_path / "claude" / "coverage.csv").read_text().replace(
        "gaffin_fig4_rate,-,0,550,read", "gaffin_fig4_rate,-,0,399.7,read\ngaffin_fig4_rate,-,399.7,400.3,undrawn\n"
        "gaffin_fig4_rate,-,400.3,550,read")
    (tmp_path / "claude" / "coverage.csv").write_text(cov)
    out = rows_of(tmp_path, tab, with_bridged=True)
    case = "Gaffin period: f_G minus Gaffin / 3.0"
    assert int(out[("Q2", "graded ages", case)]["value"]) == 39
    assert int(out[("bridged Q2", "graded ages", case)]["value"]) == 40
    assert up.bridged(((0.0, 10.0), (10.5, 20.0), (25.0, 30.0)), 1.0) == ((0.0, 20.0), (25.0, 30.0))
