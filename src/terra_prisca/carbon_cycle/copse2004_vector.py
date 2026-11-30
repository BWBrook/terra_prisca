"""Read the vector figures of Bergman, Lenton & Watson (2004) from the AJS scan.

The scan stays in ``local/`` (gitignored); this module and its outputs carry
only coordinates. SigmaPlot exported the line art as stroked paths, with
dashed and dotted curves stored as dash geometry rather than as a dash
pattern, and with coordinates on a 0.21-pt device grid. A curve is therefore
recovered as the set of vertices of its dashes (or the centres of its dots),
mapped to data through a linear fit to the axis tick marks.

SigmaPlot draws each curve as one left-to-right sweep, in legend order, before
any constraint lines, data markers or legend. A panel's curves are therefore
the leading runs of strokes inside its frame, split wherever the pen jumps
back to the left or the line width or grey level changes, and named in legend
order (``Panel.runs``). A curve drawn right to left (Berner & Canfield's in
Fig. 7A) ends the run before it at its first stroke, which starts far from where that run ended. Fig. 2's runs are named by line style alone, which
checks its legend order independently (CP-R5).

Protocol declared on board thread 201 (message 4058, reading R11; CP-R5, CP-R8).
"""

from __future__ import annotations

import csv
import itertools
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

PDF = Path("local/sources/copse/bergman_lenton_watson2004.pdf")
OUT = Path("models/carbon_cycle/digitised")
TICK_LEN = (2.5, 4.0)  # pt; SigmaPlot's ticks here are 2.85-3.24 pt
BACKSTEP = 1.0         # pt; a stroke starting further left than the previous one's start begins a new run
LEAP = 20.0            # pt; so does one starting further than this from the previous one's end
EDGE = 0.3             # pt; a vertex this close to the top or bottom of the frame may be clipped there


def page_paths(page_index: int, pdf: Path = PDF) -> list[dict]:
    """Stroked and filled paths on one page, split into subpaths, in PDF user space (y up)."""
    from pdfminer.pdfdevice import PDFDevice
    from pdfminer.pdfinterp import PDFPageInterpreter, PDFResourceManager
    from pdfminer.pdfpage import PDFPage
    from pdfminer.utils import apply_matrix_pt

    class Recorder(PDFDevice):
        def __init__(self, rsrc):
            super().__init__(rsrc)
            self.paths: list[dict] = []

        def paint_path(self, gstate, stroke, fill, evenodd, path):
            subs, cur = [], []
            for op in path:
                pts = [apply_matrix_pt(self.ctm, (op[i], op[i + 1])) for i in range(1, len(op) - 1, 2)]
                if op[0] == "m":
                    if len(cur) > 1:
                        subs.append(cur)
                    cur = [pts[0]]
                elif op[0] in "lcvy":
                    cur.append(pts[-1])
                elif op[0] == "h" and cur:
                    cur.append(cur[0])
            if len(cur) > 1:
                subs.append(cur)
            col = gstate.scolor
            grey = float(col[0] if isinstance(col, (list, tuple)) and col else col or 0.0)
            self.paths.append({"subs": [np.array(s, float) for s in subs], "stroke": bool(stroke),
                               "fill": bool(fill), "lw": float(gstate.linewidth), "grey": grey})

    with open(pdf, "rb") as f:
        rsrc = PDFResourceManager()
        dev = Recorder(rsrc)
        interp = PDFPageInterpreter(rsrc, dev)
        for i, page in enumerate(PDFPage.get_pages(f)):
            if i == page_index:
                interp.process_page(page)
                return dev.paths
    raise IndexError(page_index)


def length(s: np.ndarray) -> float:
    return float(np.sum(np.hypot(*np.diff(s, axis=0).T)))


