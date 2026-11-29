"""Digitise the GEOCARB I figures from the native scans of the source PDFs.

The scans stay in ``local/`` (gitignored); this module and its outputs carry
only measurements. For each figure it fits the plot frame, finds the tick
marks on the left and bottom axes, maps pixels to data through an axis
transform that absorbs rotation and shear, and locates the plotted markers
by template matching (rings for open circles, a cross for f_A's stars).
The protocol was declared on board thread 199, message 3924.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, signal

SCANS = Path("local/digitise")


def load(name: str) -> np.ndarray:
    """Boolean ink mask of a native 1-bit scan."""
    return np.array(Image.open(SCANS / name).convert("L")) < 128


def _robust_line(u, v, iters: int = 5):
    """Fit v = a + b u, discarding points beyond 3 MADs, as (a, b, resid)."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    keep = np.ones(len(u), bool)
    for _ in range(iters):
        b, a = np.polyfit(u[keep], v[keep], 1)
        r = v - (a + b * u)
        mad = np.median(np.abs(r[keep])) * 1.4826 + 0.3
        keep = np.abs(r) <= 3 * mad
    return a, b, r[keep]


@dataclass
class Frame:
    """Edge lines of the plot box: y = a + b x for horizontal, x = a + b y for vertical."""

    bottom: tuple
    left: tuple
    right: tuple
    top: tuple | None = None


def fit_frame(ink: np.ndarray, box: tuple[int, int, int, int]) -> Frame:
    """Fit the outer edges of the frame lines inside the rough ``box`` (x0, y0, x1, y1).

    Ticks point inward, so the outer edge of each line is free of them.
    """
    x0, y0, x1, y1 = box
    xs = np.arange(x0 + 30, x1 - 30)
    bot = [(x, y0 + np.max(np.nonzero(ink[y0:y1 + 25, x])[0])) for x in xs
           if ink[y1 - 25:y1 + 25, x].any()]
    ys = np.arange(y0 + 30, y1 - 30)
    lef = [(y, x0 - 25 + np.min(np.nonzero(ink[y, x0 - 25:x0 + 25])[0])) for y in ys
           if ink[y, x0 - 25:x0 + 25].any()]
    rig = [(y, x1 - 25 + np.max(np.nonzero(ink[y, x1 - 25:x1 + 25])[0])) for y in ys
           if ink[y, x1 - 25:x1 + 25].any()]
    b = _robust_line(*zip(*bot))
    lf = _robust_line(*zip(*lef))
    rt = _robust_line(*zip(*rig))
    return Frame(bottom=b[:2], left=lf[:2], right=rt[:2])


def find_ticks(ink: np.ndarray, frame: Frame, axis: str, span: tuple[float, float],
               thick: int = 4, length: tuple[int, int] = (8, 30)) -> list[float]:
    """Centres of inward tick marks along the bottom ('x') or left ('y') frame line.

    A tick is a run of ink leaving the inner side of the line, ``length`` long,
    a few pixels wide. Returns pixel positions along the axis (x for the
    bottom axis, y for the left one), each the mean of the tick's run.
    """
    hits = []
    lo, hi = int(span[0]), int(span[1])
    for p in range(lo, hi):
        if axis == "x":
            edge = frame.bottom[0] + frame.bottom[1] * p - thick
            run = 0
            while run < length[1] + 2 and ink[int(round(edge - run)), p]:
                run += 1
        else:
            edge = frame.left[0] + frame.left[1] * p + thick
            run = 0
            while run < length[1] + 2 and ink[p, int(round(edge + run))]:
                run += 1
        hits.append(length[0] <= run <= length[1])
    hits = np.array(hits)
    lab, n = ndimage.label(hits)
    centres = []
    for k in range(1, n + 1):
        idx = np.nonzero(lab == k)[0]
        if 2 <= len(idx) <= 8:
            centres.append(lo + idx.mean())
    return centres


