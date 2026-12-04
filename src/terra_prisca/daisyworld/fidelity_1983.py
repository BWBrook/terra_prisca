"""Score the reconstruction against the published Figs 1 and 2 of Watson & Lovelock (1983).

    uv run python -m terra_prisca.daisyworld.fidelity_1983 [PATH_TO_PDF]

The PDF defaults to local/sources/watson_lovelock_1983.pdf. The CSVs go to
models/daisyworld/fidelity/ and the overlays, which show the scan, to the
gitignored local/fidelity/.

Needs the 6-page scan of the paper (Tellus 35B, 284-289) with SHA-256 below, which
is not redistributed here; see models/daisyworld/README.md for where to obtain it.
Pages 4-5 are rendered at 300 dpi with poppler's pdftoppm, and each panel is
calibrated from its own tick marks.

Two scores are reported per panel:
- ink distance: for densely resampled points along each model curve that the paper
  plots, the distance to the nearest dark pixel of the scan, in pixels
  (1 px ~ 0.0017 in L, ~0.36 % area, ~0.25 deg C). Any ink counts, so zero-area
  stretches score perfectly by following the axis: a null row (an all-zero
  population) shows this per panel, and area curves are also scored on their
  occupied branch (area > 5 %) alone. Even that subset is a one-way nearest-ink
  score, not a match to an identified printed curve;
- transitions: luminosities of vertical jumps in the scan's area panel versus
  those in the reconstruction. They are transitions under the 0.01 reseeding
  protocol, not necessarily mathematical bifurcations.

A third score identifies each printed curve (board thread 203). Every solid
curve is traced from a seed read off the scan, never from model output, with
the dotted lifeless line, specks, lettering and the hand marks on Fig. 1b
removed. The traces are written to wl1983_printed_curves.csv. Each reading in
`readings_1983` is then scored on each traced curve by its column error in data
units (area %, deg C) and by the distance from the trace to the model curve in
pixels. A curve is compared only over luminosities the reading computed. Area
within 5 % of the axis is not traced, because it lies on the printed axis. Each trace
starts and ends where the stroke of a printed jump thins to the line. The hot
temperature branches after the collapses of Figs 1c, 1d and 2 are traced as separate
segments and also scored joined to the regulated segment before them ("both
segments"). wl1983_common_support.csv scores each group of compared readings on the
columns all of them keep, with and without the columns between each printed
transition and the readings' own.
"""

from __future__ import annotations

import csv
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import distance_transform_edt

from .wl1983 import EXPERIMENTS, hysteresis_sweep, lifeless_temperature

SCAN_SHA256 = "85b32bb0fa9e9314caaea4b4413fb6008c4eb10c7f29c9b1a7dc49333d3fef8f"
INK = 0.55
OCCUPIED_PCT = 5.0

# Panel frames in the 300-dpi renderings: page, inner y-axis x, right frame x, top
# frame y, area/temperature separator y (area 0), x-axis y (0 deg C).
PANELS = {
    "fig1a_neutral": (4, 195.0, 922.0, 495.5, 736.5, 1013.0),
    "fig1b_black": (4, 1178.5, 1903.0, 489.5, 735.0, 1014.0),
    "fig1c_white": (4, 192.5, 919.5, 1147.0, 1379.0, 1649.5),
    "fig1d_both": (4, 1170.5, 1894.0, 1143.0, 1376.5, 1648.0),
    "fig2_cloud": (5, 625.5, 1348.5, 482.5, 729.0, 1011.0),
}
# Which sweep directions each published panel shows (Fig. 1c alone shows decreasing L).
DIRECTIONS = {k: ("up",) for k in PANELS} | {"fig1c_white": ("up", "down")}


def _runs(mask: np.ndarray, gap: int = 2) -> np.ndarray:
    idx = np.flatnonzero(mask)
    if idx.size == 0:
        return np.array([])
    breaks = np.flatnonzero(np.diff(idx) > gap)
    starts = np.r_[idx[0], idx[breaks + 1]]
    ends = np.r_[idx[breaks], idx[-1]]
    return (starts + ends) / 2.0


