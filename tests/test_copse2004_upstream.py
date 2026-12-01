"""COPSE CP-R16: the frozen strontium integration and page manifest, and the scorer, tested on synthetic traces only.

Codex's figures in CP-R149 and CP-R150 are the expected values for eq. 14: the present equilibrium 0.709255924, the
response time 2.962 Myr and the 0.51% bound on a start offset after 20 Myr. The page test needs the PDFs in
``local/`` and Poppler, and skips without them. The scorer's tests carry the review item they answer (CP-R159 to
R176); several rebuild Codex's invented counterexamples from thread 201.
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


# Synthetic traces. Two readers draw the same known curves, each through its own documented pixel mapping, in the
# sealed format. Claude's files use Claude's three mapping forms; Codex's use the rational form Codex declared in
# CP-R161, with a denominator that varies across the page. Every mapping is sheared.
PAGE_SCALE = {  # page: (Ma per px, value per px, value at y = 1000, x at the oldest-or-youngest age)
    "geocarb2_p71": (0.63, 0.002, 0.4, 100.0), "geocarb2_p63": (0.63, 4.7e-6, 0.706, 100.0),
    "engebretson_p95": (0.15, 0.005, 0.0, 100.0), "gaffin_p606": (0.2, 0.004, 2.8, 100.0),
    "mcarthur_p159": (0.6, 0.12, -5.0, 50.0), "burke_p517": (0.25, 2.5e-6, 0.7075, 100.0),
    "mcarthur_p156": (None, 3.0e-6, 0.7066, 100.0)}
SHEAR = (-0.004, 0.003)  # (d age/d y) / (d age/d x), and (d value/d x) / |d value/d y|
DENOMINATORS = {"age": (3e-6, -2e-6), "value": (-1e-6, 4e-6)}  # Codex's, per px in x and y
STROKES = {"gaffin_p606": 7.0, "engebretson_p95": 4.0, "burke_p517": 3.0, "mcarthur_p159": 3.0, "mcarthur_p156": 4.0}
EXTENTS = {"engebretson_fig5_subduction": (5.0, 180.0), "gaffin_fig4_rate": (0.0, 550.0),
           "mcarthur_fig2a_halfwidth": (0.0, 509.0), "burke_fig1_line": (0.0, 540.0)}
PANEL_SPAN = {"a": (0, 30), "b": (30, 70), "c": (60, 130), "d": (130, 210), "e": (200, 280), "f": (280, 350),
              "g": (350, 430), "h": (430, 510)}


def true_map(page: str, lo: float = 0.0, hi: float = 30.0) -> tuple:
    app, vpp, v0, x0 = PAGE_SCALE[page]
    app = (hi - lo) / 375.0 if app is None else app  # each McArthur panel is 375 px wide
    ax, ay, vy = app, SHEAR[0] * app, -vpp
    vx = SHEAR[1] * vpp
    return (lo - x0 * ax - 1000.0 * ay, ax, ay), (v0 - x0 * vx - 1000.0 * vy, vx, vy), x0


def reader_map(schema: str, page: str, lo: float = 0.0, hi: float = 30.0) -> up.PixelMap:
    age, val, x0 = true_map(page, lo, hi)
    if schema == "claude":
        return up.PixelMap(age, up.UNIT, val, up.UNIT)

    def den(e):
        return (1.0 - x0 * e[0] - 1000.0 * e[1], *e)

    return up.PixelMap(age, den(DENOMINATORS["age"]), val, den(DENOMINATORS["value"]), "rational")


def pixels(pm: up.PixelMap, ages, values) -> np.ndarray:
    """Invert a mapping: the pixel centres whose ages and values are given."""
    a, v = np.atleast_1d(np.asarray(ages, float)), np.atleast_1d(np.asarray(values, float))
    m = np.empty((a.size, 2, 2))
    m[:, 0] = np.column_stack([a * pm.age_den[1] - pm.age_num[1], a * pm.age_den[2] - pm.age_num[2]])
    m[:, 1] = np.column_stack([v * pm.val_den[1] - pm.val_num[1], v * pm.val_den[2] - pm.val_num[2]])
    rhs = np.column_stack([pm.age_num[0] - a * pm.age_den[0], pm.val_num[0] - v * pm.val_den[0]])
    return np.linalg.solve(m, rhs[..., None])[..., 0]


def entry(schema: str, page: str, pm: up.PixelMap, strokes: dict) -> dict:
    """One page's (or panel's) calibration entry, in Claude's forms or the one Codex declared."""
    sha = up.PAGES[page].pixels_sha256
    if schema == "codex":
        return {"mapping": {"age_Ma": {"numerator": list(pm.age_num), "denominator": list(pm.age_den)},
                            "value": {"numerator": list(pm.val_num), "denominator": list(pm.val_den)}},
                "median_stroke_width_px_by_curve": strokes,
                "median_stroke_width_px": max(strokes.values(), default=2.0),
                "decoded_pixel_sha256": sha, "pdf_sha256": up.PAGES[page].pdf_sha256}
    (a0, ax, ay), (v0, vx, vy) = pm.age_num, pm.val_num
    if page.startswith("geocarb2"):
        b, d, sh, sv, xr, yr = vy, ax, -vx / vy, -ay / ax, 100.0, 1000.0
        a, c = v0 - b * sh * xr, a0 - d * sv * yr
        levels = np.linspace(v0 - 400 * vy, v0 + 400 * vy, 5)
        return {"value_per_px": b, "age_per_px": d, "shear_h": sh, "shear_v": sv, "x_ref": xr, "y_ref": yr,
                "y_ticks": [{"label": float(v), "px": float((v - a) / b)} for v in levels],
                "x_ticks": [{"label": float(t), "px": float((t - c) / d)} for t in range(0, 601, 100)],
                "pixels_sha256_checked": sha}
    if page in ("engebretson_p95", "gaffin_p606", "burke_p517"):
        return {"mapping": {"q": -ay / ax, "s": -vx / vy, "a0": a0, "a1": ax, "b0": v0, "b1": vy},
                "median_stroke_width_px": STROKES[page], "decoded_pixels_sha256_verified": sha}
    return {"mapping": {"age": [a0, ax, ay], "value": [v0, vx, vy]}, "stroke_width_px_median": strokes,
            "decoded_pixel_sha256": sha}


def f_g(t):
    return 1.0 + 0.4 * np.sin(np.asarray(t, float) / 40.0) ** 2


def sw_true(t):
    return up.MCARTHUR_MODERN - 0.0008 * np.sin(np.asarray(t, float) / 60.0) ** 2