@dataclass
class Axes:
    """Pixel-to-data map: age and value are linear in sheared pixel coordinates.

    Age is constant along lines parallel to the left frame (x = c + t y), and
    value along lines parallel to the bottom frame (y = c + s x), so a point's
    axis coordinates are u = x - t y and w = y - s x.
    """

    t: float
    s: float
    xa: float
    xb: float
    ya: float
    yb: float
    x_ticks: list = field(default_factory=list)
    y_ticks: list = field(default_factory=list)

    def to_data(self, x, y):
        u = np.asarray(x) - self.t * np.asarray(y)
        w = np.asarray(y) - self.s * np.asarray(x)
        return self.xa + self.xb * u, self.ya + self.yb * w

    def record(self) -> dict:
        return {
            "skew_left_deg": float(np.degrees(np.arctan(self.t))),
            "skew_bottom_deg": float(np.degrees(np.arctan(self.s))),
            "age_per_px": float(-self.xb), "value_per_px": float(-self.yb),
            "x_ticks": self.x_ticks, "y_ticks": self.y_ticks,
        }


def reference_line(ink: np.ndarray, frame: Frame, box, axes: "Axes", value: float = 1.0,
                   dash_px: int = 3, max_ink: int = 9):
    """Fit the dashed line the plotter drew at ``value``: rows of dash centres along x.

    Returns (intercept, slope) of y = c + s x and the number of dashes sampled.
    """
    x0, y0, x1, y1 = box
    pts = []
    for x in range(x0 + 30, x1 - 30, 4):
        ys = np.arange(y0 + 5, y1 - 5)
        _, vals = axes.to_data(np.full(len(ys), x), ys)
        ye = int(ys[np.argmin(np.abs(vals - value))])
        col = ink[ye - 14:ye + 15, x]
        if not 0 < col.sum() <= max_ink:
            continue
        yc = np.nonzero(col)[0].mean() + ye - 14
        if ink[int(round(yc)), x - dash_px:x + dash_px + 1].all() and not ink[ye - 14:ye + 15, x - 12].sum() > max_ink:
            pts.append((x, yc))
    c, s, _ = _robust_line(*zip(*pts))
    return float(c), float(s), len(pts)


def calibrate(frame: Frame, x_ticks: list[tuple[float, float]],
              y_ticks: list[tuple[float, float]], iso_value_slope: float | None = None) -> Axes:
    """Fit the axis maps from (pixel, labelled value) tick pairs.

    x ticks are positions along the bottom line (x pixel), y ticks along the
    left line (y pixel); each is converted to its sheared coordinate first.
    Ages are returned positive (Ma before present) from labels in -Ma.
    """
    t = frame.left[1]
    s = frame.bottom[1] if iso_value_slope is None else iso_value_slope
    xp = np.array([p for p, _ in x_ticks])
    yb_line = frame.bottom[0] + s * xp
    u = xp - t * yb_line
    age = -np.array([v for _, v in x_ticks], float)
    xb, xa = np.polyfit(u, age, 1)
    yp = np.array([p for p, _ in y_ticks])
    xl_line = frame.left[0] + t * yp
    w = yp - s * xl_line
    val = np.array([v for _, v in y_ticks], float)
    yb, ya = np.polyfit(w, val, 1)
    xres = (age - (xa + xb * u)) / xb
    yres = (val - (ya + yb * w)) / yb
    return Axes(t, s, xa, xb, ya, yb,
                [{"label": float(v), "px": float(p), "resid_px": float(r)}
                 for (p, v), r in zip(x_ticks, xres)],
                [{"label": float(v), "px": float(p), "resid_px": float(r)}
                 for (p, v), r in zip(y_ticks, yres)])


def ring(r: float, w: float = 3.0) -> np.ndarray:
    R = int(np.ceil(r + w)) + 1
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.hypot(xx, yy)
    t = np.where(np.abs(d - r) <= w / 2, 1.0, 0.0)
    inner = d < r - w / 2 - 1.0
    t[inner] = -t.sum() / inner.sum() * 0.5
    return t


def star(r: float, w: float = 2.5) -> np.ndarray:
    """Six-armed asterisk: arms at 0, 60 and 120 degrees through the centre."""
    R = int(np.ceil(r)) + 1
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.hypot(xx, yy)
    t = np.zeros_like(d)
    for ang in (0, 60, 120):
        c, s_ = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        dist = np.abs(-s_ * xx + c * yy)
        t[(dist <= w / 2) & (d <= r)] = 1.0
    off = (t == 0) & (d <= r)
    t[off] = -t.sum() / off.sum() * 0.5
    return t