def calibrate(ink: np.ndarray, frame: tuple) -> dict:
    _, xi, xr, ytop, ysep, yax = frame
    best = None
    for y0, y1 in ((yax - 11, yax - 7), (yax + 7, yax + 11), (yax - 8, yax - 5), (yax + 5, yax + 8)):
        tx = _runs(ink[int(y0):int(y1), int(xi) + 8:int(xr) - 5].any(axis=0)) + int(xi) + 8
        if tx.size < 5:
            continue
        d = np.median(np.diff(tx))
        k = np.round((tx - xi) / d)
        keep = np.abs((tx - xi) / d - k) < 0.12
        if best is None or keep.sum() > best[0]:
            best = (keep.sum(), tx[keep], k[keep])
    _, tx, k = best
    lum_a, lum_b = np.polyfit(tx, 0.5 + 0.1 * k, 1)  # inner axis is L = 0.5, ticks every 0.1
    ty = _runs(ink[int(ytop) + 4:int(yax) + 3, int(xi) + 4:int(xi) + 8].any(axis=1)) + int(ytop) + 4
    area_px = np.median(np.diff(ty[(ty > ytop + 5) & (ty < ysep - 3)]))  # ticks every 10 %
    temp_px = np.median(np.diff(ty[(ty > ysep + 3) & (ty < yax - 3)]))  # ticks every 10 deg C
    return {"x": lambda lum: (np.asarray(lum) - lum_b) / lum_a,
            "lum": lambda x: lum_a * np.asarray(x) + lum_b,
            "y_area": lambda pct: ysep - np.asarray(pct) / 10.0 * area_px,
            "y_temp": lambda t: yax - np.asarray(t) / 10.0 * temp_px,
            "n_ticks": int(len(tx))}