@dataclass(frozen=True)
class Panel:
    """One plot frame: page, frame corners (PDF user space), tick values and curve names."""

    name: str
    page: int
    frame: tuple[float, float, float, float]  # x0, x1, y0, y1
    x_ticks: tuple[float, ...]                # data values of the bottom ticks, left to right
    y_ticks: tuple[float, ...]                # data values of the left ticks, bottom to top
    curves: tuple[str, ...] = ()              # the leading runs inside the frame, in legend order
    right_ticks: tuple[float, ...] = ()       # data values of the right-hand ticks, bottom to top
    right_curves: tuple[str, ...] = ()        # curves read against the right-hand axis

    def strokes(self, paths: list[dict]) -> list[tuple[tuple[float, float], np.ndarray]]:
        """Stroked subpaths with their style, (line width, grey level), in drawing order."""
        return [((round(p["lw"], 2), round(p["grey"], 2)), s) for p in paths if p["stroke"] for s in p["subs"]]

    def tick_positions(self, paths: list[dict], axis: str) -> list[float]:
        """Positions of the tick marks that touch one axis of the frame."""
        x0, x1, y0, y1 = self.frame
        out = set()
        for _, s in self.strokes(paths):
            if len(s) != 2 or not TICK_LEN[0] <= length(s) <= TICK_LEN[1]:
                continue
            horizontal, vertical = abs(s[0, 1] - s[1, 1]) < 1e-3, abs(s[0, 0] - s[1, 0]) < 1e-3
            touches = ((axis == "left" and abs(s[:, 0].max() - x0) < 0.05)
                       or (axis == "right" and abs(s[:, 0].min() - x1) < 0.05))
            if horizontal and touches and y0 - 0.5 <= s[0, 1] <= y1 + 0.5:
                out.add(round(float(s[0, 1]), 3))
            if vertical and axis == "bottom" and abs(s[:, 1].max() - y0) < 0.05 and x0 - 0.5 <= s[0, 0] <= x1 + 0.5:
                out.add(round(float(s[0, 0]), 3))
        return sorted(out)

    def calibration(self, paths: list[dict]) -> dict:
        """Linear maps x -> age and y -> value fitted to the tick marks, with residuals."""
        cal: dict = {}
        for axis, key, ticks in (("bottom", "x", self.x_ticks), ("left", "y", self.y_ticks),
                                 ("right", "y2", self.right_ticks)):
            if not ticks:
                continue
            pos = self.tick_positions(paths, axis)
            if len(pos) != len(ticks):
                raise ValueError(f"{self.name}: found {len(pos)} {axis} ticks, expected {len(ticks)}")
            b, a = np.polyfit(pos, ticks, 1)
            cal |= {f"a{key}": a, f"b{key}": b, f"{key}_tick_pos": pos,
                    f"{key}_resid": np.asarray(ticks) - (a + b * np.asarray(pos))}
        return cal

    def inside(self, paths: list[dict], tol: float = 0.01) -> list[tuple[tuple[float, float], np.ndarray]]:
        """Stroked subpaths within the frame, less the frame itself, in drawing order."""
        x0, x1, y0, y1 = self.frame
        out = []
        for style, s in self.strokes(paths):
            if s[:, 0].min() < x0 - tol or s[:, 0].max() > x1 + tol or s[:, 1].min() < y0 - tol or s[:, 1].max() > y1 + tol:
                continue
            on_v = np.ptp(s[:, 0]) < 0.05 and min(abs(s[0, 0] - x0), abs(s[0, 0] - x1)) < 0.1 and np.ptp(s[:, 1]) > 50
            on_h = np.ptp(s[:, 1]) < 0.05 and min(abs(s[0, 1] - y0), abs(s[0, 1] - y1)) < 0.1 and np.ptp(s[:, 0]) > 50
            box = len(s) >= 4 and np.ptp(s[:, 0]) > 0.9 * (x1 - x0) and np.ptp(s[:, 1]) > 0.9 * (y1 - y0)
            if not (on_v or on_h or box):
                out.append((style, s))
        return out

    def runs(self, paths: list[dict]) -> list[tuple[tuple[float, float], list[np.ndarray]]]:
        """The strokes inside the frame grouped into runs, each one left-to-right sweep in one style.

        A run ends where the style changes, or a stroke starts left of the previous stroke's start, or
        far from its end: consecutive strokes of one curve are never more than a dash gap apart.
        """
        runs: list[tuple[tuple[float, float], list[np.ndarray]]] = []
        prev = None
        for style, s in self.inside(paths):
            if (prev is None or style != prev[0] or s[0, 0] < prev[1] - BACKSTEP
                    or math.dist(s[0], prev[2]) > LEAP):
                runs.append((style, []))
            runs[-1][1].append(s)
            prev = (style, s[0, 0], s[-1])
        return runs

    def points(self, paths: list[dict] | None = None) -> dict[str, np.ndarray]:
        """The named curves as (age Ma, value, on_edge) rows, oldest first.

        A dash gives its vertices and a dot its centre. on_edge marks a vertex within EDGE of the top or
        bottom of the frame, where the plotted curve may be clipped.
        """
        paths = page_paths(self.page) if paths is None else paths
        cal = self.calibration(paths)
        runs = self.runs(paths)
        if len(runs) < len(self.curves):
            raise ValueError(f"{self.name}: {len(runs)} runs for {len(self.curves)} named curves")
        y0, y1 = self.frame[2:]
        out = {}
        for label, (_, run) in zip(self.curves, runs):
            pts = np.vstack([s.mean(axis=0, keepdims=True) if length(s) < 0.5 else s for s in run])
            key = "y2" if label in self.right_curves else "y"
            age = cal["ax"] + cal["bx"] * pts[:, 0]
            value = cal[f"a{key}"] + cal[f"b{key}"] * pts[:, 1]
            edge = (np.abs(pts[:, 1] - y0) < EDGE) | (np.abs(pts[:, 1] - y1) < EDGE)
            rows = np.column_stack([age, value, edge.astype(float)])
            out[label] = rows[np.argsort(-rows[:, 0], kind="stable")]
        return out