def match(ink: np.ndarray, template: np.ndarray, region: tuple[int, int, int, int],
          min_sep: float, rel_threshold: float):
    """Local maxima of the template correlation inside ``region`` (x0, y0, x1, y1).

    Returns (x, y, score) with sub-pixel centres from a parabolic fit.
    """
    x0, y0, x1, y1 = region
    sub = ink[y0:y1, x0:x1].astype(float)
    score = signal.fftconvolve(sub, template[::-1, ::-1], mode="same")
    size = int(2 * min_sep) | 1
    peaks = (score == ndimage.maximum_filter(score, size=size)) & (
        score >= rel_threshold * np.percentile(score, 99.99))
    out = []
    for py, px in zip(*np.nonzero(peaks)):
        if 1 <= px < score.shape[1] - 1 and 1 <= py < score.shape[0] - 1:
            c = score[py, px]
            dx = 0.5 * (score[py, px - 1] - score[py, px + 1]) / (
                score[py, px - 1] - 2 * c + score[py, px + 1] + 1e-12)
            dy = 0.5 * (score[py - 1, px] - score[py + 1, px]) / (
                score[py - 1, px] - 2 * c + score[py + 1, px] + 1e-12)
            out.append((x0 + px + dx, y0 + py + dy, float(c)))
    return out


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n", newline="\n")


def core_fill(ink: np.ndarray, region: tuple[int, int, int, int], r: float = 6.0,
              min_fill: float = 0.75, min_sep: float = 7):
    """Centres of solid blobs (f_A's stars) as maxima of the inked fraction in a disk."""
    x0, y0, x1, y1 = region
    R = int(np.ceil(r))
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    disk = (np.hypot(xx, yy) <= r).astype(float)
    frac = signal.fftconvolve(ink[y0:y1, x0:x1].astype(float), disk, mode="same") / disk.sum()
    sm = ndimage.uniform_filter(frac, 3)
    peaks = (sm == ndimage.maximum_filter(sm, size=int(2 * min_sep) | 1)) & (frac >= min_fill)
    lab, n = ndimage.label(peaks)
    cms = ndimage.center_of_mass(sm, lab, range(1, n + 1))
    return [(x0 + c[1], y0 + c[0], 100 * float(sm[int(round(c[0])), int(round(c[1]))]))
            for c in cms]


def select_chain(bins: list[list], lam: float) -> list:
    """Viterbi choice of one candidate per node: maximise score minus lam * |dy|.

    ``bins`` holds, per node, candidates as tuples whose first three entries
    are (x, y, score). Empty bins are skipped; the chain bridges them.
    """
    idx = [i for i, b in enumerate(bins) if b]
    cost = [-np.array([c[2] for c in bins[idx[0]]])]
    back = []
    for prev, cur in zip(idx[:-1], idx[1:]):
        yp = np.array([c[1] for c in bins[prev]])
        yc = np.array([c[1] for c in bins[cur]])
        trans = cost[-1][:, None] + lam * np.abs(yc[None, :] - yp[:, None])
        back.append(np.argmin(trans, axis=0))
        cost.append(trans.min(axis=0) - np.array([c[2] for c in bins[cur]]))
    choice = [int(np.argmin(cost[-1]))]
    for b in reversed(back):
        choice.append(int(b[choice[-1]]))
    choice.reverse()
    out = [None] * len(bins)
    for i, k in zip(idx, choice):
        out[i] = bins[i][k]
    return out


@dataclass
class FigureSpec:
    scan: str
    box: tuple[int, int, int, int]
    x_labels: list            # labels of detected bottom ticks, in order; None to use corners
    y_labels: list            # labels of detected left ticks, in order (top to bottom)
    series: dict              # name -> "circle" | "star"
    ring_r: float = 9.0
    ring_min: float = 105.0
    cand_min: float = 80.0
    lam: float = 0.2
    exclude: list = field(default_factory=list)
    hidden: dict = field(default_factory=dict)  # (series, node) -> series whose marker covers it
    uncertain: dict = field(default_factory=dict)  # (series, node) -> reason from the overlay check
    repick: dict = field(default_factory=dict)  # (series, node) -> approximate centre verified by eye
    tick_len: tuple = (8, 30)
    region_pad: int = 10
    ring_w: float = 3.0
    min_sep: float = 7.0
    frame_thick: int = 4
    reference: float | None = 1.0  # value of the dashed reference line; None if absent
    divider_min: int | None = None  # minimum height of the period dividers, if drawn
    reference_is_tick: bool = True  # False: the dashed line's value is unstated, so use its slope only