def _resample(x: np.ndarray, y: np.ndarray, spacing: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    seg = np.hypot(np.diff(x), np.diff(y))
    s = np.r_[0.0, np.cumsum(seg)]
    t = np.arange(0.0, s[-1], spacing)
    return np.interp(t, s, x), np.interp(t, s, y)


def model_curves(name: str, up: dict, down: dict, cal: dict) -> list[tuple[str, np.ndarray, np.ndarray]]:
    p = EXPERIMENTS[name]
    curves = []
    for direction in DIRECTIONS[name]:
        r = up if direction == "up" else down
        o = np.argsort(r["lum"]) if direction == "down" else slice(None)
        lum = r["lum"][o]
        x = cal["x"](lum)
        if p.white:
            curves.append((f"{direction} area white", x, cal["y_area"](100 * r["a_w"][o])))
        if p.black:
            curves.append((f"{direction} area black", x, cal["y_area"](100 * r["a_b"][o])))
        curves.append((f"{direction} temperature", x, cal["y_temp"](r["t_e"][o])))
    return curves


def scan_jumps(ink: np.ndarray, frame: tuple, cal: dict, heights=(8.0, 25.0, 50.0), tol_px: float = 14.0) -> list[float]:
    """Luminosities of near-vertical strokes: ink crossings at every one of `heights`
    (area %) lying within tol_px of each other horizontally. Lettering is too short
    to span 8-50 %, and sloping curves cross the three heights far apart."""
    _, xi, xr, *_ = frame
    lo, hi = int(xi) + 6, int(xr) - 6
    crossings = [_runs(ink[int(round(float(cal["y_area"](h)))), lo:hi]) + lo for h in heights]
    jumps = []
    for x0 in crossings[0]:
        xs = [x0]
        for c in crossings[1:]:
            near = c[np.abs(c - x0) <= tol_px] if c.size else c
            if near.size == 0:
                break
            xs.append(near[np.argmin(np.abs(near - x0))])
        else:
            jumps.append(float(cal["lum"](np.mean(xs))))
    return jumps


def model_jumps(r: dict, min_jump: float = 0.15) -> list[float]:
    total = r["a_w"] + r["a_b"]
    i = np.flatnonzero(np.abs(np.diff(total)) > min_jump)
    return [float((r["lum"][j] + r["lum"][j + 1]) / 2) for j in i]


# Identified curves: (label, sub-panel, seed (x, y) in 300-dpi pixels read off the
# scan, sweep direction the printed arrows or caption give). In Fig. 1c the arrows
# put the area curve and the lower temperature curve on the increasing sweep and
# the upper temperature curve on the decreasing one.
TRACES = {
    "fig1a_neutral": [("area", "area", (500, 545), "up"), ("temperature", "temp", (600, 858), "up")],
    "fig1b_black": [("area black", "area", (1400, 607), "up"), ("temperature", "temp", (1700, 810), "up")],
    "fig1c_white": [("area white", "area", (500, 1285), "up"),
                    ("temperature, lower", "temp", (750, 1566), "up"),
                    ("temperature, upper", "temp", (750, 1437), "down"),
                    ("temperature, after collapse", "temp", (870, 1395), "up")],
    "fig1d_both": [("area black", "area", (1350, 1225), "up"), ("area white", "area", (1600, 1216), "up"),
                   ("temperature", "temp", (1500, 1560), "up"),
                   ("temperature, after collapse", "temp", (1840, 1395), "up")],
    "fig2_cloud": [("area black", "area", (1000, 563), "up"), ("temperature", "temp", (1100, 978), "up"),
                   ("temperature, after collapse", "temp", (1287, 752), "up")],
}
# Every trace starts and ends where the vertical stroke of a jump thins to the line: the
# columns at either end whose ink run is taller than JUMP_RUN_PX (the line itself is 3-5 px
# thick) hold the stroke as well, and the tracker's value there is the run's midpoint,
# pulled into the stroke, or above 14 px its own extrapolation, so neither measures the
# curve. Such columns occur only at the ends that meet a printed jump (review #4436 on
# board thread 203; until then only the hot branches were trimmed). Inside a trace, tall
# runs also mark steep stretches and crossings, which are kept.
JUMP_RUN_PX = 8
# The hot temperature branches after the collapses of Figs 1c, 1d and 2, traced from their
# own seeds (reviews #4405, #4420 and, for Fig. 1c, #4436), with the segment each is joined
# to ("both segments"). Each starts after the stroke of the printed collapse left of its
# seed: after the last tall column within STROKE_REACH in L of that transition. In Fig. 1c
# the hot line continues left of the stroke as the decreasing sweep's upper branch, which
# is traced on its own.
AFTER_JUMP = {("fig1c_white", "temperature, after collapse"): "temperature, lower",
              ("fig1d_both", "temperature, after collapse"): "temperature",
              ("fig2_cloud", "temperature, after collapse"): "temperature"}
STROKE_REACH = 0.02
# Lettering, and the hand-drawn line and marks on Fig. 1b: (x0, x1, y0, y1).
EXCLUDE = {
    "fig1a_neutral": [],
    "fig1b_black": [(1268, 1530, 520, 546), (1265, 1362, 603, 643), (1545, 1615, 765, 795)],
    "fig1c_white": [(805, 905, 1262, 1290)],
    "fig1d_both": [(1260, 1355, 1258, 1290), (1630, 1730, 1258, 1290)],
    "fig2_cloud": [(1070, 1165, 600, 630)],
}
SPECK_PX = 10  # components no larger than this in either direction are dots or specks


def _clean(ink: np.ndarray, box: tuple, exclude: list) -> np.ndarray:
    from scipy import ndimage

    x0, x1, y0, y1 = box
    mask = np.zeros_like(ink)
    mask[y0:y1, x0:x1] = ink[y0:y1, x0:x1]
    for ex0, ex1, ey0, ey1 in exclude:
        mask[ey0:ey1, ex0:ex1] = False
    labels, _ = ndimage.label(mask, structure=np.ones((3, 3)))
    for i, sl in enumerate(ndimage.find_objects(labels), start=1):
        if max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) <= SPECK_PX:
            mask[labels == i] = False
    return mask


def _run_height(col: np.ndarray, y: float) -> int:
    """Height of the ink run through row y of one column (0 if y is not on ink)."""
    y = int(round(y))
    if not col[y]:
        return 0
    a = b = y
    while a > 0 and col[a - 1]:
        a -= 1
    while b < len(col) - 1 and col[b + 1]:
        b += 1
    return b - a + 1