def half_width(t):
    return 20.0 + 15.0 * np.sin(np.asarray(t, float) / 70.0) ** 2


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
        "geocarb2_fig3_fG": f_g,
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


def write_reader(root, name, seed, curves, schema=None, merged_bounds=("e",), burke_end=540.0, wrapper=True):
    """A reader's three files: markers with pixel noise in both directions, lines one point per pixel column with
    noise across the stroke, each recorded through the reader's own mapping."""
    schema = schema or name
    rng = np.random.default_rng(seed)
    d = root / name
    d.mkdir(parents=True)
    points, cover, cal = [], [], {}

    def put(curve, panel, ages, values, nodes=None, span=(0.0, 30.0)):
        page = up.CURVES[curve].page
        pm = reader_map(schema, page, *span) if page == "mcarthur_p156" else reader_map(schema, page)
        xy = pixels(pm, ages, values)
        xy += rng.normal(0.0, 0.3, xy.shape) * ([1.0, 1.33] if nodes is not None else [0.0, 1.33])
        a, v = pm(xy[:, 0], xy[:, 1])
        for k in range(len(xy)):
            points.append([curve, panel, "" if nodes is None else int(nodes[k]), f"{xy[k, 0]:.4f}", f"{xy[k, 1]:.4f}",
                           f"{a[k]:.6f}", f"{v[k]:.10g}", "clear"])
        strokes = {} if up.CURVES[curve].kind == "markers" else {curve: STROKES[page]}
        if page == "mcarthur_p156" and schema == "claude" and panel == "a":
            strokes = {curve: None}  # as in a real panel whose strokes were not measured: the 2-px base applies
        here = cal.setdefault(page, {}).setdefault(panel, entry(schema, page, pm, {}))
        for key in ("median_stroke_width_px_by_curve", "stroke_width_px_median"):
            if key in here:
                here[key] |= strokes

    for curve in ("geocarb2_fig3_fG", "geocarb2_fig2_bas", "geocarb2_fig2_sw"):
        n = np.arange(570.0, -1.0, -10.0)
        put(curve, "-", n, curves[curve](n), nodes=n)
        cover += [[curve, "-", 0, 570, "read"], [curve, "-", 570, 600, "undrawn"]]
    for curve, (lo, hi) in EXTENTS.items():
        page = up.CURVES[curve].page
        hi = burke_end if curve == "burke_fig1_line" else hi
        ages = np.arange(lo, hi + 1e-9, PAGE_SCALE[page][0])
        if curve == "mcarthur_fig2a_halfwidth":
            ages = ages[(ages <= 230) | (ages >= 290)]
        put(curve, "-", ages, curves[curve](ages))
    cover += [["engebretson_fig5_subduction", "-", 0, 5, "undrawn"],
              ["engebretson_fig5_subduction", "-", 5, 180, "read"], ["gaffin_fig4_rate", "-", 0, 550, "read"],
              ["mcarthur_fig2a_halfwidth", "-", 0, 230, "read"], ["mcarthur_fig2a_halfwidth", "-", 230, 290, "clipped"],
              ["mcarthur_fig2a_halfwidth", "-", 290, 509, "read"],
              ["mcarthur_fig2a_halfwidth", "-", 509, 510, "undrawn"],
              ["burke_fig1_line", "-", 0, burke_end, "read"], ["burke_fig1_line", "-", burke_end, 600, "undrawn"]]
    for panel, (lo, hi) in PANEL_SPAN.items():
        end = min(hi, 509)
        for curve in ("mcarthur_fig1_centre", "mcarthur_fig1_upper", "mcarthur_fig1_lower"):
            if curve != "mcarthur_fig1_centre" and panel in merged_bounds:
                cover.append([curve, panel, lo, hi, "merged"])
                continue
            ages = np.arange(lo, end + 1e-9, (hi - lo) / 375.0)
            put(curve, panel, ages, curves[curve](ages), span=(lo, hi))
            cover += [[curve, panel, lo, end, "read"]] + ([[curve, panel, end, hi, "undrawn"]] if end < hi else [])
    if schema == "claude":  # Claude's line pages carry no panel level
        for page in ("engebretson_p95", "gaffin_p606", "burke_p517"):
            cal[page] = cal[page]["-"]
    body = {"reader": name, "pages": cal} if wrapper else cal
    with open(d / "points.csv", "w") as fh:
        fh.write(",".join(up.POINT_COLUMNS) + "\n" + "".join(",".join(map(str, p)) + "\n" for p in points))
    with open(d / "coverage.csv", "w") as fh:
        fh.write(",".join(up.COVERAGE_COLUMNS) + "\n" + "".join(",".join(map(str, c)) + "\n" for c in cover))
    (d / "calibration.json").write_text(json.dumps(body))


def keyed(rows):
    return {(r["item"], r["quantity"], r["case"]): r for r in rows}


def rows_of(root, tab, fig2=None):
    return keyed(up.score_synthetic(root, tab, fig2))


def copy_readers(src, dst):
    for name in up.READERS:
        (dst / name).mkdir(parents=True)
        for f in up.SEALED_FILES:
            (dst / name / f).write_bytes((src / name / f).read_bytes())


@pytest.fixture(scope="module")
def synthetic(tmp_path_factory):
    root = tmp_path_factory.mktemp("cp_r16")
    tab, curves = truth()
    write_reader(root, "claude", 1, curves)
    write_reader(root, "codex", 2, curves)
    return root, tab, rows_of(root, tab)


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
    burke = "Burke period: table U minus f_R, U2(b), U1(d)"
    assert int(rows[("Q4", "graded ages", burke)]["value"]) == 30  # 539-510: the line ends on its bound at 540 Ma,
    assert rows[("Q4", "ages lost to a pixel movement", burke)]["note"].endswith("; 540")  # which a movement loses
    assert int(rows[("Q4", "graded ages", "Burke period: table U minus f_R, U2(a), U1(d)")]["value"]) == 21
    mcarthur = "McArthur period: table U minus f_R, U2(b), U1(d)"
    assert int(rows[("Q4", "graded ages", mcarthur)]["value"]) == 501  # each panel's trace ends on its bound at
    assert rows[("Q4", "ages lost to a pixel movement", mcarthur)]["value"] == 8  # the panel's oldest owned age
    inverse = rows[("Q4", "inverse: inside McArthur's band / eligible / indeterminate / unsupported",
                    "U2(b), U1(d), claude")]["value"].split(" / ")
    assert inverse[2:] == ["50", "0"]  # panel e's bounds merged and Fig. 2a clipped over 231-280 Ma
    assert sum(map(int, inverse[1:])) == 509
    assert rows[("Q4", "Burke: oldest age both readers read", "Burke period")]["value"] == "540"
    assert rows[("exclusions", "whole Ma", "Q4: Burke's older blank tail (unscorable)")]["value"] == 10