TICKS = [-500, -400, -300, -200, -100]

FIGURES = {
    "fig2": FigureSpec("b91/p7-000.png", (162, 174, 1509, 1216),
                       TICKS, [6, 5, 4, 3, 2, 0, -1, -2],
                       {"delta_o": "circle"}, exclude=[(540, 320, 720, 410)]),
    "fig3": FigureSpec("b91/p8-000.png", (181, 818, 1529, 1970),
                       TICKS, [2.0, 1.8, 1.6, 1.4, 1.2, 0.8, 0.6, 0.4, 0.2],
                       {"f_D": "circle", "f_A": "star"},
                       exclude=[(840, 880, 1470, 970), (840, 1245, 940, 1310), (790, 1655, 890, 1725)],
                       hidden={("f_A", 240): "f_D"},
                       uncertain={("f_A", 210): "star merged with the f_D circle"},
                       repick={("f_D", 0): (1526.0, 1456.6)}),
    "fig4": FigureSpec("b91/p12-000.png", (165, 172, 1509, 1321),
                       TICKS, [2.0, 1.8, 1.6, 1.4, 1.2, 0.8, 0.6, 0.4, 0.2],
                       {"f_G": "circle"}, repick={("f_G", 280): (885.0, 763.7)}),
    "fig20": FigureSpec("b91/p33-000.png", (157, 934, 1503, 1978),
                        TICKS, [18, 16, 14, 12, 10, 8, 6, 4, 2],
                        {"rco2": "circle"}, exclude=[(140, 1942, 1520, 2000)], divider_min=32),
    "fig18": FigureSpec("b91/p31-000.png", (166, 981, 1510, 2015),
                        TICKS, [9, 8, 7, 6, 5, 4, 3, 2, 1],
                        {"F_bg_standard": "circle", "F_bg_no_tectonics": "star"},
                        exclude=[(960, 1060, 1480, 1165), (1075, 1680, 1280, 1725)],
                        reference=5.2, reference_is_tick=False,
                        uncertain={("F_bg_no_tectonics", n): "star unresolved inside the shared "
                                   "footprint (blind reader, GC-R66)" for n in (350, 0)},
                        repick={("F_bg_standard", 0): (1512.5, 1473.5),
                                ("F_bg_standard", 140): (1201.0, 1466.0),
                                ("F_bg_no_tectonics", 140): (1201.0, 1462.5)}),
    "b90fig5": FigureSpec("b90/p5-000.png", (521, 343, 2439, 1835),
                          TICKS, [18, 16, 14, 12, 10, 8, 6, 4, 2],
                          {"rco2": "circle"}, exclude=[(500, 1790, 2460, 1850)],
                          uncertain={("rco2", n): "circles merged with the dashed envelope; "
                                     "pick off-centre in the overlay" for n in (310, 300, 290, 280)},
                          repick={("rco2", 20): (2367.2, 1731.0), ("rco2", 140): (1989.5, 1619.0),
                                  ("rco2", 320): (1415.8, 1731.3), ("rco2", 390): (1194.5, 1230.5)},
                          ring_r=10.0, ring_w=5.0, ring_min=190.0,
                          cand_min=150.0, tick_len=(10, 40), region_pad=15, min_sep=12.0,
                          frame_thick=8, divider_min=56),
}


def corner_ticks(ink: np.ndarray, frame: Frame, box) -> list[tuple[float, float]]:
    """Centres of the left (-600) and right (0) frame lines where they meet the bottom."""
    x0, y0, x1, y1 = box
    rows = range(y1 - 70, y1 - 10)
    lc = [np.mean(np.nonzero(ink[y, x0 - 25:x0 + 25])[0]) + x0 - 25 for y in rows]
    rc = [np.mean(np.nonzero(ink[y, x1 - 25:x1 + 25])[0]) + x1 - 25 for y in rows]
    return [(float(np.median(lc)), -600.0), (float(np.median(rc)), 0.0)]


