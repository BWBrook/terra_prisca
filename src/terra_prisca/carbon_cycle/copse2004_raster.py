"""COPSE Fig. 4 (p. 420): pCO2 of runs 1, 7 and 9, traced from the paper's one raster figure.

    uv run python -m terra_prisca.carbon_cycle.copse2004_raster

Fig. 4 is a single embedded greyscale JPEG (1500 x 1683 px at 300 ppi, ink density in a Separation
colour space), unlike the vector line art of Figs 2, 3 and 5-9. This module takes that stream from the
PDF, fits the axes to the labelled ticks, and traces the three COPSE curves from the figure alone. The
trace works on the ink mask (density >= 128), so it does not hinge on the JPEG decoder's last bit.

* Thick strokes. The legend draws the COPSE curves 5-6 px thick and Ekart's curve 3 px; Berner's dots,
  the error bars and the open markers are thinner still. Opening the ink mask with a disk of radius
  2 px keeps the thick strokes and the filled markers. Where the distance to the background reaches
  5 px (a filled marker, or strokes lying over one another), a 6-px zone is obscured.
* Run 1 is the solid curve, the one thick stroke present in every column. A Viterbi path through each
  column's stroke segments, minimising the total vertical movement, follows it from 550 Ma to the
  present; each column's value is the centre of its segment.
* Run 1's support. A column is obscured in a marker's zone or where the path jumps between segments;
  merged where its segment is more than 3 px taller than one stroke at that slope (another COPSE
  curve lies on it); crossed where it is 1.5-3 px taller (a thin line crosses it, moving the centre
  by up to 1.5 px); ambiguous within a stretch, between merged or obscured columns, shorter than the
  legend's longest dash (38 px), which could be a dash rather than run 1; clean otherwise. One
  stroke's height is the median on near-flat columns of the trace, and the slope is that of the trace
  smoothed over 9 columns.
* Runs 7 and 9 are dashed. The thick strokes left once run 1's segments and the obscured zones are
  removed fall into components; only those that touch nothing else and are at least 24 px long (the
  legend's dashes are 29 px for run 7 and 37 px for run 9) are read, so dots and fragments are not.
  A dash belongs to the run that Fig. 4 draws on its side of run 1 (``SIDES``); its length is
  reported against the legend's as a check, not used to assign it. Each column of a dash gives the
  centre of the dash there.
* Steepness. Where the curve falls or rises by more than 1 px per column, an age error of half a
  point moves the value by more than half a point; such points are labelled steep (from the run-1
  trace smoothed over 9 columns, or the dash's own centreline smoothed over 5).
"""

from __future__ import annotations

import csv
import hashlib
import io
import itertools
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from terra_prisca.carbon_cycle import copse2004_vector as vec

PAGE = 23  # zero-based; printed p. 420
STREAM_SHA256 = "cc1a396a82d7b4ae67a9954ebd4b67f8d8f649e8ab375d9c419c2548a71565a3"
THRESHOLD = 128         # ink density (0-255) counted as ink
OPEN_RADIUS = 2         # px; the opening that keeps strokes at least 5 px wide
CORE = 5.0              # px; distance to background marking a marker or a pile of strokes
CORE_ZONE = 6           # px; obscured around a core
CROSSED, MERGED = 1.5, 3.0  # px of extra segment height
LONGEST_DASH = 38       # px; run 9's dashes are 37 px in the legend
PPM_PER_PAL = 280.0     # the caption: "with PAL taken to be 280 ppm"
X_TICKS = (500.0, 400.0, 300.0, 200.0, 100.0, 0.0)          # Ma, left to right
Y_TICKS = (6000.0, 5000.0, 4000.0, 3000.0, 2000.0, 1000.0, 0.0)  # ppmv, top to bottom
# Fig. 4 as drawn: run 9 lies below run 1 until it crosses it at the foot of the fall, near 345 Ma, and
# above it after; run 7 lies on run 1 until its dashes leave it, then below it. (older, younger, run).
SIDES = {"below": ((550.0, 345.0, "run 9"), (345.0, 0.0, "run 7")), "above": ((345.0, 0.0, "run 9"),)}
LEGEND_DASH = {"run 7": 29.0, "run 9": 37.0}  # px
MIN_DASH = 24           # px
STEEP = 1.0             # px of value per px of age
OUT = vec.OUT
FIG4_CSV = OUT / "copse2004_fig4.csv"
FIG4_JSON = OUT / "copse2004_fig4_calibration.json"