def test_a_departing_forcing_is_graded_departs(synthetic):
    root, tab, _ = synthetic
    rows = rows_of(root, dict(tab, D=np.asarray(tab["D"]) + 0.05))
    for per in ("Engebretson period", "Gaffin period"):
        assert rows[("Q1", "verdict", per)]["value"] == "departs"


def test_both_readers_schemas_pass_the_format_check(synthetic, tmp_path):  # CP-R161, R172
    root, _, _ = synthetic
    for name, form in (("claude", "affine"), ("codex", "rational")):
        problems, described = up.check_format(root / name)
        assert problems == [], problems
        assert any(line.startswith("gaffin_fig4_rate -: " + form) for line in described)
    assert any("mcarthur_fig1_centre a: affine in (1, x, y); stroke none stated: the 2-px base" in line
               for line in up.check_format(root / "claude")[1])
    write_reader(tmp_path, "codex", 2, truth()[1], wrapper=False)  # pages at the top level
    assert up.check_format(tmp_path / "codex")[0] == []
    assert up.main(["check", str(root / "codex")]) == 0


def test_the_format_check_fails_what_the_scorer_cannot_use(synthetic, tmp_path):  # CP-R172
    root, _, _ = synthetic
    assert up.main(["check", str(tmp_path / "missing")]) == 1
    hollow = tmp_path / "hollow"
    hollow.mkdir()
    (hollow / "points.csv").write_text(",".join(up.POINT_COLUMNS) + "\n")
    (hollow / "coverage.csv").write_text(",".join(up.COVERAGE_COLUMNS) + "\n" + "".join(
        f"{c},{p},0,600,read\n" for c in up.CURVES for p in (up.MCARTHUR_PANELS if c.startswith("mcarthur_fig1")
                                                             else ("-",))))
    (hollow / "calibration.json").write_text("{}")
    assert any("read coverage but no points" in p for p in up.check_format(hollow)[0])
    assert up.main(["check", str(hollow)]) == 1

    def variant(name, change):
        d = tmp_path / name
        d.mkdir()
        for f in up.SEALED_FILES:
            (d / f).write_bytes((root / "claude" / f).read_bytes())
        change(d)
        return up.check_format(d)[0]

    def rehash(d):
        (d / "calibration.json").write_text((d / "calibration.json").read_text().replace(
            up.PAGES["burke_p517"].pixels_sha256, "0" * 64))

    assert any("SHA-256" in p for p in variant("hash", rehash))

    def swap(d):  # Burke's mapping with its x and y terms exchanged no longer reproduces the recorded values
        cal = json.loads((d / "calibration.json").read_text())
        m = cal["pages"]["burke_p517"]["mapping"]
        m["q"], m["s"] = m["s"], m["q"]
        (d / "calibration.json").write_text(json.dumps(cal))

    assert any("depart from the reader's own mapping" in p for p in variant("swap", swap))

    def drop(d):
        cal = json.loads((d / "calibration.json").read_text())
        del cal["pages"]["gaffin_p606"]["mapping"]
        (d / "calibration.json").write_text(json.dumps(cal))

    assert variant("drop", drop) == ["the scorer cannot read the calibration: no documented pixel mapping"]

    def nonfinite(d):
        text = (d / "points.csv").read_text().splitlines()
        cells = text[1].split(",")
        cells[3] = "inf"
        (d / "points.csv").write_text("\n".join([text[0], ",".join(cells), *text[2:]]) + "\n")

    assert variant("inf", nonfinite) == ["1 points with a non-finite field"]


def test_production_scoring_needs_all_six_seals(synthetic, monkeypatch):  # CP-R171
    root, tab, _ = synthetic
    monkeypatch.setattr(up, "SEALS", {})  # as before the reveal, so this never scores the sealed sets
    good = {k: {f: __import__("hashlib").sha256((root / k / f).read_bytes()).hexdigest() for f in up.SEALED_FILES}
            for k in up.READERS}
    for seals in ({}, {"claude": {}, "codex": {}}, {"claude": good["claude"]},
                  {"claude": good["claude"], "codex": dict(good["codex"], **{"points.csv": "0" * 64})},
                  {"claude": good["claude"], "codex": {k: v for k, v in good["codex"].items() if k != "points.csv"}}):
        with pytest.raises(ValueError):
            up.score(root, tab, None, seals)
    files = up.sealed_files(root, good)
    assert set(files) == set(up.READERS) and all(set(v) == set(up.SEALED_FILES) for v in files.values())
    assert up.main(["score"]) == 1
    with pytest.raises(ValueError):
        up.score_synthetic(up.TRACE_DIR, tab)


# Unit tests on small invented curves.

def affine(app=1.0, vpp=1.0) -> up.PixelMap:
    """age = app * x, value = -vpp * y."""
    return up.PixelMap((0.0, app, 0.0), up.UNIT, (0.0, 0.0, -vpp), up.UNIT)


def line(ages, values, reads=None, pm=None, allow=2.0, marker=False, bridge=None) -> up.Series:
    """A curve drawn through a mapping, built as the loader builds it."""
    pm = pm or affine()
    ages, values = np.atleast_1d(np.asarray(ages, float)), np.broadcast_to(np.asarray(values, float), np.shape(ages))
    xy = pixels(pm, ages, values)
    ivs = reads if reads is not None else [(float(ages.min()), float(ages.max()), "read")]
    return up.build(pm, xy[:, 0], xy[:, 1], ages, values, allow, ivs, marker, bridge)[0]


def markers(ages, values, vpp=1e-6, allow=2.0) -> up.Series:
    return line(ages, values, [(0.0, 570.0, "read")], affine(1.0, vpp), allow, marker=True)


def evaluate(comps, readers):
    runs = {c.key: up.run(c, readers) for c in comps}
    return runs, {k: up.summarise(r) for k, r in runs.items()}