def signature(run: list[np.ndarray]) -> tuple[float, float]:
    """(median stroke length in pt, fraction of dots) of a run: its dash pattern."""
    L = np.array([length(s) for s in run])
    return float(np.median(L)), float(np.mean(L < 0.5))


def pattern(run: list[np.ndarray]) -> tuple[int, bool, float]:
    """A run's dash pattern: (dots between dashes, solid?, full dash length in pt).

    Works alike on a whole curve and on its short legend sample: the dot count is the commonest number
    of dots between successive dashes (-1 for dots only), and the dash length is the median dash, or the
    longest of a short sample's few dashes, whose end pieces are cut.
    """
    L = np.array([length(s) for s in run])
    dash = np.flatnonzero(L >= 0.5)
    if not len(dash):
        return -1, False, 0.0  # dots only
    gaps = [int(np.sum(L[i + 1:j] < 0.5)) for i, j in itertools.pairwise(dash)]
    dots = int(np.bincount(gaps).argmax()) if gaps else 0
    full = float(np.median(L[dash])) if len(dash) > 3 else float(L[dash].max())
    return dots, len(dash) == 1 or full > 40.0, full


def legend_box(panel: Panel, paths: list[dict], panels: tuple[Panel, ...]) -> tuple[float, float, float, float]:
    """The panel's legend box: a thin stroked rectangle centred in its frame, or else the nearest one below
    it that is centred in no other frame."""
    boxes = []
    for p in paths:
        for s in p["subs"]:
            if p["stroke"] and len(s) == 5 and 40 < np.ptp(s[:, 0]) < 250 and 15 < np.ptp(s[:, 1]) < 120:
                boxes.append((s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()))

    def centred(b, f):
        cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
        return f[0] <= cx <= f[1] and f[2] <= cy <= f[3]
    inside = [b for b in boxes if centred(b, panel.frame)]
    if inside:
        return inside[0]
    others = [q.frame for q in panels if q.page == panel.page and q.name != panel.name]
    below = [b for b in boxes if b[3] <= panel.frame[2] and not any(centred(b, f) for f in others)]
    return max(below, key=lambda b: b[3])