def stream(pdf: Path = vec.PDF) -> bytes:
    """The raw JPEG stream of Fig. 4, checked against its pinned SHA-256."""
    from pdfminer.high_level import extract_pages
    from pdfminer.layout import LTFigure, LTImage

    def images(o):
        if isinstance(o, LTImage):
            yield o
        if isinstance(o, LTFigure):
            for c in o:
                yield from images(c)

    page = next(extract_pages(str(pdf), page_numbers=[PAGE]))
    (img,) = [i for o in page for i in images(o)]
    raw = img.stream.get_rawdata()
    if hashlib.sha256(raw).hexdigest() != STREAM_SHA256:
        raise ValueError("Fig. 4's image stream is not the one this trace was made from")
    return raw


def density(pdf: Path = vec.PDF) -> np.ndarray:
    """Ink density, 0 (paper) to 255 (full ink)."""
    return np.array(Image.open(io.BytesIO(stream(pdf))))


def _runs(flags: np.ndarray) -> list[tuple[int, int]]:
    lab, _ = ndimage.label(flags)
    return [(int(s[0].start), int(s[0].stop - 1)) for s in ndimage.find_objects(lab)]


def calibration(a: np.ndarray) -> dict:
    """Frame lines and tick fits. Ticks point outward: left of the left frame, below the bottom one."""
    ink = a >= THRESHOLD
    cols, rows = ink.sum(0), ink.sum(1)
    left, right = [int(np.mean(r)) for r in _runs(cols > 0.5 * ink.shape[0])]
    top, bottom = [int(np.mean(r)) for r in _runs(rows > 0.75 * ink.shape[1])]
    w = a.astype(float) / 255.0
    ytick = [(y0, y1) for y0, y1 in _runs(ink[:, left - 16:left - 2].sum(1) >= 8)]
    xtick = [(x0, x1) for x0, x1 in _runs(ink[bottom + 2:bottom + 16, :].sum(0) >= 8) if x0 > left - 2]
    if len(ytick) != len(Y_TICKS) or len(xtick) != len(X_TICKS):
        raise ValueError(f"found {len(xtick)} x ticks and {len(ytick)} y ticks")
    yc = [float((np.arange(y0 - 1, y1 + 2) * w[y0 - 1:y1 + 2, left - 16:left - 2].sum(1)).sum()
                / w[y0 - 1:y1 + 2, left - 16:left - 2].sum()) for y0, y1 in ytick]
    xc = [float((np.arange(x0 - 1, x1 + 2) * w[bottom + 2:bottom + 16, x0 - 1:x1 + 2].sum(0)).sum()
                / w[bottom + 2:bottom + 16, x0 - 1:x1 + 2].sum()) for x0, x1 in xtick]
    bx, ax = np.polyfit(xc, X_TICKS, 1)
    by, ay = np.polyfit(yc, Y_TICKS, 1)
    return {"frame": {"left": left, "right": right, "top": top, "bottom": bottom},
            "age": [float(ax), float(bx)], "ppmv": [float(ay), float(by)],
            "x_ticks": [{"Ma": t, "px": p, "resid_px": float((ax + bx * p - t) / bx)} for t, p in zip(X_TICKS, xc)],
            "y_ticks": [{"ppmv": t, "px": p, "resid_px": float((ay + by * p - t) / by)} for t, p in zip(Y_TICKS, yc)]}


def _disk(r: float) -> np.ndarray:
    n = int(np.ceil(r))
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    return np.hypot(xx, yy) <= r + 0.01