def test_pixel_movements_follow_each_readers_mapping():  # CP-R161
    codex = up.decode_map({"mapping": {"age_Ma": {"numerator": [0, 1, 0.5], "denominator": [1, 0, 0]},
                                       "value": {"numerator": [0, 1, -1], "denominator": [1, 0, 0]}}})
    claude = up.decode_map({"mapping": {"q": -0.5, "s": 1.0, "a0": 0.0, "a1": 1.0, "b0": 0.0, "b1": -1.0}})
    t = np.array([15.0, 20.0, 25.0])
    for pm in (codex, claude):  # age = x + y/2, value = x - y; a horizontal stroke
        x, y = np.arange(0.0, 41.0), np.full(41, 10.0)
        a, v = pm(x, y)
        s = up.build(pm, x, y, a, v, 2.0, [(a.min(), a.max(), "read")])[0]
        assert s.moved("up").at(t) - s.at(t) == pytest.approx([3.0] * 3)
        assert s.moved("right").at(t) - s.at(t) == pytest.approx([0.0] * 3)
        m = up.build(pm, [20.0], [10.0], [20.0], pm(20.0, 10.0)[1], 2.0, [(0.0, 40.0, "read")], marker=True)[0]
        assert m.moved("right").at([20.0]) - m.at([20.0]) == pytest.approx([1.0])
    rational = reader_map("codex", "gaffin_p606")
    s = line(np.arange(100.0, 200.0, 0.2), 3.3, pm=rational)
    moved = s.shift(0.0, -3.5)
    expect = s.value + rational(s.x, s.y - 3.5)[1] - rational(s.x, s.y)[1]
    assert moved.value == pytest.approx(expect, abs=1e-12)
    assert np.ptp(moved.value - s.value) > 1e-6  # the denominator varies across the page


def test_the_stroke_is_the_named_median():  # CP-R162
    assert up.stroke_of({"median_stroke_width_px": 4, "stroke_sample_count": 90}, "c") == (
        4.0, "median_stroke_width_px")
    panel = {"median_stroke_width_px_by_curve": {"upper": 3.0, "centre": 6.0}, "median_stroke_width_px": 9.0}
    assert up.stroke_of(panel, "upper") == (3.0, "median_stroke_width_px_by_curve[upper]")
    assert up.stroke_of(panel, "centre")[0] == 6.0 and up.stroke_of(panel, "lower") == (9.0, "median_stroke_width_px")
    assert up.stroke_of({"stroke_width_px_median": {"c": None}, "frame": {"stroke_px": 4}}, "c") == (
        None, "none stated: the 2-px base")
    assert list(up.allowance(False, [False, True], 9.0)) == [4.5, 5.5]
    assert list(up.allowance(False, [False], None)) == [2.0]


def test_a_movement_that_loses_an_age_is_not_graded_on_it():  # CP-R163
    s = line([0.0, 1.0], [0.0, -2.0], pm=affine(0.1, 1.0), allow=0.01)  # 1 px is 0.1 Ma
    t = np.array([0.0])
    comp = up.Comp("Q", "P", "one age", ("x",), t, lambda i: 0.12 - i["x"].at(t))
    ev = up.summarise(up.run(comp, {"a": {"x": s}, "b": {"x": s}}))
    assert ev["grade"] == "unscorable" and list(ev["lost"]) == [0.0] and ev["n"] == 0
    t = np.array([0.0, 0.5, 1.0])
    comp = up.Comp("Q", "P", "three ages", ("x",), t, lambda i: 0.12 - i["x"].at(t))
    ev = up.summarise(up.run(comp, {"a": {"x": s}, "b": {"x": s}}))
    assert ev["n"] == 2 and list(ev["lost"]) == [0.0]  # base, S and F all use 0.5 and 1 only
    assert up.repeat_spread({}) == (None, 0)
    assert up.repeat_spread({"b": line([30.0, 59.0], 0.709), "c": line([71.0, 130.0], 0.709)}) == (None, 0)


def test_a_line_is_read_only_within_its_own_interval():  # CP-R164
    s = line([0.0, 1.0, 9.0, 10.0], [0.0, 0.0, 10.0, 10.0], [(0, 2, "read"), (2, 8, "obscured"), (8, 10, "read")])
    got = s.at([0.5, 1.4, 1.9, 5.0, 9.5])
    assert list(got[:2]) == [0.0, 0.0] and np.isnan(got[2]) and np.isnan(got[3]) and got[4] == 10.0
    pm = affine(0.16, 0.005)  # Engebretson's scale: half a pixel is 0.08 Ma
    eng = line(np.append(np.arange(5.0, 149.5, 0.16), 149.6), 2.0, [(5.0, 149.68, "read")], pm)  # ends at 149.6 Ma
    assert np.isnan(eng.at([150.0])[0]) and np.isfinite(eng.at([149.65])[0])
    reader = {"eng": eng, "gaf": line(np.arange(0.0, 550.1, 0.2), 3.0)}
    assert up.q2_rows({"a": reader})[-1]["value"] == "unavailable: Engebretson not read at 150 Ma"
    near = line([9.9, 10.0, 10.03, 10.2], [0.0, 0.0, 1.0, 1.0], [(0, 10.0, "read"), (10.0, 10.02, "obscured"),
                                                                 (10.02, 20.0, "read")], affine(0.1, 1.0))
    assert np.isnan(near.at([10.01])[0])  # a 0.2-px gap: the point at 10.03 Ma is not pulled across it
    early = line([4.0, 6.0, 120.0, 150.0], [9.0, 2.0, 4.0, 6.0], [(0, 5.0 - 1.2, "undrawn"), (3.8, 4.2, "obscured"),
                                                                 (4.2, 5.0, "undrawn"), (5.0, 150.0, "read")])
    assert up.youngest(early) == (6.0, 2.0)  # the point outside read coverage is not the denominator


def test_burke_ages_are_the_common_ones():  # CP-R165
    a = line([0, 521, 545, 550], 0.709, [(0, 521, "read"), (521, 545, "obscured"), (545, 550, "read")])
    b = line([0, 521, 535, 540], 0.709, [(0, 521, "read"), (521, 535, "obscured"), (535, 540, "read")])
    burke = up.burke_support({"a": {"bk": a}, "b": {"bk": b}})
    assert burke["oldest"] == 521 and burke["tail"].size == 29 and burke["holes"].size == 0
    c = line([0, 530, 535, 550], 0.709, [(0, 530, "read"), (530, 535, "obscured"), (535, 550, "read")])
    burke = up.burke_support({"a": {"bk": c}, "b": {"bk": line([0, 550], 0.709)}})
    assert burke["oldest"] == 550 and list(burke["holes"]) == [534.0, 533.0, 532.0, 531.0]
    assert up.burke_support({"a": {"bk": line([0, 505], 0.709)}, "b": {"bk": c}})["oldest"] is None
    comps = up.q4(truth()[0], burke, ["d"], None, False)
    blank = next(x for x in comps if x.period == "Burke's missing nodes")
    assert blank.ages.size == 0  # every node 510-550 has Burke's line in both readers here