def legend_rows(panel: Panel, paths: list[dict], panels: tuple[Panel, ...]) -> list[tuple[tuple[float, float], list]]:
    """The legend's line samples, top to bottom, each as (style, strokes).

    Only strokes drawn after the box count: lines of the plot itself can pass behind the legend.
    """
    box = legend_box(panel, paths, panels)
    bx0, bx1, by0, by1 = box
    rows: dict[float, tuple[tuple[float, float], list[np.ndarray]]] = {}
    drawn = False
    for p in paths:
        if not p["stroke"]:
            continue
        for s in p["subs"]:
            if not drawn:
                drawn = len(s) == 5 and (s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()) == box
                continue
            inside = bx0 < s[:, 0].min() and s[:, 0].max() < bx1 and by0 < s[:, 1].min() and s[:, 1].max() < by1
            if inside and np.ptp(s[:, 1]) < 0.05:
                y = round(float(s[0, 1]), 1)
                rows.setdefault(y, ((round(p["lw"], 2), round(p["grey"], 2)), []))[1].append(s)
    return [rows[y] for y in sorted(rows, reverse=True)]


def legend_matches(panel: Panel, paths: list[dict], panels: tuple[Panel, ...] = ()) -> list[bool]:
    """For each named curve, whether its style, dots and dash length match the legend row in its place."""
    out = []
    for (style, run), (lstyle, sample) in zip(panel.runs(paths)[:len(panel.curves)], legend_rows(panel, paths, panels)):
        (d1, s1, l1), (d2, s2, l2) = pattern(run), pattern(sample)
        same_dash = s1 or abs(l1 - l2) <= 0.25 * max(l1, l2)
        out.append(abs(style[0] - lstyle[0]) < 0.02 and style[1] == lstyle[1] and d1 == d2 and s1 == s2 and same_dash)
    return out


X550 = (500, 400, 300, 200, 100, 0)
PO2 = (0.0, 0.5, 1.0, 1.5, 2.0)
D13C = (-1, 0, 1, 2, 3, 4)
FIG2 = Panel("fig2", 9, (115.40, 427.99, 430.07, 655.34), X550, (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75))
PANELS = (
    Panel("fig3a", 21, (118.45, 426.18, 425.28, 646.69), X550, PO2, ("run 1", "run 2", "run 9", "run 3")),
    Panel("fig3b", 21, (118.66, 426.18, 153.14, 374.55), X550, PO2, ("run 1", "run 4", "run 5")),
    Panel("fig3c", 22, (117.38, 417.61, 429.15, 645.38), (300, 200, 100, 0), PO2, ("run 1", "run 7", "run 6")),
    Panel("fig5", 24, (110.22, 430.28, 424.61, 655.28), X550, (12, 14, 16, 18, 20, 22, 24),
          ("run 1", "run 7", "run 9")),
    Panel("fig6a", 25, (111.41, 394.65, 440.88, 644.87), X550, (1.0, 1.5, 2.0, 2.5, 3.0, 3.5),
          ("P run 1", "P run 2", "N run 1", "N run 2"), (20, 30, 40, 50), ("N run 1", "N run 2")),
    Panel("fig6b", 25, (113.71, 396.95, 160.14, 364.13), X550, (0, 10, 20, 30, 40), ("run 1", "run 2", "run 8")),
    Panel("fig6c", 26, (112.80, 424.94, 412.77, 637.50), X550, (0, 10, 20, 30, 40), ("run 1", "run 2", "run 8")),
    Panel("fig7a", 28, (116.99, 423.79, 433.62, 654.58), X550, (4, 6, 8, 10), ("run 1", "run 7", "run 2")),
    Panel("fig7b", 28, (116.99, 423.79, 147.89, 368.84), X550, (0, 2, 4, 6, 8, 10), ("total", "marine", "land")),
    Panel("fig8a", 31, (127.87, 408.51, 445.06, 647.18), X550, (-2, 0, 2, 4, 6), ("run 1", "run 2", "run 3")),
    Panel("fig8b", 31, (127.71, 408.36, 151.97, 354.08), X550, D13C, ("run 1", "run 7", "run 6")),
    Panel("fig8c", 32, (126.02, 409.82, 439.40, 643.60), X550, D13C, ("run 1", "run 9", "run 8")),
    Panel("fig8d", 32, (126.21, 409.82, 176.62, 380.82), X550, D13C, ("run 1", "run 11", "run 10")),
    Panel("fig9", 33, (111.65, 430.41, 426.34, 655.91), X550, (0, 10, 20, 30, 40, 50),
          ("run 1", "run 2", "run 3", "run 12", "run 8")),
)