def _runs_up(ink: np.ndarray, frame: Frame, x0: int, x1: int, thick: int, cap: int) -> np.ndarray:
    """Per column, the ink run above the bottom line, measured from its local outer edge.

    The fitted line can sit a few pixels off the ink where the frame bends, so
    each column first finds the line within 12 px of the fit and then counts
    the contiguous ink above it, less ``thick`` for the line itself.
    """
    out = np.zeros(x1 - x0, int)
    for i, p in enumerate(range(x0, x1)):
        y = int(round(frame.bottom[0] + frame.bottom[1] * p)) + 8
        stop = y - 20
        while y > stop and not ink[y, p]:
            y -= 1
        run = 0
        while run < cap + thick and ink[y - run, p]:
            run += 1
        out[i] = max(run - thick, 0)
    return out


def expected_ticks(ink: np.ndarray, frame: Frame, box, labels, thick: int, length: tuple,
                   window: int = 15) -> list[tuple[float, float]]:
    """Find each labelled time tick near where the frame corners predict it.

    Columns whose upward run from the bottom line is tick-length (within
    ``length``) are clustered, and the cluster nearest the prediction is
    taken; taller dividers beside a tick are excluded by their length.
    """
    (xl, _), (xr, _) = corner_ticks(ink, frame, box)
    found = []
    for lab in labels:
        xe = xl + (lab + 600) / 600 * (xr - xl)
        lo = int(xe) - window
        runs = _runs_up(ink, frame, lo, int(xe) + window + 1, thick, length[1] + 2)
        ok = (runs >= length[0]) & (runs <= length[1])
        lab_, n = ndimage.label(ok)
        best = None
        for k in range(1, n + 1):
            idx = np.nonzero(lab_ == k)[0]
            if len(idx) <= 2 * thick + 2:
                c = lo + idx.mean()
                if best is None or abs(c - xe) < abs(best - xe):
                    best = c
        if best is not None:
            found.append((float(best), float(lab)))
    return found


def dividers(ink: np.ndarray, frame: Frame, box, axes: "Axes", thick: int, min_len: int,
             y_ref: float) -> list[float]:
    """Ages of the tall period dividers rising from the bottom line (Figs 20, 1990-5)."""
    x0, _, x1, _ = box
    runs = _runs_up(ink, frame, x0 + 8, x1 - 8, thick, min_len + 2)
    lab_, n = ndimage.label(runs >= min_len)
    ages = []
    for k in range(1, n + 1):
        idx = np.nonzero(lab_ == k)[0]
        if len(idx) <= 3 * thick:
            ages.append(float(axes.to_data(x0 + 8 + idx.mean(), y_ref)[0]))
    return ages


RONOV_DIVIDERS = {"Precambrian/Cambrian": 570, "Cambrian/Ordovician": 490,
                  "Ordovician/Silurian": 435, "Silurian/Devonian": 400,
                  "Devonian/Carboniferous": 345, "Carboniferous/Permian": 280,
                  "Permian/Triassic": 235, "Triassic/Jurassic": 185,
                  "Jurassic/Cretaceous": 132, "Cretaceous/Tertiary": 66}


def match_dividers(candidates: list[float], window: float = 20.0) -> dict:
    """Pair each named Ronov boundary with the nearest detected divider within ``window``."""
    out = {}
    for name, age in RONOV_DIVIDERS.items():
        near = [c for c in candidates if abs(c - age) <= window]
        out[name] = {"ronov_Ma": age, "plotted_Ma": min(near, key=lambda c: abs(c - age)) if near else None}
    return out


def _excluded(x, y, boxes) -> bool:
    return any(bx0 <= x <= bx1 and by0 <= y <= by1 for bx0, by0, bx1, by1 in boxes)