def test_b_needs_its_forcing_history():  # CP-R166
    n = np.arange(570.0, -1.0, -10.0)
    tab = truth()[0]
    full = {"fG": markers(n, f_g(n))}
    assert np.all(np.isfinite(up.b_curve(full, "b", "d", up.BURKE_MODERN, tab)[0](np.arange(570.0, -1.0, -1.0))))
    short = {"fG": markers(np.arange(530.0, 9.0, -10.0), 1.2)}
    for rd in "abcd":
        assert np.all(np.isnan(up.b_curve(short, "b", rd, up.BURKE_MODERN, tab)[0]([550.0, 300.0, 0.0])))
    gap = {"fG": markers(n[n != 300], f_g(n[n != 300]))}
    for rd in "ab":
        b = up.b_curve(gap, "b", rd, up.BURKE_MODERN, tab)[0]([400.0, 310.0, 305.0, 300.0, 0.0])
        assert np.all(np.isfinite(b[:2])) and np.all(np.isnan(b[2:]))
        assert b[0] == up.b_curve(full, "b", rd, up.BURKE_MODERN, tab)[0]([400.0])[0]
    for rd in "cd":
        assert np.all(np.isnan(up.b_curve(gap, "b", rd, up.BURKE_MODERN, tab)[0]([400.0, 0.0])))
    assert np.isnan(up.b_curve(full, "a", "d", up.BURKE_MODERN, tab)[0]([560.0])[0])  # not held beyond 550 Ma


def q3_reader(tri, fg=None):
    n = np.arange(570.0, -1.0, -10.0)
    return {"fG": fg or markers(n, 1.0 + 0.5 * np.sin(n / 50.0) ** 2), "tri": tri,
            "sw": markers(n, up.BURKE_MODERN)}


def test_q3_ties_use_the_graded_nodes_and_no_triangle_is_unscorable():  # CP-R167
    tab = truth()[0]
    n = np.arange(570.0, -1.0, -10.0)
    base = q3_reader(markers(n, 0.709))
    bb = up.b_curve(base, "b", "b", up.BURKE_MODERN, tab)[0]
    bc = up.b_curve(base, "b", "c", up.BURKE_MODERN, tab)[0]
    d = bb(up.Q3_NODES) - bc(up.Q3_NODES)
    pick = up.Q3_NODES[np.argsort(np.abs(d))[:7]]
    tied = up.rms(bb(pick) - bc(pick))
    tri = line(pick, bb(pick), [(float(a) - 0.5, float(a) + 0.5, "read") for a in sorted(pick)], affine(1.0, 1e-6),
               allow=0.6 * tied / 1e-6, marker=True)
    reader = q3_reader(tri, base["fG"])
    readers = {"a": reader, "b": reader}
    runs, fulls = evaluate(up.q3(tab), readers)
    rows = keyed(up.q3_carry(readers, tab, runs, fulls)[0])
    assert up.rms(d) > tied  # on every node the two would differ by more
    assert rows[("Q3", "indistinguishable", "U1(b) and U1(c)")]["value"] == "yes"
    assert "on " + up.span(pick) in rows[("Q3", "indistinguishable", "U1(b) and U1(c)")]["note"]
    none = q3_reader(up.empty(True), base["fG"])
    readers = {"a": none, "b": none}
    runs, fulls = evaluate(up.q3(tab), readers)
    out, carried, failed = up.q3_carry(readers, tab, runs, fulls)
    rows = keyed(out)
    assert not failed and carried == ["b", "c", "d"]
    assert rows[("Q3", "carried to Q4", "U1")]["note"].startswith("flagged: (b) not tested")
    assert all(rows[("Q3", "indistinguishable", f"U1({a}) and U1({b})")]["value"] == "unscorable"
               for a, b in (("b", "c"), ("b", "d"), ("c", "d")))


def q4_reader(bk_value=up.MCARTHUR_MODERN, mc=None):
    n = np.arange(570.0, -1.0, -10.0)
    m = up.MCARTHUR_MODERN
    panels = {p: line(np.arange(max(lo - 1.0, 0.0), hi + 0.01, 0.25), m, pm=affine(0.25, 2.25e-6))
              for p, (lo, hi) in up.MCARTHUR_PANELS.items()}
    return {"fG": markers(n, 1.0, 1e-4), "tri": markers(n, up.BURKE_MODERN), "sw": markers(n, up.BURKE_MODERN),
            "mc": mc or up.Owned(panels), "mcu": up.Owned({}), "mcl": up.Owned({}), "hw": up.empty(False),
            "bk": line(np.arange(0.0, 550.1, 0.25), bk_value, pm=affine(0.25, 2.25e-6)),
            "eng": line(np.arange(5.0, 180.1, 0.15), 2.0), "gaf": line(np.arange(0.0, 550.1, 0.2), 3.0)}


def q4_rows(tab, readers, carried=("d",)):
    burke = up.burke_support(readers)
    comps = up.q4(tab, burke, list(carried), None, False)
    runs, fulls = evaluate(comps, readers)
    return keyed(up.q4_verdict_rows(comps, runs, fulls, burke, False)), fulls


def test_attribution_needs_evidence():  # CP-R168
    a = np.arange(0.0, 601.0)
    tab = {"age": a, "D": np.ones_like(a), "U": np.where(a > 509, 1.003, 1.10)}
    out = {}
    for delta in (0.0, 1e-7):
        readers = {"claude": q4_reader(), "codex": q4_reader(up.MCARTHUR_MODERN + delta)}
        for order in (("claude", "codex"), ("codex", "claude")):
            rows, fulls = q4_rows(tab, {k: readers[k] for k in order})
            assert rows[("Q4", "verdict", "McArthur period")]["value"] == "departs"
            assert rows[("Q4", "verdict", "Burke period")]["value"] == "unresolved"
            cand = fulls[("Q4", "Burke period", "table U minus f_R, U2(b), U1(d)")]
            assert all(parts["mc"] == 0.0 for parts in cand["F_parts"].values())  # McArthur adds nothing here
            out[(delta, order)] = rows[("Q4", "attribution", "Burke period")]["value"]
    assert set(out.values()) == {out[(0.0, ("claude", "codex"))]}  # the same in either order, with or without delta
    assert out[(0.0, ("claude", "codex"))] not in ("the McArthur trace", "Burke's missing ages")
    ev = {"stats": {"a": {}, "b": {}}, "grades": {"a": "unresolved", "b": "unresolved"}, "S": 0.0,
          "F": {"a": 0.02, "b": 0.01}, "F_parts": {"a": {"mc": 0.019, "bk": 0.003}, "b": {"mc": 0.0, "bk": 0.01}},
          "comp": up.Comp("Q4", "P", "c", ("mc", "bk"), np.zeros(1), lambda i: 0.0, up.TABLE_RMS)}
    assert up.limiting_input(ev) == ("mc", "F")
    ev |= {"S": 0.05, "S_parts": {"mc": {"ab": 0.04, "ba": 0.01, "closer_ab": 0.01, "closer_ba": 0.04, "s": 0.05},
                                  "bk": {"ab": 0.01, "ba": 0.04, "closer_ab": 0.04, "closer_ba": 0.01, "s": 0.05}}}
    assert up.limiting_input(ev) == (None, "S: the largest part depends on the reader order")
    ev["S_parts"]["mc"] |= {"ba": 0.05, "closer_ba": 0.06}
    assert up.limiting_input(ev)[1] == "S: swapping mc alone does not bring the readers closer"