def b_formula(age):
    """Eq. (1), Berner's (1991) eq. (14)."""
    age = np.asarray(age, float)
    return np.where(age >= 150.0, 0.75, 0.75 + 0.25 * (1.0 - np.exp(-0.03 * (150.0 - age))))


DRAWING_ORDER = ("U", "D", "E", "W", "B")


def fig2_runs(paths: list[dict]) -> list[list[np.ndarray]]:
    """Fig. 2's runs inside its frame, in drawing order."""
    return [run for _, run in FIG2.runs(paths)]


def run_style(run: list[np.ndarray]) -> str:
    """The forcing a run belongs to, from its line style alone (Fig. 2's legend).

    E is the only solid curve; D is dotted; U has long dashes (9-15 pt) and W medium ones (4.5-9 pt);
    B is dash-dot, the only curve that mixes dashes and dots.
    """
    L = np.array([length(s) for s in run])
    dots = L < 0.5
    if L.max() > 15.0:
        return "E"
    if dots.all():
        return "D"
    if dots.any():
        return "B"
    return "U" if np.median(L) > 9.0 else "W"


def fig2_curves(paths: list[dict] | None = None) -> dict[str, np.ndarray]:
    """Fig. 2's five forcings as arrays of (age Ma, value), sorted by age, oldest first.

    Membership comes from the drawing order and line style (``fig2_runs``, ``run_style``), never from
    the values, so eq. (1) remains an independent check on B. These are the observed points only; the
    modern anchor (all forcings 1 today, p. 401) is added by the model, not here.
    """
    paths = page_paths(FIG2.page) if paths is None else paths
    runs = fig2_runs(paths)
    styles = tuple(run_style(r) for r in runs)
    if sorted(styles) != sorted(DRAWING_ORDER):
        raise ValueError(f"Fig. 2: expected one run per forcing, found styles {styles}")
    named = Panel(FIG2.name, FIG2.page, FIG2.frame, FIG2.x_ticks, FIG2.y_ticks, styles)
    return {k: v[:, :2] for k, v in named.points(paths).items()}


def write_fig2(path: Path = OUT / "copse2004_fig2_forcings.csv") -> Path:
    """Extracted points of Fig. 2, one row per point."""
    curves = fig2_curves()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["curve", "age_Ma", "value"])
        for k in ("D", "U", "E", "W", "B"):
            for a, v in curves[k]:
                w.writerow([k, f"{a:.4f}", f"{v:.5f}"])
    return path


def read_fig2(path: Path = OUT / "copse2004_fig2_forcings.csv") -> dict[str, np.ndarray]:
    out: dict[str, list] = {}
    with open(path) as f:
        for row in csv.DictReader(f):
            out.setdefault(row["curve"], []).append((float(row["age_Ma"]), float(row["value"])))
    return {k: np.array(v) for k, v in out.items()}


FIGURES_CSV = OUT / "copse2004_figures.csv"


def write_figures(path: Path = FIGURES_CSV) -> Path:
    """Every named curve of Figs 3 and 5-9, one row per observed point."""
    path.parent.mkdir(parents=True, exist_ok=True)
    pages: dict[int, list[dict]] = {}
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["panel", "curve", "age_Ma", "value", "on_edge"])
        for panel in PANELS:
            paths = pages.setdefault(panel.page, page_paths(panel.page))
            for label, rows in panel.points(paths).items():
                for a, v, e in rows:
                    w.writerow([panel.name, label, f"{a:.4f}", f"{v:.5f}", int(e)])
    return path


def read_figures(path: Path = FIGURES_CSV) -> dict[tuple[str, str], np.ndarray]:
    """{(panel, curve): rows of (age Ma, value, on_edge)}, in file order (oldest first)."""
    out: dict[tuple[str, str], list] = {}
    with open(path) as f:
        for row in csv.DictReader(f):
            out.setdefault((row["panel"], row["curve"]), []).append(
                (float(row["age_Ma"]), float(row["value"]), float(row["on_edge"])))
    return {k: np.array(v) for k, v in out.items()}


if __name__ == "__main__":
    print(write_fig2())
    print(write_figures())
