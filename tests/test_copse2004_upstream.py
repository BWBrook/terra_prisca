"""COPSE CP-R16: the frozen strontium integration and page manifest, and the scorer, tested on synthetic traces only.

Codex's figures in CP-R149 and CP-R150 are the expected values for eq. 14: the present equilibrium 0.709255924, the
response time 2.962 Myr and the 0.51% bound on a start offset after 20 Myr. The page test needs the PDFs in
``local/`` and Poppler, and skips without them. The scorer's tests carry the review item they answer (CP-R159 to
R187); several rebuild Codex's invented counterexamples from thread 201.
"""

import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from terra_prisca.carbon_cycle import copse2004_descriptive as cd
from terra_prisca.carbon_cycle import copse2004_posthoc as ph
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


def on_columns(pm: up.PixelMap, ages, fn) -> np.ndarray:
    """A line as a tracer reads it: one pixel centre on each whole column the curve crosses, on the curve."""
    xy = pixels(pm, ages, fn(ages))
    order = np.argsort(xy[:, 0])
    x = np.unique(np.round(xy[:, 0]))
    y = np.interp(x, xy[order, 0], xy[order, 1])
    (n0, n1, n2), (d0, d1, d2) = pm.val_num, pm.val_den
    for _ in range(6):  # the value the curve takes at this pixel's own age, solved for y on the column
        v = fn(pm(x, y)[0])
        y = (v * (d0 + d1 * x) - (n0 + n1 * x)) / (n2 - v * d2)
    a, edge = pm(x, y)[0], 0.45 * np.abs(pm.jacobian(x, y)[0])  # an end column may lie just past the curve's end
    keep = (a >= np.min(ages) - edge) & (a <= np.max(ages) + edge)
    return np.column_stack([x[keep], y[keep]])


def write_reader(root, name, seed, curves, schema=None, merged_bounds=("e",), burke_end=540.0, wrapper=True):
    """A reader's three files: markers with pixel noise in both directions, lines one point on each whole pixel
    column with noise across the stroke, each recorded through the reader's own mapping."""
    schema = schema or name
    rng = np.random.default_rng(seed)
    d = root / name
    d.mkdir(parents=True)
    points, cover, cal = [], [], {}

    def put(curve, panel, ages, values, nodes=None, span=(0.0, 30.0)):
        page = up.CURVES[curve].page
        pm = reader_map(schema, page, *span) if page == "mcarthur_p156" else reader_map(schema, page)
        xy = pixels(pm, ages, values) if nodes is not None else on_columns(pm, ages, curves[curve])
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
    assert int(rows[("Q4", "graded ages", burke)]["value"]) == 31  # 540-510: each line's end cell reaches its bound,
    assert rows[("Q4", "ages lost to a pixel movement", burke)]["value"] == 0  # and every movement keeps it (CP-R177)
    assert int(rows[("Q4", "graded ages", "Burke period: table U minus f_R, U2(a), U1(d)")]["value"]) == 21
    mcarthur = "McArthur period: table U minus f_R, U2(b), U1(d)"
    assert int(rows[("Q4", "graded ages", mcarthur)]["value"]) == 508  # every panel's oldest owned age is graded,
    assert rows[("Q4", "ages without both readers", mcarthur)]["note"] == "candidate"
    assert rows[("Q4", "ages without both readers", mcarthur)]["value"] == 1  # but Claude's panel h stops short of 509
    inverse = [rows[("Q4", "inverse: inside McArthur's band / eligible / indeterminate / unsupported",
                     f"U2(b), U1(d), {k}")]["value"].split(" / ") for k in up.READERS]
    assert [v[2:] for v in inverse] == [["51", "0"], ["50", "0"]]  # panel e's bounds merged, Fig. 2a clipped
    assert all(sum(map(int, v[1:])) == 509 for v in inverse)  # over 231-280 Ma; and Claude's 509 Ma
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

    assert variant("hash", rehash) == ["1 declared decoded-pixel digests that are not the manifest's"]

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
    assert early.young == 6.0 and up.denominator(early) == 2.0  # the point outside read coverage is no denominator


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
    out, carried, status, failed = up.q3_carry(readers, tab, runs, fulls)
    rows = keyed(out)
    assert not failed and carried == ["b", "c", "d"] and status == dict.fromkeys("bcd", "not tested")
    assert rows[("Q3", "carried to Q4", "U1")]["note"].startswith("flagged: (b) not tested")
    assert all(rows[("Q3", "indistinguishable", f"U1({a}) and U1({b})")]["value"] == "unscorable"
               for a, b in (("b", "c"), ("b", "d"), ("c", "d")))