def test_the_band_counts_only_usable_intervals():  # CP-R170
    centre = up.Owned({"a": line([0.0, 10.0], 0.709)})

    def band(low, high, width):
        i = {"mc": centre, "mcl": up.Owned({} if low is None else {"a": line([0.0, 10.0], low)}),
             "mcu": up.Owned({} if high is None else {"a": line([0.0, 10.0], high)}),
             "hw": line([0.0, 10.0], width)}
        lo, hi, ok = up.band(i, [5.0])
        return (float(lo[0]), float(hi[0])) if ok[0] else None

    assert band(None, None, 50.0) is None and band(None, None, 55.0) is None  # at or beyond the clip
    assert band(None, None, 30.0) == pytest.approx((0.70897, 0.70903))
    assert band(0.7091, 0.7089, 30.0) == pytest.approx((0.70897, 0.70903))  # crossed bounds: the fallback
    assert band(0.7091, 0.7089, 60.0) is None
    assert band(0.7089, 0.7091, 60.0) == pytest.approx((0.7089, 0.7091))


def test_every_carried_anchor_gets_its_sensitivities():  # CP-R173
    burke = {"common": np.arange(550.0, 509.0, -1.0), "oldest": 550.0, "holes": np.zeros(0), "tail": np.zeros(0)}
    cases = [c.case for c in up.q4(truth()[0], burke, ["b", "d"], lambda t: t, False)]
    for rd in "bd":
        for what in ("GEOCARB II's baseline kept (anchored to 0.70907)", "m0 from McArthur's traced 0-Ma centre",
                     "L = 1", "L = 3", "COPSE's Fig. 2 U in place of the table"):
            assert f"beside: {what}, U2(b), U1({rd})" in cases
        assert f"beside, Berner-only: R_ocm from Berner's circles, U2(b), U1({rd})" in cases


def test_the_present_diagnostics_follow_each_anchor():  # CP-R174
    n = np.arange(570.0, -1.0, -10.0)
    i = q4_reader()
    i["fG"] = markers(n, np.where(n >= 10, 2.0, 1.0))
    tab = truth()[0]
    b0 = {rd: up.b_curve(i, "b", rd, up.MCARTHUR_MODERN, tab)[0](0.0)[0] for rd in "bcd"}
    assert b0["b"] == pytest.approx(0.7088405341, abs=5e-11)
    assert up.uplift(b0["b"], up.MCARTHUR_MODERN) == pytest.approx(1.07566645, abs=5e-9)
    assert b0["c"] == pytest.approx(up.MCARTHUR_MODERN, abs=1e-12) and b0["d"] == pytest.approx(up.MCARTHUR_MODERN)
    rows = keyed(up.anchor_rows({"claude": i}, tab))
    case = "claude: U2(b), U1(b), anchored to McArthur's 0.709175"
    assert float(rows[("Q4 present", "U(0) against McArthur's printed 0.709175", case)]["value"]) == pytest.approx(
        1.07566645, abs=1e-7)
    assert any("U1(b) fixes the present equilibrium" in r["case"] for r in up.exclusion_rows(
        {"claude": i}, up.burke_support({"claude": i})))


def q12_reader(**changes):
    n = np.arange(570.0, -1.0, -10.0)
    reader = {"eng": line([5.0, 5.2, 10.0, 150.0, 180.0], [1.0, 2.0, 2.0, 2.0, 2.0], pm=affine(1.0, 1e-4)),
              "fG": markers(n, 2.0, 1e-4), "gaf": line([0.0, 550.0], 3.0, pm=affine(1.0, 1e-4))}
    return reader | changes


def q2_verdict(readers, tname="table D", per="Engebretson period"):
    a = np.arange(0.0, 601.0)
    comps = up.q1({"age": a, "D": np.where(a > 0, 2.0, 1.0), "U": a}, None) + up.q2(
        {"age": a, "D": np.full(a.shape, 2.0), "U": a})
    runs, fulls = evaluate(comps, readers)
    return keyed(up.identify_rows(comps, runs, fulls)), fulls


def test_a_source_is_identified_only_on_paired_ages():  # CP-R159, R160
    rows, _ = q2_verdict({"a": q12_reader(), "b": q12_reader()})
    assert rows[("Q2", "verdict, table D", "Engebretson period")]["value"] == "identified"
    apart = q12_reader(eng=line([5.0, 5.2, 70.0, 160.0, 180.0], [1.0, 2.0, 2.0, 2.0, 2.0],
                                [(5.0, 70.0, "read"), (70.0, 160.0, "obscured"), (160.0, 180.0, "read")],
                                affine(1.0, 1e-4)),
                       gaf=line([80.0, 550.0], 3.0, pm=affine(1.0, 1e-4)))
    rows, _ = q2_verdict({"a": apart, "b": apart})
    case = ("Engebretson period: table D minus Engebretson / its youngest drawn rate | "
            "control: table D minus Gaffin / 3.0")
    assert rows[("Q2", "paired ages", case)]["value"] == 0
    assert rows[("Q2", "verdict, table D", "Engebretson period")]["value"] == "consistent"
    loose = q12_reader(gaf=line([0.0, 550.0], 5.94, pm=affine(1.0, 0.045)))  # its own 2 px allowance is 0.09
    rows, _ = q2_verdict({"a": loose, "b": loose})
    assert rows[("Q2", "control on the paired ages: grade against its own P", case)]["value"] == "consistent"
    assert rows[("Q2", "control on the paired ages: grade against the primary's P (power, not used)", case)][
        "value"] == "departs"
    assert rows[("Q2", "verdict, table D", "Engebretson period")]["value"] == "consistent"