def masks(a: np.ndarray, cal: dict) -> tuple[np.ndarray, np.ndarray]:
    """The thick strokes inside the frame, and the obscured zones around markers and piles."""
    f = cal["frame"]
    ink = a >= THRESHOLD
    inner = np.zeros_like(ink)
    inner[f["top"] + 2:f["bottom"] - 1, f["left"] + 2:f["right"] - 1] = True
    thick = ndimage.binary_opening(ink & inner, structure=_disk(OPEN_RADIUS))
    core = ndimage.distance_transform_edt(thick) >= CORE
    return thick, ndimage.binary_dilation(core, structure=_disk(CORE_ZONE))


def _viterbi(cands: list[list[tuple[int, int]]]) -> list[tuple[int, int]]:
    cost, back = np.zeros(len(cands[0])), []
    for prev, cur in itertools.pairwise(cands):
        yp = np.array([(s[0] + s[1]) / 2 for s in prev])
        yc = np.array([(s[0] + s[1]) / 2 for s in cur])
        t = cost[:, None] + np.abs(yc[None, :] - yp[:, None])
        back.append(np.argmin(t, 0))
        cost = t.min(0)
    k = [int(np.argmin(cost))]
    for b in reversed(back):
        k.append(int(b[k[-1]]))
    k.reverse()
    return [c[j] for c, j in zip(cands, k)]


def trace_run1(thick: np.ndarray, zone: np.ndarray, cal: dict) -> dict:
    f = cal["frame"]
    cols = np.arange(f["left"] + 2, f["right"] - 1)
    cands = [_runs(thick[:, x]) for x in cols]
    path = _viterbi(cands)
    y = np.array([(s[0] + s[1]) / 2 for s in path])
    h = np.array([s[1] - s[0] + 1 for s in path], float)
    jump = np.zeros(len(cols), bool)
    for i in range(1, len(cols)):
        if path[i][0] > path[i - 1][1] + 1 or path[i][1] < path[i - 1][0] - 1:
            jump[i - 1] = jump[i] = True
    slope = np.gradient(ndimage.uniform_filter1d(y, 9))
    flat = (np.abs(slope) < 0.15) & ~jump
    stroke = float(np.median(h[flat]))
    excess = h - stroke * np.sqrt(1 + slope ** 2)
    obscured = jump | np.array([zone[s[0]:s[1] + 1, x].any() for s, x in zip(path, cols)])
    merged = ~obscured & (excess > MERGED)
    crossed = ~obscured & ~merged & (excess > CROSSED)
    ambiguous = np.zeros(len(cols), bool)
    for i0, i1 in _runs(~(obscured | merged)):
        if i1 - i0 + 1 < LONGEST_DASH:
            ambiguous[i0:i1 + 1] = True
    status = np.where(obscured, "obscured", np.where(merged, "merged", np.where(
        ambiguous, "ambiguous", np.where(crossed, "crossed", "clean"))))
    return {"x": cols.astype(float), "y": y, "status": status, "slope": slope, "stroke_px": stroke,
            "path": path}


def components(thick: np.ndarray, zone: np.ndarray, run1: dict) -> list[dict]:
    """The thick strokes left once run 1's segments and the obscured zones are removed that touch
    nothing else, with their length along their principal axis and their side of run 1."""
    rest = thick & ~zone
    for x, s in zip(run1["x"].astype(int), run1["path"]):
        rest[s[0]:s[1] + 1, x] = False
    lab, _ = ndimage.label(rest, structure=np.ones((3, 3)))
    touching = ndimage.binary_dilation(thick & ~rest, structure=np.ones((3, 3)))
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        yy, xx = np.nonzero(lab[sl] == k)
        yy, xx = yy + sl[0].start, xx + sl[1].start
        if touching[yy, xx].any() or len(yy) < 3:
            continue
        pts = np.column_stack([xx, yy]).astype(float)
        c = pts.mean(0)
        u = np.linalg.svd(pts - c, full_matrices=False)[2][0]
        proj = (pts - c) @ u
        centres = np.array([[x, yy[xx == x].mean()] for x in np.unique(xx)])
        i = min(int(np.searchsorted(run1["x"], c[0])), len(run1["x"]) - 1)
        out.append({"x": float(c[0]), "y": float(c[1]), "length": float(proj.max() - proj.min() + 1),
                    "side": "above" if c[1] < run1["y"][i] else "below", "centres": centres})
    return out