def trace_panel(ink: np.ndarray, name: str, cal: dict, printed: list[float]) -> list[dict]:
    """The identified curves of one panel; `printed` holds the scan's transitions (scan_jumps)."""
    from terra_prisca.budyko_sellers.digitise import track

    _, xi, xr, ytop, ysep, yax = PANELS[name]
    area_px = float(cal["y_area"](0.0) - cal["y_area"](10.0))
    boxes = {"area": (int(xi) + 14, int(xr) - 10, int(ytop) + 8, int(round(ysep - OCCUPIED_PCT / 10 * area_px))),
             "temp": (int(xi) + 14, int(xr) - 10, int(ysep) + 12, int(yax) - 12)}
    out = []
    for label, sub, (sx, sy), direction in TRACES[name]:
        mask = _clean(ink, boxes[sub], EXCLUDE[name])
        ys = np.flatnonzero(mask[:, sx])
        ys = ys[np.abs(ys - sy) <= 12]
        if ys.size == 0:
            raise ValueError(f"{name} {label}: no ink within 12 px of the seed {(sx, sy)}")
        pts = track(mask, boxes[sub], (sx, int(ys[np.argmin(np.abs(ys - sy))])))
        tall = np.array([_run_height(mask[:, int(x)], y) > JUMP_RUN_PX for x, y in pts])
        if (name, label) in AFTER_JUMP:
            collapse = max(v for v in printed if v < float(cal["lum"](sx)))
            near = np.flatnonzero(tall & (np.abs(cal["lum"](pts[:, 0]) - collapse) <= STROKE_REACH))
            start = int(near[-1]) + 1 if near.size else 0
            pts, tall = pts[start:], tall[start:]
        lo, hi = 0, len(pts)
        while lo < hi and tall[lo]:
            lo += 1
        while hi > lo and tall[hi - 1]:
            hi -= 1
        pts = pts[lo:hi]
        lum = cal["lum"](pts[:, 0])
        if sub == "area":
            value = (float(cal["y_area"](0.0)) - pts[:, 1]) / area_px * 10.0
        else:
            temp_px = float(cal["y_temp"](0.0) - cal["y_temp"](10.0))
            value = (float(cal["y_temp"](0.0)) - pts[:, 1]) / temp_px * 10.0
        out.append({"panel": name, "curve": label, "sub": sub, "direction": direction,
                    "px": pts, "lum": lum, "value": value})
    return out


def _model_branch(r: dict, label: str, sub: str) -> tuple[np.ndarray, np.ndarray]:
    o = np.argsort(r["lum"], kind="stable")
    if sub == "temp":
        v = r["t_e"]
    elif "white" in label:
        v = 100 * r["a_w"]
    elif "black" in label:
        v = 100 * r["a_b"]
    else:  # Fig. 1a's single neutral species is stored as black
        v = 100 * (r["a_w"] + r["a_b"])
    return r["lum"][o], v[o]


# A change of more than 5 (% area or deg C) per 0.002 in L, the faithful grid, is a jump. As
# a slope it also applies to the stepped hypotheses on their grid of 0.01, whose steep but
# continuous rises it leaves alone.
JUMP_SLOPE = 5.0 / 0.002
AREA_CUT_CHECK = 10.0  # second area cut, a sensitivity check on the 5 % mask (review DWP-8)


def column_errors(tr: dict, up: dict, down: dict, continuous: bool = False) -> tuple:
    """Traced value minus the reading at every traced column, which columns the reading
    covers, and which of those fall inside one of its jumps (see score_trace)."""
    lum_m, v_m = _model_branch(up if tr["direction"] == "up" else down, tr["curve"], tr["sub"])
    covered = (tr["lum"] >= lum_m[0]) & (tr["lum"] <= lum_m[-1])
    k = np.clip(np.searchsorted(lum_m, tr["lum"]), 1, len(lum_m) - 1)
    steep = np.abs(v_m[k] - v_m[k - 1]) > JUMP_SLOPE * (lum_m[k] - lum_m[k - 1])
    in_jump = covered & steep & (tr["lum"] > lum_m[k - 1]) & (tr["lum"] < lum_m[k]) & (not continuous)
    return tr["value"] - np.interp(tr["lum"], lum_m, v_m), covered, in_jump, (lum_m, v_m)