def test_a_candidate_needs_its_controls_to_depart_where_it_is_graded():  # CP-R159 in Q4
    a = np.arange(0.0, 601.0)
    tab = {"age": a, "D": np.ones_like(a), "U": np.where((a >= 100) & (a <= 200), 1.0, 1.2)}
    n = np.arange(570.0, -1.0, -10.0)
    reader = q4_reader()
    reader["fG"] = markers(n, 1.0 + 0.5 * np.minimum(1.0, n / 30.0), 1e-4)
    b = up.b_curve(reader, "b", "c", up.MCARTHUR_MODERN, tab)[0]
    owned = {}
    for p, (lo, hi) in up.MCARTHUR_PANELS.items():
        t = np.arange(max(lo, 100.0) - 0.5, min(hi, 200.0) + 0.5, 0.25)
        if t.size:
            owned[p] = line(t, b(t), pm=affine(0.25, 2.25e-6), allow=0.5)
    reader["mc"] = up.Owned(owned)
    rows, fulls = q4_rows(tab, {"claude": reader, "codex": reader}, ("c",))
    cand = fulls[("Q4", "McArthur period", "table U minus f_R, U2(b), U1(c)")]
    assert cand["grade"] == "consistent" and cand["n"] == 101
    assert fulls[("Q4", "McArthur period", "control U2(b): U = 1")]["grade"] == "departs"  # on all 509 ages
    case = "McArthur period: table U minus f_R, U2(b), U1(c) | control U2(b): U = 1"
    assert rows[("Q4", "control on the paired ages: grade against its own P", case)]["value"] == "consistent"
    assert rows[("Q4", "verdict", "McArthur period")]["value"] == "unresolved"
    assert "control-limited" in rows[("Q4", "attribution, evidence", "McArthur period")]["value"]


def test_the_q2_sensitivity_bridges_only_what_cp_r169_allows(synthetic, tmp_path):  # CP-R169
    gaf, eng = up.BRIDGES["gaffin_fig4_rate"], up.BRIDGES["engebretson_fig5_subduction"]
    ages = np.arange(0.0, 20.01, 0.2)

    def gap(lo, hi, status, bridge):
        keep = (ages < lo) | (ages > hi)
        reads = [(0.0, lo, "read"), (lo, hi, status), (hi, 20.0, "read")]
        return line(ages[keep], 1.0, reads, affine(0.2, 1e-3), bridge=bridge).at([(lo + hi) / 2])[0]

    assert np.isnan(gap(9.9, 10.1, "undrawn", None))  # the literal reading
    assert np.isfinite(gap(9.9, 10.1, "undrawn", gaf))  # Gaffin: one missing column
    assert np.isnan(gap(9.7, 10.3, "undrawn", gaf))  # three missing columns
    assert np.isnan(gap(9.9, 10.1, "undrawn", eng))  # Engebretson: obscured gaps only
    assert np.isfinite(gap(9.5, 10.5, "obscured", eng))  # 6 px between the observations either side
    assert np.isnan(gap(9.1, 10.9, "obscured", eng))  # 10 px
    assert np.isnan(gap(9.9, 10.1, "merged", gaf)) and np.isnan(gap(9.9, 10.1, "clipped", gaf))
    root, tab, rows = synthetic
    copy_readers(root, tmp_path)
    pts = (tmp_path / "claude" / "points.csv").read_text().splitlines()
    keep = [pts[0]] + [x for x in pts[1:] if not (x.startswith("gaffin_fig4_rate,")
                                                  and 399.9 < float(x.split(",")[5]) < 400.1)]
    (tmp_path / "claude" / "points.csv").write_text("\n".join(keep) + "\n")
    cov = (tmp_path / "claude" / "coverage.csv").read_text().replace(
        "gaffin_fig4_rate,-,0,550,read", "gaffin_fig4_rate,-,0,399.9,read\ngaffin_fig4_rate,-,399.9,400.1,undrawn\n"
                                         "gaffin_fig4_rate,-,400.1,550,read")
    (tmp_path / "claude" / "coverage.csv").write_text(cov)
    out = rows_of(tmp_path, tab)
    case = "Gaffin period: f_G minus Gaffin / 3.0"
    item = "Q2 sensitivity, bridged"
    literal = int(out[("Q2", "graded ages", case)]["value"])
    assert literal == int(rows[("Q2", "graded ages", case)]["value"]) - 1  # the dropout at 400 Ma
    assert int(out[(item, "graded ages", case)]["value"]) == literal + 1
    assert int(out[(f"{item}, added ages only", "graded ages", case)]["value"]) == 1
    assert out[(item, "node promoted", "claude: gaffin_fig4_rate")]["value"] == "400"
    assert out[(item, "node promoted", "claude: gaffin_fig4_rate")]["note"].startswith("undrawn gap, 2")
    assert out[(item, "largest change on the literal ages", case)]["value"] == "0"
    assert not any(k[0].startswith("bridged") or (k[0] == item and k[2].startswith(("McArthur", "Burke")))
                   for k in out)


def test_the_denominator_sensitivity_and_the_whole_ma_grids(synthetic):  # CP-R175, R176
    _, _, rows = synthetic
    for k in up.READERS:
        what = ("sensitivity: Engebretson's denominator alone moved up by its allowance, RMS change of the "
                "normalised rate")
        key = ("Q2", what, k)
        assert float(rows[key]["value"]) > 0.0
    assert ("Q1", "graded ages", "Engebretson period: beside: whole Ma 150-1, f_G linear between nodes") in rows
    assert rows[("Q1", "graded ages", "Gaffin period: table D minus f_G")]["note"] == "primary; 550-160 by 10"


def test_coverage_may_list_either_bound_first(synthetic, tmp_path):
    root, tab, rows = synthetic
    copy_readers(root, tmp_path)
    lines = (tmp_path / "codex" / "coverage.csv").read_text().splitlines()
    flipped = [lines[0]] + [",".join(c[:2] + [c[3], c[2], c[4]]) for c in (x.split(",") for x in lines[1:])]
    (tmp_path / "codex" / "coverage.csv").write_text("\n".join(flipped) + "\n")
    assert up.check_format(tmp_path / "codex")[0] == []
    out = rows_of(tmp_path, tab)
    for key in (("Q1", "verdict", "Gaffin period"), ("Q4", "verdict", "Burke period")):
        assert out[key]["value"] == rows[key]["value"]


def test_the_real_table_and_fig2_paths_run_on_synthetic_traces(synthetic):
    root, _, _ = synthetic
    out = rows_of(root, None, up.FIG2_FORCINGS)
    assert ("Q1", "verdict", "Gaffin period") in out
    assert any(k[2].startswith("Gaffin period: beside: COPSE's Fig. 2 D") for k in out)