def q4_reader(bk_value=up.MCARTHUR_MODERN, mc=None):
    n = np.arange(570.0, -1.0, -10.0)
    m = up.MCARTHUR_MODERN
    panels = {p: line(np.arange(max(lo - 1.0, 0.0), hi + 0.01, 0.25), m, pm=affine(0.25, 2.25e-6))
              for p, (lo, hi) in up.MCARTHUR_PANELS.items()}
    return {"fG": markers(n, 1.0, 1e-4), "tri": markers(n, up.BURKE_MODERN), "sw": markers(n, up.BURKE_MODERN),
            "mc": mc or up.Owned.of(panels), "mcu": up.Owned({}), "mcl": up.Owned({}), "hw": up.empty(False),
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
    readers = {"claude": i}
    assert any("U1(b) fixes the present equilibrium" in r["case"] for r in up.exclusion_rows(
        readers, up.burke_support(readers), up.q2_grids(readers)))


def q12_reader(**changes):
    n = np.arange(570.0, -1.0, -10.0)
    reader = {"eng": line([5.0, 5.2, 10.0, 150.0, 180.0], [1.0, 2.0, 2.0, 2.0, 2.0], pm=affine(1.0, 1e-4)),
              "fG": markers(n, 2.0, 1e-4), "gaf": line([0.0, 550.0], 3.0, pm=affine(1.0, 1e-4))}
    return reader | changes


def q2_verdict(readers, tname="table D", per="Engebretson period"):
    a = np.arange(0.0, 601.0)
    comps = up.q1({"age": a, "D": np.where(a > 0, 2.0, 1.0), "U": a}, None) + up.q2(
        {"age": a, "D": np.full(a.shape, 2.0), "U": a}, up.q2_grids(readers))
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
    assert out[("Q4", "attribution", "Burke period")]["value"] == "Burke's missing ages"  # CP-R189: McArthur's
    assert out[("Q4", "attribution, evidence", "Burke period")]["value"].startswith(  # period is resolved, the
        "McArthur's period is resolved; the readers share no Burke age in 510-550 Ma; the baseline B is supported")
    assert not any(r[2].startswith("Burke period: baseline:") for r in out)  # evidence, not a graded comparison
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
    """Cut open intervals of age out of one curve's points and read coverage, recording them with ``status``. A point
    the cut leaves beyond every read interval, such as an end column just past a line's end, goes too."""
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
    reads = [sorted((float(c[2]), float(c[3]))) for c in (r.split(",") for r in out[1:])
             if c[0] == curve and c[1] == panel and c[4] == "read"]
    rows = (d / "points.csv").read_text().splitlines()

    def cut(r):
        c = r.split(",")
        a = float(c[2] or c[5])
        return c[0] == curve and c[1] == panel and (any(lo - 0.002 < a < hi + 0.002 for lo, hi in gaps) or
                                                    not any(lo - 0.04 <= a <= hi + 0.04 for lo, hi in reads))

    (d / "points.csv").write_text("\n".join([rows[0], *(r for r in rows[1:] if not cut(r))]) + "\n")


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
    assert sum(int(r["value"]) for k, r in out.items() if k[1] == "ages lost to a pixel movement") > 0  # at gaps
    for (item, quantity, case), r in out.items():  # the bridge's additions, promoted or kept from a movement
        if quantity == "added ages the literal reading loses only to a pixel movement" and r["value"]:
            assert r["value"] <= out[(f"{item}, added ages only", "graded ages", case)]["value"]
    assert any(k[1] == "node promoted" and "one native column missing" in r["note"] for k, r in out.items())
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


# Codex's review of 9962194 (CP-R177 to R187), each rebuilt from its invented counterexample on thread 201.

IDENT = up.PixelMap((0.0, 1.0, 0.0), up.UNIT, (0.0, 0.0, 1.0), up.UNIT)  # age = x, value = y: half a pixel is 0.5 Ma


def drawn(pm, x, y, reads, allow=2.0, bridge=None):
    """A line through its recorded pixels, its ages and values read off the reader's own mapping."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    a, v = pm(x, y)
    return up.build(pm, x, y, a, v, allow, reads, bridge=bridge)


def readers_of(root):
    return {k: up.inputs(up.load({n: (root / k / n).read_bytes() for n in up.SEALED_FILES})[0])[0] for k in up.READERS}


def test_a_line_is_read_only_inside_its_declared_interval():  # CP-R177
    s, info = drawn(IDENT, [9.8, 11.0, 12.0], [10.0, 20.0, 30.0], [(9, 10, "obscured"), (10, 12, "read")])
    got = s.at([9.8, 9.9, 10.0, 12.0])
    assert info["outside"] == 0 and np.all(np.isnan(got[:2]))  # 9.8 Ma joins 10-12 Ma and shapes it only inside
    assert got[2] == pytest.approx(10.0 + 10.0 * 0.2 / 1.2) and got[3] == 30.0
    right = s.moved("right").at([10.0, 12.0, 13.0])
    assert np.isnan(right[0]) and right[1] == 20.0 and np.isnan(right[2])  # moved, still only inside 10-12 Ma
    pm = up.PixelMap((20.0, -1.0, 0.0), up.UNIT, (0.0, 0.0, -1e-5), up.UNIT)  # 0-10.2 Ma explicitly obscured
    s = drawn(pm, [10.2, 8.0], [100.0, 100.0], [(0.0, 10.2, "obscured"), (10.2, 12.5, "read")])[0]
    t = np.array([10.0])
    assert all(np.isnan(m.at(t)[0]) for m in (s, *(s.moved(mode) for mode in up.MODES)))
    comp = up.Comp("Q", "P", "obscured", ("s",), t, lambda i: i["s"].at(t))
    assert up.summarise(up.run(comp, {"a": {"s": s}, "b": {"s": s}}))["grade"] == "unscorable"
    eng = line([5.0, 50.0, 149.8, 150.0], [2.0, 3.0, 5.0, 5.1], [(0.0, 5.0, "undrawn"), (5.0, 149.95, "read"),
                                                               (149.95, 180.0, "undrawn")], affine(0.2, 1e-4))
    assert eng.at([149.95])[0] == pytest.approx(5.075) and np.isnan(eng.at([150.0])[0])
    reader = {"eng": eng, "gaf": line([0.0, 10.0, 150.0, 550.0], 3.0)}
    assert up.q2_rows({"a": reader})[-1]["value"] == "unavailable: Engebretson not read at 150 Ma"
    tie = drawn(IDENT, [10.25], [1.0], [(0, 10, "read"), (10, 10.5, "obscured"), (10.5, 20, "read")])[1]
    assert (tie["points"], tie["ambiguous"], tie["outside"]) == (0, 1, 0)  # midway between two read intervals


def test_gaffin_bridges_exactly_one_missing_column():  # CP-R178
    def gap(x0, x1, status="undrawn"):
        x = [x0 - 2.0, x0, x1, x1 + 2.0]
        return drawn(IDENT, x, [1.0, 2.0, 3.0, 4.0], [(x0 - 2.0, x0, "read"), (x0, x1, status), (x1, x1 + 2.0, "read")],
                     bridge=up.BRIDGES["gaffin_fig4_rate"])[1]["gaps"][0]

    assert [gap(8.0, x1)["bridged"] for x1 in (9.0, 10.0, 11.0)] == [False, True, False]  # 0, 1 and 2 columns missing
    assert gap(8.0, 9.0)["why"] == "0 columns are missing, not one" and gap(8.0, 10.0)["columns"] == 2
    assert gap(8.25, 10.25)["why"] == "its flank columns cannot be identified"
    assert gap(8.0, 16.0, "obscured")["bridged"] and not gap(8.0, 16.5, "obscured")["bridged"]  # 8 px, 8.5 px
    edge = line([538.0, 549.8, 550.2, 562.0], [2.0, 3.0, 5.0, 6.0], [(538.0, 549.8, "read"), (549.8, 550.2, "obscured"),
                (550.2, 562.0, "read")], affine(0.2, 1e-3), bridge=up.BRIDGES["gaffin_fig4_rate"])
    assert np.isnan(edge.at([550.0])[0])  # a 2-px obscured gap, but at 550 Ma


def test_fixed_points_move_with_their_trace():  # CP-R181
    pm = up.PixelMap((0.0, 1.0, -0.02), up.UNIT, (0.0, 0.0, 1.0), up.UNIT)
    y, a = np.array([100.0, 110.0, 130.0]), np.array([0.0, 0.01, 1.0])
    s = up.build(pm, a + 0.02 * y, y, a, y, 2.0, [(0.0, 1.0, "read")])[0]
    m = s.moved("alt")
    assert m.age[1] < m.age[0]  # the alternating move reverses the two youngest ages
    assert (up.denominator(s), up.denominator(m)) == (100.0, 98.0)  # the same point moved, not its neighbour's 112
    mc = up.Owned.of({"a": s})
    assert (up.centre_today({"mc": mc}), up.centre_today({"mc": mc.moved("alt")})) == (100.0, 98.0)
    hidden = line([0.0, 0.2, 0.4, 1.0, 3.0], 0.709, [(0.0, 0.05, "obscured"), (0.05, 3.0, "read")], affine(0.2, 1e-4))
    assert np.isnan(up.centre_today({"mc": up.Owned.of({"a": hidden})}))  # 0 Ma lies in an obscured interval
    held = up.Owned.of({"a": line([0.05, 0.2, 0.4, 1.0, 3.0], [0.708, 0.709, 0.71, 0.711, 0.712], [(0.0, 3.0, "read")],
                                  affine(0.2, 1e-4))})
    right = held.moved("right")
    assert np.isnan(right.at(0.0)[0]) and up.centre_today({"mc": right}) == up.centre_today({"mc": held}) == 0.708
    eng = line([4.9, 5.2, 10.0, 150.0], [1.0, 2.0, 2.0, 2.0], [(0.0, 5.0, "undrawn"), (5.0, 150.0, "read")])
    assert eng.young == 5.0 and up.denominator(eng) == pytest.approx(1.0 + 0.1 / 0.3)  # its value where reading starts
    rows = up.denominator_rows({"a": {"eng": eng}}, np.array([10.0, 150.0]))
    assert float(rows[0]["value"]) > 0.0  # both points that make the denominator move


def test_the_bridge_keeps_every_literal_value():  # CP-R182
    gaf = up.BRIDGES["gaffin_fig4_rate"]
    cov = [(98.0, 100.04, "read"), (100.04, 100.25, "obscured"), (100.25, 102.0, "read")]
    ages, vals = [98.0, 99.95, 100.35, 102.0], [3.0, 3.0, 3.03, 3.03]
    literal, bridged = (line(ages, vals, cov, affine(0.2, 1e-3), bridge=b) for b in (None, gaf))
    assert literal.at([100.0])[0] == bridged.at([100.0])[0] == 3.0  # the held cell, not 3.00375
    assert np.isnan(literal.at([100.1])[0]) and bridged.at([100.1])[0] == pytest.approx(3.0 + 0.03 * 0.15 / 0.4)
    t = np.linspace(98.0, 102.0, 81)
    for mode in up.MODES:
        lm, bm = literal.moved(mode).at(t), bridged.moved(mode).at(t)
        assert np.array_equal(lm[np.isfinite(lm)], bm[np.isfinite(lm)])  # moved alike wherever the literal is read
    gcov = [(0.0, 109.9, "read"), (109.9, 110.1, "obscured"), (110.1, 149.9, "read"), (149.9, 150.1, "obscured"),
            (150.1, 550.0, "read")]
    gages = np.array([0.0, 100.0, 109.8, 110.2, 149.8, 150.2, 200.0, 550.0])
    pm = affine(0.2, 1e-3)
    xy = pixels(pm, gages, np.full(gages.size, 6.0))
    (lit_g, _), (br_g, info) = (up.build(pm, xy[:, 0], xy[:, 1], gages, 6.0, 2.0, gcov, False, b) for b in (None, gaf))
    eng = line([5.0, 100.0, 150.0, 180.0], 2.0, pm=affine(0.15, 1e-3))
    lit = {k: q12_reader(gaf=lit_g, eng=eng) for k in up.READERS}
    br = {k: q12_reader(gaf=br_g, eng=eng) for k in up.READERS}
    a = np.arange(0.0, 601.0)
    tab = {"age": a, "D": np.full(a.shape, 2.0), "U": np.ones(a.shape)}
    grids = up.q2_grids(lit)
    runs, fulls = evaluate(up.q2(tab, grids), lit)
    raw = up.bridged_rows(tab, lit, br, {k: [info | {"curve": "gaffin_fig4_rate"}] for k in up.READERS}, runs, fulls,
                          grids)
    rows = keyed(raw)
    item = "Q2 sensitivity, bridged"
    assert keyed(up.q2_rows(lit))[("Q2", "the 150-Ma join", "claude")]["value"] == (
        "unavailable: Gaffin not read at 150 Ma")
    assert rows[(item, "the 150-Ma join, Gaffin / 3.0", "claude")]["note"] == (
        "sensitivity only: the literal join is unavailable; a bridge supplies Gaffin's rate as recorded")
    d1b = [r for r in raw if "D1(b)" in r["case"]]
    assert d1b and all("rests on a 150-Ma join a bridge supplies: claude's Gaffin as recorded; codex's Gaffin as "
                       "recorded" in r["note"] for r in d1b)
    case = "Engebretson period: control: table D minus Gaffin / 3.0"
    assert rows[(item, "graded ages", case)]["value"] == 15
    assert rows[(f"{item}, shared ages only", "graded ages", case)]["value"] == 13
    assert rows[(f"{item}, added ages only", "graded ages", case)]["note"].endswith("; 150-110 by 40")
    assert all(r["value"] == "0" for r in raw if r["quantity"] == "largest change on the literal ages")
    assert sorted(r["value"] for r in raw if r["quantity"] == "node promoted") == ["110", "110", "150", "150"]
    kcov = [(0.0, 109.9, "read"), (109.9, 110.0, "obscured"), (110.0, 550.0, "read")]  # 110 Ma read, but the 1-px
    kages = np.array([0.0, 100.0, 109.8, 110.05, 110.25, 200.0, 550.0])  # move takes its cell past it
    xy = pixels(pm, kages, np.full(kages.size, 6.0))
    (lit_k, _), (br_k, kinfo) = (up.build(pm, xy[:, 0], xy[:, 1], kages, 6.0, 2.0, kcov, False, b) for b in (None, gaf))
    assert lit_k.at([110.0])[0] == 6.0 and np.isnan(lit_k.moved("right").at([110.0])[0])
    lit = {k: q12_reader(gaf=lit_k) for k in up.READERS}
    grids = up.q2_grids(lit)
    runs, fulls = evaluate(up.q2(tab, grids), lit)
    rows = keyed(up.bridged_rows(tab, lit, {k: q12_reader(gaf=br_k) for k in up.READERS},
                                 {k: [kinfo | {"curve": "gaffin_fig4_rate"}] for k in up.READERS}, runs, fulls, grids))
    kept = rows[(item, "added ages the literal reading loses only to a pixel movement", case)]
    assert (kept["value"], kept["note"]) == (1, "110")  # added, though no node is promoted: reported apart
    assert rows[(f"{item}, added ages only", "graded ages", case)]["value"] == 1
    jcov = [(0.0, 149.9, "read"), (149.9, 150.0, "obscured"), (150.0, 550.0, "read")]  # the literal join is read,
    xy = pixels(pm, kages + 40.0, np.full(kages.size, 6.0))  # but the 1-px move loses it
    (lit_j, _), (br_j, jinfo) = (up.build(pm, xy[:, 0], xy[:, 1], kages + 40.0, 6.0, 2.0, jcov, False, b)
                                 for b in (None, gaf))
    lit = {k: q12_reader(gaf=lit_j, eng=eng) for k in up.READERS}
    grids = up.q2_grids(lit)
    runs, fulls = evaluate(up.q2(tab, grids), lit)
    raw = up.bridged_rows(tab, lit, {k: q12_reader(gaf=br_j, eng=eng) for k in up.READERS},
                          {k: [jinfo | {"curve": "gaffin_fig4_rate"}] for k in up.READERS}, runs, fulls, grids)
    d1b = [r for r in raw if "D1(b)" in r["case"]]
    assert d1b and all("rests on a 150-Ma join a bridge supplies: claude's Gaffin once moved right; codex's Gaffin "
                       "once moved right" in r["note"] for r in d1b)
    assert keyed(raw)[(item, "the 150-Ma join, Gaffin / 3.0", "claude")]["note"] == (
        "the literal join is read as recorded; a bridge supplies Gaffin's rate once moved right")


def test_the_repeat_spread_moves_each_value_by_exactly_the_spread():  # CP-R183
    m0, y0, d, vpp = up.MCARTHUR_MODERN, 100.0, 0.05, 1e-5
    b2 = m0 * d - vpp * (1 + d * y0)
    pm = up.PixelMap((0.0, 1.0, 0.0), up.UNIT, (m0 * (1 + d * y0) - b2 * y0, 0.0, b2), (1.0, 0.0, d))  # nonlinear in y
    flat = up.PixelMap((0.0, 1.0, 0.0), up.UNIT, (m0 + 0.001, 0.0, -vpp), up.UNIT)
    raw = {"mcarthur_fig1_centre": {"a": drawn(pm, [10.0, 20.0], [y0, y0], [(10.0, 20.0, "read")])[0],
                                    "b": drawn(flat, [59.0, 71.0], [100.0, 100.0], [(59.0, 71.0, "read")])[0],
                                    "c": drawn(flat, [59.0, 71.0], [90.0, 90.0], [(59.0, 71.0, "read")])[0]}}
    inp, (spread, n) = up.inputs(raw)
    assert spread == pytest.approx(1e-4) and n == 11
    s = inp["mc"].panels["a"]
    assert s.moved("up").value - s.value == pytest.approx([spread, spread], rel=1e-9)  # was 0.00010909
    assert s.moved("alt").value - s.value == pytest.approx([spread, -spread], rel=1e-9)  # was -0.00009231
    t = np.array([15.0])
    comp = up.Comp("Q4", "McArthur period", "repeat-sensitive", ("mc",), t,
                   lambda i: 1.046 - up.uplift(m0, i["mc"].at(t)), up.TABLE_RMS)
    ev = up.summarise(up.run(comp, {"a": inp, "b": inp}))
    assert ev["P"] == pytest.approx(np.hypot(2 * spread / (m0 - up.R_ZERO), up.TABLE_RMS), rel=1e-9)
    assert round(ev["P"], 5) == 0.0218 and ev["grade"] == "unresolved"  # Codex: 0.02180, unresolved; was 0.02378


def test_a_split_within_the_rounding_limits_nothing():  # CP-R184
    t = np.array([10.0])
    comp = up.Comp("Q4", "McArthur period", "candidate", ("mc",), t, lambda i: i["mc"].at(t), up.TABLE_RMS)
    rn = up.run(comp, {k: {"mc": markers(t, 2 * up.TABLE_RMS + d, 1e-9)} for k, d in (("a", -1e-7), ("b", 1e-7))})
    ev = up.summarise(rn)
    assert set(ev["grades"].values()) == {"consistent", "unresolved"}  # the readers straddle a grade boundary
    name, why = up.limiting_input(ev)
    assert name is None and why.startswith("S: mc is the source of the readers' split, but its part (2e-07) is within")
    assert up.attribution("McArthur period", [ev], [rn], [], {}, None)[0] == "undetermined"


def test_the_baseline_needs_a_difference_on_the_same_ages():  # CP-R185
    a = np.arange(0.0, 601.0)
    tab = {"age": a, "D": np.ones_like(a), "U": np.where(a > 530, 1.1, 1.0)}
    i = q4_reader()
    rows, fulls = q4_rows(tab, {"claude": i, "codex": i})
    cands = [("Q4", "Burke period", f"table U minus f_R, U2({u}), U1(d)") for u in "ab"]  # U2(a) first
    assert [fulls[c]["grade"] for c in cands] == ["consistent", "departs"]  # 530-510 Ma against 550-510 Ma
    assert rows[("Q4", "verdict", "Burke period")]["value"] == "unresolved"
    assert rows[("Q4", "attribution", "Burke period")]["value"] != "the baseline"
    assert ("differ only where their graded ages differ: on the 21 ages all of them grade (530-510) each is "
            "consistent") in rows[("Q4", "attribution, evidence", "Burke period")]["value"]
    burke = up.burke_support({"claude": i, "codex": i})
    runs = {c: up.run(fulls[c]["comp"], {"claude": i, "codex": i}) for c in cands}
    assert up.attribution("Burke period", [fulls[c] for c in cands], [runs[c] for c in cands], ["U2(a), U1(d)"],
                          burke, None)[0] == "control-limited"
    one = {"grade": "consistent", "stats": {}, "comp": up.Comp("Q4", "Burke period", "C", (), np.zeros(1), lambda _: 0)}
    cause, evidence = up.attribution("Burke period", [one], [{}], ["C"], {"holes": np.array([513.0]),
                                                                          "tail": np.zeros(0)}, None)
    assert cause == "control-limited" and ("Burke's line lacks 1 interior (513) and 0 older (none) whole Ma that both "
                                           "readers read: untested, so their effect on the graded ages is "
                                           "undetermined") in evidence


def test_engebretsons_grid_and_exclusions_share_his_drawn_endpoints():  # CP-R186
    pm = up.PixelMap((200.0, -0.2, 0.0), up.UNIT, (3.0, 0.0, -0.001), up.UNIT)  # age runs right to left
    ages = np.array([10.05, 10.2, 20.0, 40.0, 150.0, 175.0])
    eng = up.build(pm, (200.0 - ages) / 0.2, np.full(ages.size, 1000.0), ages, np.full(ages.size, 2.0), 2.0,
                   [(0.0, 10.0, "undrawn"), (10.0, 175.0, "read")])[0]
    assert np.isfinite(eng.at([10.0])[0])  # its half-pixel cell reaches 10 Ma, but its drawn endpoint is 10.05 Ma
    readers = {k: q12_reader(eng=eng) for k in up.READERS}
    grids = up.q2_grids(readers)
    assert list(grids["eng"]) == list(np.arange(150.0, 19.0, -10.0)) and list(grids["overlap"]) == [170.0, 160.0]
    none = {"common": np.zeros(0), "oldest": None, "holes": np.zeros(0), "tail": np.zeros(0)}
    rows = keyed(up.exclusion_rows(readers, none, grids))
    assert rows[("exclusions", "nodes", "Q2: Engebretson nodes younger than claude's youngest drawn age")]["value"] == 2
    gaf = line([0.0, 550.0], 6.0, pm=affine(1.0, 1e-4))
    for end, verdict in ((175.0, "identified"), (155.0, "consistent")):  # the overlap control, then none: 155 Ma
        eng = line([5.0, 5.2, 150.0, end], [1.0, 2.0, 2.0, 4.0], pm=affine(1.0, 1e-4))
        rows, _ = q2_verdict({k: q12_reader(eng=eng, gaf=gaf) for k in "ab"})
        assert rows[("Q2", "verdict, table D", "Gaffin period")]["value"] == verdict


def test_q4_verdicts_carry_each_anchors_q3_status(synthetic, tmp_path):  # CP-R179
    root, tab, _ = synthetic
    readers = readers_of(root)
    burke = up.burke_support(readers)
    comps = up.q4(tab, burke, ["d"], None, False)
    runs, fulls = evaluate(comps, readers)
    for status, verdict in (({"d": "fit"}, "consistent: U2(b), U1(d); U2(a), U1(d)"),
                            ({"d": "not tested"}, ("consistent, conditional on anchors Q3 did not fit: U2(b), U1(d) "
                                                   "(Q3: not tested); U2(a), U1(d) (Q3: not tested)"))):
        rows = keyed(up.q4_verdict_rows(comps, runs, fulls, burke, False, status))
        assert rows[("Q4", "verdict", "McArthur period")]["value"] == verdict
    assert rows[("Q4", "verdict, the carried anchors' Q3 status", "Burke period")]["value"] == "U1(d) not tested"
    copy_readers(root, tmp_path)
    for k in up.READERS:  # Codex's case: no triangle graded, so every anchor goes to Q4 untested
        punch(tmp_path / k, "geocarb2_fig2_bas", "-", [(5.0, 555.0)])
    out = rows_of(tmp_path, tab)
    assert out[("Q3", "carried to Q4", "U1")]["value"] == "(b), (c), (d)"
    for per in ("McArthur period", "Burke period"):
        assert out[("Q4", "verdict", per)]["value"].startswith("consistent, conditional on anchors Q3 did not fit: ")
        assert out[("Q4", "verdict, the carried anchors' Q3 status", per)]["value"] == (
            "U1(b) not tested; U1(c) not tested; U1(d) not tested")


def test_the_format_check_binds_each_digest_to_its_artefact(synthetic, tmp_path):  # CP-R180
    root, _, _ = synthetic

    def variant(name, change):
        d = tmp_path / name
        copy = d / "codex"
        copy.mkdir(parents=True)
        for f in up.SEALED_FILES:
            (copy / f).write_bytes((root / "codex" / f).read_bytes())
        cal = json.loads((copy / "calibration.json").read_text())
        change(cal["pages"])
        (copy / "calibration.json").write_text(json.dumps(cal))
        return up.check_format(copy)

    burke = up.PAGES["burke_p517"]

    def swap(pages):  # Codex's: the PDF's digest where the pixels' belongs, the pixels' under an unrelated name
        pages["burke_p517"]["-"] |= {"decoded_pixel_sha256": burke.pdf_sha256,
                                     "unrelated_crop_sha256": burke.pixels_sha256}

    assert variant("swap", swap)[0] == ["1 declared decoded-pixel digests that are not the manifest's"]
    crop = variant("crop", lambda p: p["burke_p517"]["-"].update(unrelated_crop_sha256="a" * 64))
    assert crop[0] == [] and ("burke_p517: decoded pixels identified by -.decoded_pixel_sha256; source PDF by "
                              "-.pdf_sha256; 1 other digests not checked") in crop[1]
    assert variant("bad", lambda p: p["burke_p517"]["-"].update(pdf_sha256="abc"))[0] == [
        "1 declared page or PDF digests that are not a 64-digit hex string"]
    flag = variant("flag", lambda p: p["burke_p517"]["-"].update(decoded_pixels_sha256_verified=True))
    assert flag[0] == [] and any(s.startswith("burke_p517:") and "1 other digests not checked" in s for s in flag[1])

    def lift(pages):  # one page-level digest serves every panel
        for p in up.MCARTHUR_PANELS:
            del pages["mcarthur_p156"][p]["decoded_pixel_sha256"]
        pages["mcarthur_p156"]["decoded_pixel_sha256"] = up.PAGES["mcarthur_p156"].pixels_sha256

    assert variant("lift", lift)[0] == []
    assert variant("drop", lambda p: p["mcarthur_p156"]["c"].pop("decoded_pixel_sha256"))[0] == [
        "1 pages or panels that declare no decoded-pixel digest"]


def test_the_format_check_reads_a_complete_mapping_as_it_stands(synthetic, tmp_path):  # CP-R187
    root, _, _ = synthetic
    copy_readers(root, tmp_path)
    for k in up.READERS:  # Codex's: every Burke value 0.010 high, which a per-curve offset used to absorb
        lines = (tmp_path / k / "points.csv").read_text().splitlines()
        moved = [",".join(c[:6] + [f"{float(c[6]) + 0.01:.10g}", c[7]]) if c[0] == "burke_fig1_line" else ",".join(c)
                 for c in (r.split(",") for r in lines[1:])]
        (tmp_path / k / "points.csv").write_text("\n".join([lines[0], *moved]) + "\n")
        assert up.check_format(tmp_path / k)[0] == [
            "1 pages or panels whose recorded ages or values depart from the reader's own mapping by more than 0.5 px"]
    said = up.check_format(root / "claude")[1]
    assert any(s.startswith("geocarb2_p63 -: recorded ages and values within") and "common tick offset" in s
               for s in said)
    assert any(s.startswith("burke_p517 -: recorded ages and values within") and s.endswith("with no offset")
               for s in said)


def test_a_control_limit_leads_and_a_reference_cause_needs_a_new_verdict():  # CP-R188
    a = np.arange(0.0, 601.0)
    i = q4_reader()  # flat: the candidates and both native controls fit, and the common reference moves Burke
    rows, _ = q4_rows({"age": a, "D": np.ones_like(a), "U": np.ones_like(a)}, {"claude": i, "codex": i})
    per = "Burke period"
    assert rows[("Q4", "verdict", per)]["value"] == "unresolved"
    assert rows[("Q4", "attribution", per)]["value"] == "control-limited"  # was "the references"
    evidence = rows[("Q4", "attribution, evidence", per)]["value"].split(" | ")
    assert evidence == ["control-limited: U2(b), U1(d); U2(a), U1(d)",
                        ("on the common reference: U2(b), U1(d) consistent natively, departs there; U2(a), U1(d) "
                         "consistent natively, departs there; the period's verdict there: departs")]
    one = {"grade": "departs", "stats": {}, "comp": up.Comp("Q4", per, "C", (), np.zeros(1), lambda _: 0)}
    none = {"holes": np.zeros(0), "tail": np.zeros(0)}
    moved = [("U2(b), U1(d)", "unresolved", "departs")]
    assert up.attribution(per, [one], [{}], [], none, ("departs", moved))[0] == "the references"
    assert up.attribution(per, [one], [{}], [], none, ("unresolved", moved))[0] == "undetermined"  # a grade, not
    assert up.attribution(per, [one], [{}], ["C"], none, ("departs", moved))[0] == "control-limited"  # the verdict


def test_burkes_missing_ages_need_an_empty_record_and_a_usable_baseline():  # CP-R189
    a = np.arange(0.0, 601.0)
    reader = q4_reader()
    reader["fG"] = markers(np.arange(0.0, 570.0, 10.0), 1.0, 1e-6)  # no 570-Ma node: no baseline under U2(b)
    tab = {"age": a, "D": 1.0 + 0.4 * np.sin(a / 40.0) ** 2, "U": np.ones_like(a)}
    tab["U"] = up.uplift(up.b_curve(reader, "a", "d", up.MCARTHUR_MODERN, tab)[0](a), up.MCARTHUR_MODERN)
    ages = np.arange(510.0, 550.0)
    dots = [(t - 0.02, t + 0.02, "read") for t in ages]  # each age read alone, so a 1-px move loses it
    lost = "none: the period is unscorable (no candidate keeps a graded age)"
    out = {}
    for name, points, cover, cause in (("40", ages, dots, lost),
                                       ("41", np.r_[ages, 549.7, 550.3], [*dots, (549.66, 550.34, "read")], lost),
                                       ("none", None, None, "Burke's missing ages")):
        bk = up.empty(False) if points is None else line(points, up.MCARTHUR_MODERN, cover, affine(0.25, 2.25e-6))
        rows, _ = q4_rows(tab, {"claude": reader | {"bk": bk}, "codex": reader | {"bk": bk}})
        assert rows[("Q4", "verdict", "McArthur period")]["value"].startswith("consistent")
        assert rows[("Q4", "verdict", "Burke period")]["value"] == "unscorable"
        assert rows[("Q4", "attribution", "Burke period")]["value"] == cause  # the 41st age changes nothing
        out[name] = rows[("Q4", "attribution, evidence", "Burke period")]["value"]
    assert out["40"].split(" | ") == [
        "Burke's line: both readers read 40 whole Ma (549-510); 0 interior and 1 older are untested",
        ("U2(b), U1(d): 40 whole Ma (549-510); 0 lack Burke's line, 40 lack the forcing (549-510), 0 are lost to a "
         "pixel movement"),
        ("U2(a), U1(d): 21 whole Ma (530-510); 0 lack Burke's line, 0 lack the forcing, 21 are lost to a pixel "
         "movement (530-510)")]
    assert out["none"] == ("McArthur's period is resolved; the readers share no Burke age in 510-550 Ma; the baseline "
                           "B is supported through every pixel movement at 21 of 21 whole Ma under U2(a), U1(d) "
                           "(530-510)")
    blank = {"common": np.zeros(0), "oldest": None, "holes": np.zeros(0), "tail": up.whole(510, 550)}
    base = up.Comp("Q4", "Burke period", "baseline: B alone where Burke's line would be graded, U2(a), U1(d)", (),
                   up.whole(510, 530), lambda i: 0.0, role="baseline")
    assert up.unscorable_rows("Burke period", [base], {}, {base.key: {"n": 0}}, blank, True)[0]["value"] == (
        "none: the period is unscorable (no Burke age that both readers read; no candidate's baseline B is supported "
        "where Burke's line would be graded)")


def test_an_endpoint_outside_its_interval_takes_the_supported_boundary():  # CP-R190
    pm = up.PixelMap((200.2, -0.5, 0.0), up.UNIT, (0.0, 0.0, 0.01), up.UNIT)  # Codex's: age runs right to left
    x = np.r_[390.0, np.arange(381.0, 98.0, -1.0)]
    y = np.where(x == 390.0, 200.0, 300.0)
    age, value = pm(x, y)
    eng = up.build(pm, x, y, age, value, 2.0, [(0.0, 5.0, "undrawn"), (5.0, 5.1, "read"), (5.1, 9.7, "obscured"),
                                               (9.7, 150.7, "read")])[0]
    assert age[0] > 5.1 and (eng.young, up.denominator(eng)) == (5.0, 2.0)  # one point, outside its island
    assert eng.old == pytest.approx(150.7)  # the oldest point lies inside its interval and stays
    readers = {k: {"eng": eng} for k in up.READERS}
    tab = {"age": np.arange(551.0), "D": np.full(551, 1.5), "U": np.ones(551)}
    comp = next(c for c in up.q2(tab, up.q2_grids(readers))
                if c.case == "table D minus Engebretson / its youngest drawn rate")
    ev = up.summarise(up.run(comp, readers))
    assert (ev["n"], ev["grade"]) == (15, "consistent")  # was no graded node: no denominator
    old = line([150.0, 160.0, 189.8], 1.0, [(150.0, 160.0, "read"), (160.0, 189.9, "obscured"),
                                           (189.9, 190.0, "read")], affine(0.5, 0.01))
    assert old.old == 190.0 and old.at([190.0])[0] == pytest.approx(1.0)  # the mirror at the oldest end


def test_a_flank_column_is_identified_inclusively_at_any_number():  # CP-R192
    pm = up.PixelMap((0.0, 1.0, 0.0), up.UNIT, (0.0, 0.0, 1.0), up.UNIT)
    assert [up.flank_columns(pm, [c + 0.01, c + 2.01], [1.0, 1.0]) for c in (8, 12, 100, 1000)] == [2, 2, 2, 2]
    assert up.flank_columns(pm, [100.011, 102.011], [1.0, 1.0]) is None


def test_no_bridge_supplies_550_ma_even_once_moved():  # CP-R195
    cov = [(549.1, 549.78, "read"), (549.78, 549.9, "obscured"), (549.9, 550.0, "read")]
    literal, bridged = (line([549.15, 549.75, 549.95, 550.0], [3.0, 3.0, 4.0, 4.0], cov, affine(0.2, 0.01), bridge=b)
                        for b in (None, up.BRIDGES["gaffin_fig4_rate"]))
    t = np.array([550.0])
    assert bridged.fills and literal.at(t)[0] == bridged.at(t)[0] == 4.0  # the gap qualifies; 550 Ma is read
    assert np.isnan(bridged.moved("right").at(t)[0])  # was 3.25 from the moved bridge
    assert bridged.moved("right").at([549.97])[0] == pytest.approx(3.1)  # which still fills short of 550 Ma
    comp = up.Comp("Q2", "Gaffin period", "550 Ma", ("gaf",), t, lambda i: 4.0 / 3.0 - up.gn(i, t))
    assert [up.summarise(up.run(comp, {k: {"gaf": s} for k in up.READERS}))["n"] for s in (literal, bridged)] == [0, 0]


def test_a_join_with_two_dependencies_names_each():  # CP-R196
    def pair(rate, tail, edge, bridge):
        ages = [5.0, 100.0, 148.5, 149.78, tail, 151.0, 170.0, 195.0]
        cov = [(5.0, 149.9, "read"), (149.9, edge, "obscured"), (edge, 195.0, "read")]
        return tuple(line(ages, rate, cov, affine(0.2, 0.01), bridge=b) for b in (None, bridge))

    eng = pair(2.0, 150.24, 150.1, up.BRIDGES["engebretson_fig5_subduction"])  # unread at 150 Ma as recorded
    gaf = pair(3.0, 150.04, 150.0, up.BRIDGES["gaffin_fig4_rate"])  # read there, lost once moved right
    literal, bridged = ({k: {"eng": eng[j], "gaf": gaf[j]} for k in up.READERS} for j in (0, 1))
    item = "Q2 sensitivity, bridged"
    rows = keyed(up.q2_rows(bridged, item, literal))
    assert rows[(item, "the 150-Ma join, step (Gaffin minus Engebretson)", "claude")]["note"] == (
        "sensitivity only: the literal join is unavailable; a bridge supplies Engebretson's rate as recorded and "
        "Gaffin's rate once moved right")


def test_a_repeat_spread_no_finite_move_attains_fails():  # CP-R197
    pm = up.PixelMap((0.0, 1.0, 0.0), up.UNIT, (0.0, 0.0, 1.0), (1.0, 0.0, 1.0), "rational")  # value y / (1 + y)
    x, y = np.array([10.0]), np.array([1.0])  # value 0.5, against the map's asymptote of 1
    with pytest.raises(up.FormatError, match="cannot attain the repeat spread"):
        up.spread_px(pm, x, y, 0.5)
    assert all(np.isfinite(m).all() and m[0] > 0.0 for m in up.spread_px(pm, x, y, 0.1))


def test_the_references_need_the_verdict_on_the_common_reference_to_change():  # CP-R188, both branches
    a = np.arange(0.0, 601.0)
    reader = q4_reader(bk_value=up.MCARTHUR_MODERN - up.SRM987_SHIFT)  # Burke one reference shift low
    reader["fG"] = markers(np.arange(0.0, 570.0, 10.0), 1.0, 1e-6)  # U2(b) unscorable, U2(a) departs: unresolved
    per, out = "Burke period", {}
    for name, d in (("shaped", 1.0 + 0.4 * np.sin(a / 40.0) ** 2), ("flat", np.ones_like(a))):
        tab = {"age": a, "D": d, "U": np.ones_like(a)}
        tab["U"] = up.uplift(up.b_curve(reader, "a", "d", up.MCARTHUR_MODERN, tab)[0](a), up.MCARTHUR_MODERN)
        rows, fulls = q4_rows(tab, {"claude": reader, "codex": reader})
        assert rows[("Q4", "verdict", per)]["value"] == "unresolved"
        assert fulls[("Q4", per, "beside: Burke on the common reference, U2(a), U1(d)")]["grade"] == "consistent"
        out[name] = (rows[("Q4", "attribution", per)]["value"], rows[("Q4", "attribution, evidence", per)]["value"])
        common_control = fulls[("Q4", per, "beside: control U2(a): B held at m0, Burke on the common reference")]
        assert common_control["grade"] == ("departs" if name == "shaped" else "consistent")
    assert out["shaped"][0] == "the references"  # the period is consistent there, with both controls departing
    assert ("U2(a), U1(d) departs natively, consistent there; the period's verdict there: consistent"
            in out["shaped"][1])
    assert out["flat"][0] == "undetermined"  # consistent there, but its controls fit too: the verdict is unchanged
    assert "the period's verdict there: unresolved" in out["flat"][1]


def test_the_committed_sealed_sets_are_the_posted_ones_and_give_the_committed_scores(tmp_path):  # CP-R171, R172
    files = up.sealed_files(up.TRACE_DIR, up.SEALS)  # the six SHA-256 of messages 4268 and 4271
    assert sorted(files) == sorted(up.READERS)
    assert all(up.check_format(up.TRACE_DIR / k)[0] == [] for k in up.READERS)
    assert up.write(up.score(), tmp_path / "upstream.csv").read_bytes() == up.OUT.read_bytes()


# Post hoc (CP-R204): the uplift test with U1(a), run after the reveal and reported apart.

def posthoc_rows(tab, reader):
    readers = {"claude": reader, "codex": reader}
    comps = ph.q4(tab, up.burke_support(readers))
    runs, fulls = evaluate(comps, readers)
    return keyed(ph.verdict_rows(comps, runs, fulls)), fulls


def test_the_post_hoc_uplift_test_grades_the_raw_forcing_then_the_normalised_one():  # CP-R204
    a = np.arange(0.0, 601.0)
    i = q4_reader()  # f_G = 1, and McArthur and Burke both at 0.709175
    tab = {"age": a, "D": np.ones_like(a), "U": np.ones_like(a)}
    b0 = ph.b_today(i, "b", tab)
    assert b0 == pytest.approx(up.equilibrium(1.0), abs=1e-9)  # a flat forcing leaves U1(a) at its equilibrium
    tab["U"] = np.full_like(a, ph.present(i, "b", tab))  # COPSE's U made from U1(a)'s raw uplift
    assert tab["U"][0] == pytest.approx(1.0 - 2.0 * (b0 - up.MCARTHUR_MODERN) / (b0 - 0.7))
    rows, _ = posthoc_rows(tab, i)
    for per in ("McArthur period", "Burke period"):
        case = f"{per}, U2(b)"
        assert rows[(ph.RAW, "verdict", case)]["value"] == "consistent"  # U = 1 and B at 0.709175 both depart
        assert rows[(ph.NORM, "verdict", case)]["value"] == "departs"  # divided by itself, f_R is 1 throughout
        assert rows[(ph.RAW, "B held at its own B(0), beside the verdict", case)]["value"].startswith(
            "consistent on the")  # B never varies here, so holding it adds nothing
    moved = i | {"fG": i["fG"].moved("up")}
    assert ph.present(moved, "b", tab) != ph.present(i, "b", tab)  # the denominator follows each reader's movement


def test_the_constant_b_control_shows_what_bs_variation_adds():  # CP-R204
    a = np.arange(0.0, 601.0)
    n = np.arange(570.0, -1.0, -10.0)
    i = q4_reader()
    i["fG"] = markers(n, 1.0 + 0.5 * np.sin(n / 40.0) ** 2, 1e-4)
    tab = {"age": a, "D": np.ones_like(a), "U": np.ones_like(a)}
    tab["U"] = up.uplift(ph.baseline(i, "b", tab)(a), up.m_curve(i, a))
    rows, fulls = posthoc_rows(tab, i)
    case = "McArthur period, U2(b)"
    assert rows[(ph.RAW, "verdict", case)]["value"] == "consistent"
    assert rows[(ph.RAW, "B held at its own B(0), beside the verdict", case)]["value"].startswith("departs on the")
    instant = "beside: B as the instantaneous equilibrium at each age (CP-R202), U2(b)"
    beside = fulls[(ph.RAW, "McArthur period", instant)]
    assert beside["n"] == 509 and beside["grade"] in ("consistent", "unresolved", "departs")


def test_the_post_hoc_q3_control_and_the_shapes_of_the_anchors():  # CP-R202
    a = np.arange(0.0, 601.0)
    n = np.arange(570.0, -1.0, -10.0)
    i = q4_reader()
    f = 1.0 + 0.3 * np.sin(n / 60.0) ** 2
    i["fG"] = markers(n, f, 1e-4)
    i["tri"] = markers(n, up.equilibrium(f))  # triangles drawn at the instantaneous equilibrium
    tab = {"age": a, "D": np.ones_like(a), "U": np.ones_like(a)}
    comp = ph.q3(tab)[0]
    ev = up.summarise(up.run(comp, {"claude": i, "codex": i}))
    assert ev["n"] == 55 and ev["grade"] == "consistent" and max(s["rms"] for s in ev["stats"].values()) < 1e-6
    rows = keyed(ph.level_rows({"claude": i, "codex": i}, tab))
    shape = rows[(ph.Q3, "RMS with the mean residual removed, claude", f"550-10 Ma: {comp.case}")]
    assert float(shape["value"]) < 1e-6 and shape["note"].endswith("on 55 nodes; descriptive")


def test_the_post_hoc_table_runs_end_to_end(synthetic):
    root, tab, _ = synthetic
    out = keyed(ph.posthoc({k: {f: (root / k / f).read_bytes() for f in up.SEALED_FILES} for k in up.READERS}, tab))
    held = "B held at its own B(0), beside the verdict"
    assert {k[1] for k in out if k[0] == ph.RAW} >= {"verdict", "graded ages", held}
    assert (ph.NORM, "verdict", "Burke period, U2(a)") in out
    assert ("Q4 post hoc, the present", "raw uplift at 0 Ma, eq. 16 with B(0) and 0.709175",
            "codex: U2(b), U1(a)") in out
    assert ph.main(["extra"]) == 2


def test_the_committed_post_hoc_table_regenerates(tmp_path):  # CP-R204: from the sealed sets, apart from upstream.csv
    rows = ph.posthoc(up.sealed_files(up.TRACE_DIR, up.SEALS))
    assert up.write(rows, tmp_path / "upstream_posthoc.csv").read_bytes() == ph.OUT.read_bytes()


def test_the_committed_descriptive_table_regenerates(tmp_path):  # CP-R201 to R210: the page's post-review numbers
    rows = cd.descriptive(up.sealed_files(up.TRACE_DIR, up.SEALS))
    assert up.write(rows, tmp_path / "upstream_descriptive.csv").read_bytes() == cd.OUT.read_bytes()
    assert cd.main(["extra"]) == 2