def score_trace(tr: dict, up: dict, down: dict, cal: dict, continuous: bool = False) -> dict:
    """Column error and ink-to-model distance of one trace against one reading.

    Printed columns that fall between two luminosities of the reading across which it
    jumps (by more than JUMP_SLOPE) are left out of the column error and counted in `in_jump`: the reading does
    not say where in that interval the jump lies (review DWP-2). The pixel distance
    keeps the jump as a vertical segment of the drawn curve. A continuous reading (the
    ramps, reported on a fine grid) has no jumps, however steep its rise."""
    from scipy.spatial import cKDTree

    from terra_prisca.budyko_sellers.digitise import densify

    err, covered, in_jump, (lum_m, v_m) = column_errors(tr, up, down, continuous)
    keep = covered & ~in_jump
    err = err[keep]
    cut = tr["value"][keep] >= AREA_CUT_CHECK if tr["sub"] == "area" else np.zeros(err.size, dtype=bool)
    y = cal["y_area"](v_m) if tr["sub"] == "area" else cal["y_temp"](v_m)
    poly = np.column_stack([cal["x"](lum_m), y])
    d = cKDTree(densify(poly)).query(tr["px"][covered])[0]

    def r3(v):
        return round(float(v), 3)

    return {"columns": int(keep.sum()), "uncovered": int((~covered).sum()), "in_jump": int(in_jump.sum()),
            "rmse": r3(np.sqrt(np.mean(err ** 2))) if err.size else "",
            "median_abs": r3(np.median(np.abs(err))) if err.size else "",
            "max_abs": r3(np.max(np.abs(err))) if err.size else "",
            "rmse_area_above_10": r3(np.sqrt(np.mean(err[cut] ** 2))) if cut.any() else "",
            "ink_to_model_median_px": round(float(np.median(d)), 2) if d.size else "",
            "ink_to_model_p95_px": round(float(np.percentile(d, 95)), 2) if d.size else ""}


# Like-for-like comparisons (review #4405, #4406). Each group of readings is scored on the
# traced columns that every reading in the group keeps (covered, and not inside one of its
# jumps), so a ranking never rests on different columns. The away-from-transitions score
# also drops, for every reading in the group, the columns between a printed transition and
# that reading's nearest jump within TRANSITION_REACH in L: there the error measures where
# the transition falls, not the curve. The best setting of each Fig. 1a hypothesis family
# is chosen on Fig. 1a's area trace over the columns the whole family keeps.
TRANSITION_REACH = 0.1
RAMP = "1a hypothesis: ramp "
FLOORED = "1a hypothesis: floored ramp "  # added after review #4437 (board thread 203)
CONTINUOUS = (RAMP, FLOORED)
FAMILIES = {"fixed time": "1a hypothesis: fixed time ", "loose": "1a hypothesis: loose ", "ramp": RAMP,
            "floored ramp": FLOORED}
FAMILY_TRACES = {("fig1a_neutral", "area"), ("fig1b_black", "area black")}


def offset_columns(lum: np.ndarray, printed: list[float], modelled: list[float]) -> np.ndarray:
    out = np.zeros(lum.shape, dtype=bool)
    for p in printed:
        near = [m for m in modelled if abs(m - p) <= TRANSITION_REACH]
        if near:
            m = min(near, key=lambda v: abs(v - p))
            out |= (lum >= min(m, p)) & (lum <= max(m, p))
    return out


def compare_on_shared(tr: dict, names: list[str], variants: dict, printed: list[float]) -> list[dict]:
    data = {}
    for n in names:
        r_up, r_down, _ = variants[n]
        err, covered, in_jump, _ = column_errors(tr, r_up, r_down, continuous=n.startswith(CONTINUOUS))
        sweep = r_up if tr["direction"] == "up" else r_down
        data[n] = (err, covered & ~in_jump, offset_columns(tr["lum"], printed, model_jumps(sweep)))
    shared = np.logical_and.reduce([keep for _, keep, _ in data.values()])
    away = shared & ~np.logical_or.reduce([off for _, _, off in data.values()])
    cut = tr["value"] >= AREA_CUT_CHECK if tr["sub"] == "area" else np.zeros(shared.shape, dtype=bool)

    def r3(v):
        return round(float(v), 3)

    rows = []
    for n, (err, _, _) in data.items():
        e, ea = err[shared], err[away]
        rows.append({"reading": n, "columns": int(shared.sum()),
                     "rmse": r3(np.sqrt(np.mean(e ** 2))) if e.size else "",
                     "median_abs": r3(np.median(np.abs(e))) if e.size else "",
                     "max_abs": r3(np.max(np.abs(e))) if e.size else "",
                     "rmse_area_above_10": r3(np.sqrt(np.mean(err[shared & cut] ** 2))) if (shared & cut).any() else "",
                     "columns_away": int(away.sum()),
                     "rmse_away": r3(np.sqrt(np.mean(ea ** 2))) if ea.size else "",
                     "median_abs_away": r3(np.median(np.abs(ea))) if ea.size else ""})
    return rows