def test_burke_ages_neither_reader_reads_are_unscorable(tmp_path):
    tab, curves = truth()
    write_reader(tmp_path, "claude", 1, curves, burke_end=505.0)
    write_reader(tmp_path, "codex", 2, curves)
    out = rows_of(tmp_path, tab)
    assert out[("Q4", "verdict", "Burke period")]["value"] == "unscorable"
    assert out[("Q4", "attribution", "Burke period")]["value"] == (
        "none: the period is unscorable (no Burke age that both readers read)")
    assert out[("exclusions", "whole Ma", "Q4: Burke's older blank tail (unscorable)")]["value"] == 41
    assert out[("Q4", "the 509-Ma splice, Burke minus McArthur", "claude")]["value"].startswith("not reported")


def test_a_failed_baseline_leaves_q4_its_diagnostic(tmp_path):
    tab, curves = truth()
    wrong = dict(curves, geocarb2_fig2_bas=lambda t: curves["geocarb2_fig2_bas"](t) + 0.0005)
    write_reader(tmp_path, "claude", 1, wrong)
    write_reader(tmp_path, "codex", 2, wrong)
    out = rows_of(tmp_path, tab)
    assert out[("Q3", "carried to Q4", "U1")]["note"].startswith("the baseline reconstruction failed")
    for per in ("McArthur period", "Burke period"):
        assert out[("Q4", "verdict", per)]["value"].startswith("not run: the baseline reconstruction failed")
    assert any("the surviving diagnostic" in k[2] for k in out if k[0] == "Q4" and k[1] == "graded ages")


def punch(d, curve, panel, gaps, status="obscured"):
    """Cut open intervals of age out of one curve's points and read coverage, recording them with ``status``."""
    rows = (d / "points.csv").read_text().splitlines()

    def cut(r):
        c = r.split(",")
        a = float(c[2] or c[5])
        return c[0] == curve and c[1] == panel and any(lo - 0.002 < a < hi + 0.002 for lo, hi in gaps)

    (d / "points.csv").write_text("\n".join([rows[0], *(r for r in rows[1:] if not cut(r))]) + "\n")
    cov = (d / "coverage.csv").read_text().splitlines()
    out = [cov[0]]
    for r in cov[1:]:
        c = r.split(",")
        if c[0] != curve or c[1] != panel or c[4] != "read":
            out.append(r)
            continue
        lo, hi = sorted((float(c[2]), float(c[3])))
        at = lo
        for g0, g1 in sorted((max(lo, g0), min(hi, g1)) for g0, g1 in gaps if g1 > lo and g0 < hi):
            if g1 <= at:
                continue
            g0 = max(g0, at)
            out += [f"{curve},{panel},{at},{g0},read"] if g0 > at else []
            out.append(f"{curve},{panel},{g0},{g1},{status}")
            at = g1
        out += [f"{curve},{panel},{at},{hi},read"] if hi > at else []
    (d / "coverage.csv").write_text("\n".join(out) + "\n")


def ragged(d, seed):
    """A reader whose lines break as real ones do: dozens of narrow gaps placed by the seed, McArthur's centre read
    over about a third of each panel, its bounds mostly obscured, lines ending at odd ages, markers missing."""
    rng = np.random.default_rng(seed)

    def gaps(lo, hi, n, w0, w1):
        starts = np.sort(rng.uniform(lo, hi, n))
        return [(float(s), float(s + rng.uniform(w0, w1))) for s in starts]

    punch(d, "gaffin_fig4_rate", "-", gaps(5.0, 545.0, 40, 0.1, 0.5), "undrawn")
    punch(d, "gaffin_fig4_rate", "-", gaps(5.0, 545.0, 6, 1.0, 4.0))
    punch(d, "engebretson_fig5_subduction", "-", [(5.0, 5.0 + rng.uniform(0.1, 3.0)), *gaps(10.0, 170.0, 8, 0.3, 1.5)])
    punch(d, "burke_fig1_line", "-", [*gaps(1.0, 520.0, 25, 0.3, 3.0), (rng.uniform(525.0, 539.0), 541.0)], "undrawn")
    for panel, (lo, hi) in PANEL_SPAN.items():
        width = (hi - lo) / 9.0
        keep = rng.choice(9, 3, replace=False)
        cuts = [(lo + k * width, lo + (k + 1) * width) for k in range(9) if k not in keep]
        punch(d, "mcarthur_fig1_centre", panel, cuts)
        if panel not in ("b", "f"):
            for bound in ("mcarthur_fig1_upper", "mcarthur_fig1_lower"):
                punch(d, bound, panel, [(lo - 1.0, hi + 1.0)])
    punch(d, "mcarthur_fig2a_halfwidth", "-", gaps(1.0, 500.0, 12, 1.0, 6.0))
    node = float(rng.choice(np.arange(100.0, 500.0, 10.0)))
    for curve in ("geocarb2_fig3_fG", "geocarb2_fig2_bas", "geocarb2_fig2_sw"):
        punch(d, curve, "-", [(node - 5.0, node + 5.0)])


def test_ragged_traces_score_end_to_end(tmp_path):  # every count reconciles on traces as broken as real ones
    tab, curves = truth()
    for name, seed in (("claude", 11), ("codex", 12)):
        write_reader(tmp_path, name, seed, curves)
        ragged(tmp_path / name, seed)
        assert up.check_format(tmp_path / name)[0] == []
    out = rows_of(tmp_path, tab)
    groups = {(k[0], k[2]) for k in out if k[1] == "ages in the grid"}
    assert len(groups) > 60
    for item, case in groups:
        counts = [int(out[(item, q, case)]["value"]) for q in ("graded ages", "ages without both readers",
                                                                "ages lost to a pixel movement")]
        assert sum(counts) == int(out[(item, "ages in the grid", case)]["value"]), (item, case)
    inverse = [r["value"] for k, r in out.items() if k[1].startswith("inverse: ")]
    assert inverse and all(sum(map(int, v.split(" / ")[1:])) == 509 for v in inverse)
    for per in ("Engebretson period", "Gaffin period"):
        assert ("Q1", "verdict", per) in out and ("Q2", "verdict, f_G", per) in out
    for per in ("McArthur period", "Burke period"):
        assert ("Q4", "verdict", per) in out
    for rd in "cd":  # each reader lacks one f_G marker, which U1(c) and (d) need for B(0)
        assert out[("Q3", "grade", f"550-10 Ma: triangles minus B, U2(b), U1({rd})")]["value"] == "unscorable"
    graded = int(out[("Q3", "graded ages", "550-10 Ma: triangles minus B, U2(b), U1(b)")]["value"])
    assert 0 < graded < int(out[("Q3", "ages in the grid", "550-10 Ma: triangles minus B, U2(b), U1(b)")]["value"])