def assign(comps: list[dict], cal: dict) -> list[dict]:
    """Dashes of runs 7 and 9, by their side of run 1."""
    out = []
    for c in comps:
        if c["length"] < MIN_DASH:
            continue
        age = cal["age"][0] + cal["age"][1] * c["x"]
        run = next((r for old, young, r in SIDES.get(c["side"], ()) if young <= age <= old), None)
        if run is not None:
            out.append(c | {"run": run, "age": float(age)})
    return out


def trace(pdf: Path = vec.PDF) -> tuple[list[dict], dict]:
    """Every traced point, and the calibration record."""
    a = density(pdf)
    cal = calibration(a)
    thick, zone = masks(a, cal)
    run1 = trace_run1(thick, zone, cal)

    def to_data(x, y):
        return cal["age"][0] + cal["age"][1] * np.asarray(x, float), cal["ppmv"][0] + cal["ppmv"][1] * np.asarray(y, float)

    rows = []
    ages, vals = to_data(run1["x"], run1["y"])
    for x, y, t, v, st, sl in zip(run1["x"], run1["y"], ages, vals, run1["status"], run1["slope"]):
        rows.append({"curve": "run 1", "age_Ma": float(t), "ppmv": float(v), "status": str(st),
                     "steep": bool(abs(sl) > STEEP), "x_px": float(x), "y_px": float(y), "dash": ""})
    dashes = sorted(assign(components(thick, zone, run1), cal), key=lambda c: c["x"])
    record = []
    for k, d in enumerate(dashes, 1):
        xs, ys = d["centres"][:, 0], d["centres"][:, 1]
        sl = np.gradient(ndimage.uniform_filter1d(ys, 5)) if len(ys) > 1 else np.zeros(1)
        ts, vs = to_data(xs, ys)
        for x, y, t, v, s_ in zip(xs, ys, ts, vs, sl):
            rows.append({"curve": d["run"], "age_Ma": float(t), "ppmv": float(v), "status": "clean",
                         "steep": bool(abs(s_) > STEEP), "x_px": float(x), "y_px": float(y), "dash": k})
        record.append({"dash": k, "run": d["run"], "age_Ma": round(d["age"], 2), "side": d["side"],
                       "length_px": round(d["length"], 1), "legend_px": LEGEND_DASH[d["run"]]})
    ink = a >= THRESHOLD
    cal |= {"pdf_page": PAGE + 1, "printed_page": 420, "stream_sha256": STREAM_SHA256,
            "ink_mask_sha256": hashlib.sha256(np.packbits(ink).tobytes()).hexdigest(),
            "threshold": THRESHOLD, "stroke_px": run1["stroke_px"],
            "run1_status_counts": {k: int((run1["status"] == k).sum())
                                   for k in ("clean", "crossed", "ambiguous", "merged", "obscured")},
            "dashes": record}
    return rows, cal


FIELDS = ("curve", "age_Ma", "ppmv", "status", "steep", "x_px", "y_px", "dash")


def write(path: Path = FIG4_CSV, cal_path: Path = FIG4_JSON) -> Path:
    rows, cal = trace()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        for r in rows:
            w.writerow([r["curve"], f"{r['age_Ma']:.4f}", f"{r['ppmv']:.2f}", r["status"], int(r["steep"]),
                        f"{r['x_px']:.1f}", f"{r['y_px']:.1f}", r["dash"]])
    cal_path.write_text(json.dumps(cal, indent=1, sort_keys=True) + "\n")
    return path


def read(path: Path = FIG4_CSV) -> list[dict]:
    with open(path) as f:
        return [{"curve": r["curve"], "age_Ma": float(r["age_Ma"]), "ppmv": float(r["ppmv"]), "status": r["status"],
                 "steep": r["steep"] == "1", "dash": r["dash"]} for r in csv.DictReader(f)]


if __name__ == "__main__":
    print(write())