def best_of_families(tr: dict, variants: dict, printed: list[float]) -> dict[str, str]:
    best = {}
    for family, prefix in FAMILIES.items():
        scores = compare_on_shared(tr, [n for n in variants if n.startswith(prefix)], variants, printed)
        best[family] = min(scores, key=lambda r: r["rmse"])["reading"]
    return best


def comparisons(tr: dict, variants: dict, best: dict) -> list[tuple[str, list[str]]]:
    out = [("controls", [n for n, v in variants.items() if v[2] in ("faithful", "null", "alternative")]),
           ("1a: faithful and the best of each family", ["faithful", *best.values()])]
    if (tr["panel"], tr["curve"]) in FAMILY_TRACES:
        out += [(f"1a family: {f}", [n for n in variants if n.startswith(prefix)]) for f, prefix in FAMILIES.items()]
    return out


def both_segments(traces: list[dict]) -> list[dict]:
    """Each temperature traced in two segments, the second after a collapse, as one curve."""
    out = []
    for tr in traces:
        if (tr["panel"], tr["curve"]) in AFTER_JUMP:
            base = next(t for t in traces if t["curve"] == AFTER_JUMP[(tr["panel"], tr["curve"])])
            out.append({**base, "curve": "temperature, both segments",
                        **{k: np.concatenate([base[k], tr[k]]) for k in ("px", "lum", "value")}})
    return out


DEFAULT_PDF = Path("local/sources/watson_lovelock_1983.pdf")
OUTDIR = Path("models/daisyworld/fidelity")
OVERLAYS = Path("local/fidelity")