def trace(key: str, spec: FigureSpec | None = None) -> dict:
    """Calibrate one figure and assign one marker per 10-Myr node to each series."""
    spec = spec or FIGURES[key]
    ink = load(spec.scan)
    frame = fit_frame(ink, spec.box)
    x0, y0, x1, y1 = spec.box
    xt = expected_ticks(ink, frame, spec.box, spec.x_labels, spec.frame_thick, spec.tick_len)
    if len(xt) != len(spec.x_labels):
        raise RuntimeError(f"{key}: found {len(xt)} of {len(spec.x_labels)} time ticks")
    found = find_ticks(ink, frame, "y", (y0 + 8, y1 - 8), thick=spec.frame_thick,
                       length=spec.tick_len)
    if len(found) != len(spec.y_labels):
        raise RuntimeError(f"{key}: {len(found)} y ticks for {len(spec.y_labels)} labels")
    yt = [(f, v) for f, v in zip(found, spec.y_labels) if v is not None]
    axes = calibrate(frame, xt, yt)
    ref = None
    if spec.reference is not None:
        c, s_, n_ref = reference_line(ink, frame, spec.box, axes, spec.reference,
                                      dash_px=spec.frame_thick - 1, max_ink=2 * spec.frame_thick + 1)
        y_at_left = (c + s_ * frame.left[0]) / (1 - s_ * frame.left[1])
        if spec.reference_is_tick:
            yt = sorted(yt + [(y_at_left, spec.reference)])
        axes = calibrate(frame, xt, yt, iso_value_slope=s_)
        ref = {"value": spec.reference, "intercept": c, "slope": s_, "dashes": n_ref,
               "skew_deg": float(np.degrees(np.arctan(s_)))}
    p = spec.region_pad
    region = (x0 + p, y0 + p, x1 + 14, y1 - p)
    rings = [c for c in match(ink, ring(spec.ring_r, spec.ring_w), region, spec.min_sep, 0.3)
             if c[2] >= spec.cand_min and not _excluded(c[0], c[1], spec.exclude)]
    stars = [c for c in core_fill(ink, (x0 + p, y0 + p, x1 + 14, y1 - p))
             if not _excluded(c[0], c[1], spec.exclude)
             and all(np.hypot(c[0] - r_[0], c[1] - r_[1]) > 11
                     for r_ in rings if r_[2] >= spec.ring_min)]
    if "star" in spec.series.values():
        strong = sorted((r_ for r_ in rings if r_[2] >= spec.ring_min), key=lambda r_: r_[0])
        mids = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(strong[:-1], strong[1:])
                if 15 < b[0] - a[0] < 30 and abs(b[1] - a[1]) < 30]
        stars = [c for c in stars if all(np.hypot(c[0] - m[0], c[1] - m[1]) > 7 for m in mids)]
    corners = {f"{lab:g}": float(axes.to_data(px, frame.bottom[0] + frame.bottom[1] * px)[0])
               for px, lab in corner_ticks(ink, frame, spec.box)}
    divs = None
    if spec.divider_min:
        divs = dividers(ink, frame, spec.box, axes, spec.frame_thick, spec.divider_min,
                        frame.bottom[0] - 2 * spec.divider_min)
    out = {"figure": key, "scan": spec.scan, "corner_ages": corners, "dividers": divs, "frame": {
        "bottom": [float(v) for v in frame.bottom], "left": [float(v) for v in frame.left],
        "right": [float(v) for v in frame.right]}, "axes": axes.record(), "reference_line": ref,
        "series": {}}
    px_per_myr = 1 / axes.record()["age_per_px"]
    for name, kind in spec.series.items():
        cands = rings if kind == "circle" else stars
        ages, vals = axes.to_data([c[0] for c in cands], [c[1] for c in cands])
        nodes = list(range(570, -1, -10))
        bins = [[(c[0], c[1], c[2], a, v) for c, a, v in zip(cands, ages, vals) if abs(a - n) <= 5]
                for n in nodes]
        chosen = select_chain(bins, spec.lam)
        weak = spec.ring_min if kind == "circle" else 75.0
        rows, flags = [], {}
        for n, b, c in zip(nodes, bins, chosen):
            if c is None:
                flags[n] = "missing"
                continue
            others = [o for o in b if o is not c]
            note = []
            if c[2] < weak:
                note.append(f"weak score {c[2]:.0f}")
            if others:
                note.append("alternatives " + "; ".join(
                    f"({o[0]:.1f},{o[1]:.1f}) s={o[2]:.0f} v={o[4]:.3f}" for o in others))
            if note:
                flags[n] = "; ".join(note)
            rows.append({"node_Ma": n, "age_Ma": float(c[3]), "value": float(c[4]),
                         "x_px": float(c[0]), "y_px": float(c[1]), "score": float(c[2]),
                         "dx_px": float((c[3] - n) * px_per_myr)})
        out["series"][name] = {"kind": kind, "markers": rows, "flags": flags}
    for (name, node), cover in spec.hidden.items():
        s = out["series"][name]
        if s["flags"].get(node) == "missing":
            m = dict(next(r_ for r_ in out["series"][cover]["markers"] if r_["node_Ma"] == node))
            s["markers"].append(m)
            s["markers"].sort(key=lambda r_: -r_["node_Ma"])
            s["flags"][node] = (f"imputed: the star is hidden under the {cover} marker, whose "
                                f"centre is used")
    tmpl = ring(spec.ring_r, spec.ring_w)
    for (name, node), (ax_, ay_) in spec.repick.items():
        h = int(round(spec.min_sep * 0.6))
        win = (int(ax_) - 3 * h, int(ay_) - 3 * h, int(ax_) + 3 * h + 1, int(ay_) + 3 * h + 1)
        cands = (match(ink, tmpl, win, 1, 0.0) if spec.series[name] == "circle"
                 else core_fill(ink, win, min_fill=0.0, min_sep=1))
        x, y, sc = max(cands, key=lambda c: c[2] - 1e3 * (abs(c[0] - ax_) > h or abs(c[1] - ay_) > h))
        a, v = axes.to_data(x, y)
        s = out["series"][name]
        s["markers"] = [m for m in s["markers"] if m["node_Ma"] != node] + [{
            "node_Ma": node, "age_Ma": float(a), "value": float(v), "x_px": float(x),
            "y_px": float(y), "score": float(sc), "dx_px": float((a - node) * px_per_myr)}]
        s["markers"].sort(key=lambda r_: -r_["node_Ma"])
        s["flags"][node] = ("re-picked: the detector chose the line junction beside the marker; "
                            "centre verified on the overlay against the blind trace")
    for (name, node), why in spec.uncertain.items():
        s = out["series"][name]
        s["flags"][node] = "uncertain: " + why + ("; " + s["flags"][node] if node in s["flags"] else "")
    return out


SOURCES = {
    "b91": ("berner1991.pdf", 300, "07ba517ba6810c9ad2394382f6dd3b313380383b1130d7482515e16bf2c9c1a8"),
    "b90": ("berner1990.pdf", 600, "b53fa9ee12ac9eece8c6e828afc460ba98dbee0dbdea3b99c4a4637664167b7a"),
}
PAGES = {"fig2": 7, "fig3": 8, "fig4": 12, "fig18": 31, "fig20": 33, "b90fig5": 5}


def write_outputs(out_dir: str | Path = "models/carbon_cycle/digitised") -> None:
    """Trace every figure; write one CSV per series and a calibration record."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    record = {}
    for key in FIGURES:
        t = trace(key)
        pdf, ppi, sha = SOURCES[t["scan"].split("/")[0]]
        record[key] = {"pdf": pdf, "pdf_sha256": sha, "pdf_page": PAGES[key], "ppi": ppi,
                       "frame": t["frame"], "axes": t["axes"], "corner_ages": t["corner_ages"],
                       "reference_line": t["reference_line"]}
        if t["dividers"] is not None:
            record[key]["divider_candidates"] = t["dividers"]
            record[key]["dividers_matched"] = match_dividers(t["dividers"])
        for name, s in t["series"].items():
            rows = ["node_Ma,age_Ma,value,x_px,y_px,score,dx_px,flag"]
            for m in s["markers"]:
                flag = s["flags"].get(m["node_Ma"], "").replace(",", ";")
                rows.append(f"{m['node_Ma']},{m['age_Ma']:.3f},{m['value']:.5f},{m['x_px']:.2f},"
                            f"{m['y_px']:.2f},{m['score']:.1f},{m['dx_px']:.2f},{flag}")
            (out / f"{key}_{name}.csv").write_text("\n".join(rows) + "\n", newline="\n")
    write_json(out / "calibration.json", record)


if __name__ == "__main__":
    write_outputs()