def main(pdf: Path = DEFAULT_PDF, outdir: Path = OUTDIR, overlays: Path = OVERLAYS) -> None:
    from .readings_1983 import readings

    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if digest != SCAN_SHA256:
        sys.exit(f"{pdf} has SHA-256 {digest}; the calibration is for {SCAN_SHA256}")
    outdir.mkdir(parents=True, exist_ok=True)
    overlays.mkdir(parents=True, exist_ok=True)
    traced, scored, shared, traces_fig = [], [], [], plt.figure(figsize=(13, 13))
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", "300", "-f", "4", "-l", "5", "-png", str(pdf), f"{tmp}/p"], check=True)
        pages = {n: mpimg.imread(next(Path(tmp).glob(f"p-*{n}.png"))) for n in (4, 5)}
    rows, overlay = [], plt.figure(figsize=(13, 13))
    for k, (name, frame) in enumerate(PANELS.items()):
        img = pages[frame[0]]
        ink = img[..., :3].mean(axis=2) < INK
        dist = distance_transform_edt(~ink)
        cal = calibrate(ink, frame)
        up, down = hysteresis_sweep(0.6, 1.7, 0.002, EXPERIMENTS[name])
        ax = overlay.add_subplot(3, 2, k + 1)
        _, xi, xr, ytop, _, yax = frame
        ax.imshow(img[int(ytop) - 30:int(yax) + 60, int(xi) - 60:int(xr) + 20], cmap="gray",
                  extent=(xi - 60, xr + 20, yax + 60, ytop - 30))
        zero_axis = ("null: all-zero area", cal["x"](up["lum"]), np.full_like(up["lum"], float(cal["y_area"](0.0))))
        for label, x, y in model_curves(name, up, down, cal) + [zero_axis]:
            is_area = "area" in label
            if is_area and not label.startswith("null") and np.all(y >= cal["y_area"](0.0) - 1e-9):
                continue  # a species that never occurs only traces the axis (see the null row)
            subsets = [("full", np.ones_like(x, dtype=bool))]
            if is_area and not label.startswith("null"):
                subsets.append(("occupied (>5 %)", y < cal["y_area"](OCCUPIED_PCT)))
            for subset, mask in subsets:
                keep = mask & (x > xi + 3) & (x < xr - 3)
                if keep.sum() < 2:
                    continue
                xs, ys = _resample(x[keep], y[keep])
                d = dist[np.round(ys).astype(int), np.round(xs).astype(int)]
                rows.append({"panel": name, "curve": label, "subset": subset, "points": d.size,
                             "median_px": round(float(np.median(d)), 2), "p95_px": round(float(np.percentile(d, 95)), 2),
                             "frac_within_3px": round(float(np.mean(d <= 3)), 3)})
            if not label.startswith("null"):
                ax.plot(x, y, "-" if label.startswith("up") else "--",
                        color="red" if label.startswith("up") else "dodgerblue", lw=0.9, alpha=0.7)
        lums = up["lum"]
        ax.plot(cal["x"](lums), cal["y_temp"](lifeless_temperature(lums, EXPERIMENTS[name])), ":", color="green", lw=0.8)
        ax.set_title(f"{name}: scan (black), reconstruction (red up, blue down)", fontsize=8)
        ax.axis("off")
        tax = traces_fig.add_subplot(3, 2, k + 1)
        tax.imshow(img[int(ytop) - 30:int(yax) + 60, int(xi) - 60:int(xr) + 20], cmap="gray",
                   extent=(xi - 60, xr + 20, yax + 60, ytop - 30))
        tax.set_title(f"{name}: identified traces", fontsize=8)
        tax.axis("off")
        variants = readings(name)
        printed = scan_jumps(ink, frame, cal)
        traces = trace_panel(ink, name, cal, printed)
        for tr in traces:
            tax.plot(tr["px"][:, 0], tr["px"][:, 1], ".", ms=1.2, color="red" if tr["direction"] == "up" else "blue")
            for lum, value in zip(tr["lum"], tr["value"]):
                traced.append({"panel": name, "curve": tr["curve"], "direction": tr["direction"],
                               "lum": f"{lum:.4f}", "value": f"{value:.2f}"})
        if name == "fig1a_neutral":
            best = best_of_families(next(t for t in traces if t["sub"] == "area"), variants, printed)
        for tr in traces + both_segments(traces):
            for comparison, names in comparisons(tr, variants, best):
                for r in compare_on_shared(tr, names, variants, printed):
                    shared.append({"panel": name, "curve": tr["curve"], "comparison": comparison, **r})
            for reading, (r_up, r_down, role) in variants.items():
                jumps = sorted(model_jumps(r_up) + (model_jumps(r_down) if "down" in DIRECTIONS[name] else []))
                scored.append({"panel": name, "curve": tr["curve"], "direction": tr["direction"],
                               "unit": "% area" if tr["sub"] == "area" else "deg C",
                               "reading": reading, "role": role,
                               **score_trace(tr, r_up, r_down, cal, continuous=reading.startswith(CONTINUOUS)),
                               "model_jumps_L": " ".join(f"{v:.3f}" for v in jumps)})
        jumps_model = sorted(model_jumps(up) + (model_jumps(down) if "down" in DIRECTIONS[name] else []))
        rows.append({"panel": name, "curve": "transitions", "scan_jumps_L": [round(v, 3) for v in printed],
                     "model_jumps_L": [round(v, 3) for v in jumps_model]})
    overlay.tight_layout()
    overlay.savefig(overlays / "wl1983_overlay.png", dpi=110)
    traces_fig.tight_layout()
    traces_fig.savefig(overlays / "wl1983_traces.png", dpi=110)
    for fname, data in (("wl1983_printed_curves.csv", traced), ("wl1983_readings.csv", scored),
                        ("wl1983_common_support.csv", shared)):
        with (outdir / fname).open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    fields = ["panel", "curve", "subset", "points", "median_px", "p95_px", "frac_within_3px", "scan_jumps_L", "model_jumps_L"]
    with (outdir / "wl1983_fidelity.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print({k: v for k, v in r.items() if v is not None})


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PDF)
