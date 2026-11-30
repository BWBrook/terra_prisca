"""Read the vector figures of Bergman, Lenton & Watson (2004) from the AJS scan.

The scan stays in ``local/`` (gitignored); this module and its outputs carry
only coordinates. SigmaPlot exported the line art as stroked paths, with
dashed and dotted curves stored as dash geometry rather than as a dash
pattern, and with coordinates on a 0.21-pt device grid. A curve is therefore
recovered as the set of vertices of its dashes (or the centres of its dots),
mapped to data through a linear fit to the axis tick marks.

Protocol declared on board thread 201 (message 4058, reading R11).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

PDF = Path("local/sources/copse/bergman_lenton_watson2004.pdf")
OUT = Path("models/carbon_cycle/digitised")
TICK_LEN = (2.5, 4.0)  # pt; SigmaPlot ticks here are 3.18 pt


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
            self.paths.append({"subs": [np.array(s, float) for s in subs], "stroke": bool(stroke),
                               "fill": bool(fill), "lw": float(gstate.linewidth)})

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
    """One plot frame: page, frame corners (PDF user space) and tick values."""

    name: str
    page: int
    frame: tuple[float, float, float, float]  # x0, x1, y0, y1
    x_ticks: tuple[float, ...]  # data values of the bottom ticks, left to right
    y_ticks: tuple[float, ...]  # data values of the left ticks, bottom to top

    def segments(self, paths: list[dict]) -> list[np.ndarray]:
        return [s for p in paths if p["stroke"] for s in p["subs"]]

    def calibration(self, paths: list[dict]) -> dict:
        """Linear maps x -> age and y -> value fitted to the tick marks, with residuals."""
        x0, x1, y0, y1 = self.frame
        xt, yt = set(), set()
        for s in self.segments(paths):
            if len(s) != 2 or not TICK_LEN[0] <= length(s) <= TICK_LEN[1]:
                continue
            if abs(s[0, 1] - s[1, 1]) < 1e-3 and max(s[:, 0]) <= x0 + 0.01 and y0 - 0.5 <= s[0, 1] <= y1 + 0.5:
                yt.add(round(float(s[0, 1]), 3))
            if abs(s[0, 0] - s[1, 0]) < 1e-3 and max(s[:, 1]) <= y0 + 0.01 and x0 - 0.5 <= s[0, 0] <= x1 + 0.5:
                xt.add(round(float(s[0, 0]), 3))
        xt, yt = sorted(xt), sorted(yt)
        if len(xt) != len(self.x_ticks) or len(yt) != len(self.y_ticks):
            raise ValueError(f"{self.name}: found {len(xt)} x and {len(yt)} y ticks, "
                             f"expected {len(self.x_ticks)} and {len(self.y_ticks)}")
        bx, ax = np.polyfit(xt, self.x_ticks, 1)
        by, ay = np.polyfit(yt, self.y_ticks, 1)
        return {"ax": ax, "bx": bx, "ay": ay, "by": by,
                "x_resid": np.asarray(self.x_ticks) - (ax + bx * np.asarray(xt)),
                "y_resid": np.asarray(self.y_ticks) - (ay + by * np.asarray(yt)),
                "x_tick_pos": xt, "y_tick_pos": yt}

    def inside(self, paths: list[dict], tol: float = 0.01) -> list[np.ndarray]:
        """Stroked subpaths within the frame, less the frame itself."""
        x0, x1, y0, y1 = self.frame
        out = []
        for s in self.segments(paths):
            if s[:, 0].min() < x0 - tol or s[:, 0].max() > x1 + tol or s[:, 1].min() < y0 - tol or s[:, 1].max() > y1 + tol:
                continue
            on_v = np.ptp(s[:, 0]) < 0.05 and min(abs(s[0, 0] - x0), abs(s[0, 0] - x1)) < 0.1 and np.ptp(s[:, 1]) > 50
            on_h = np.ptp(s[:, 1]) < 0.05 and min(abs(s[0, 1] - y0), abs(s[0, 1] - y1)) < 0.1 and np.ptp(s[:, 0]) > 50
            box = len(s) >= 4 and np.ptp(s[:, 0]) > 0.9 * (x1 - x0) and np.ptp(s[:, 1]) > 0.9 * (y1 - y0)
            if not (on_v or on_h or box):
                out.append(s)
        return out


FIG2 = Panel("fig2", 9, (115.40, 427.99, 430.07, 655.34), (500, 400, 300, 200, 100, 0),
             (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75))


def b_formula(age):
    """Eq. (1), Berner's (1991) eq. (14)."""
    age = np.asarray(age, float)
    return np.where(age >= 150.0, 0.75, 0.75 + 0.25 * (1.0 - np.exp(-0.03 * (150.0 - age))))


def _to_data(cal: dict, pts: np.ndarray) -> np.ndarray:
    return np.column_stack([cal["ax"] + cal["bx"] * pts[:, 0], cal["ay"] + cal["by"] * pts[:, 1]])


DRAWING_ORDER = ("U", "D", "E", "W", "B")


def fig2_runs(paths: list[dict]) -> list[list[np.ndarray]]:
    """Stroked subpaths inside Fig. 2's frame in drawing order, split where the pen returns to the left edge.

    SigmaPlot draws each curve as one left-to-right sweep (550 Ma to the present) in its own line
    style, so a subpath that starts at the left edge after the previous one ended well to the right
    begins the next curve.
    """
    x0 = FIG2.frame[0]
    runs: list[list[np.ndarray]] = []
    prev = None
    for s in FIG2.inside(paths):
        if prev is None or (s[0, 0] < x0 + 1.0 and prev > x0 + 50.0):
            runs.append([])
        runs[-1].append(s)
        prev = s[:, 0].max()
    return runs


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
    the values, so eq. (1) remains an independent check on B. A dash contributes its vertices and a dot
    its centre. These are the observed points only; the modern anchor (all forcings 1 today, p. 401)
    is added by the model, not here.
    """
    paths = page_paths(FIG2.page) if paths is None else paths
    cal = FIG2.calibration(paths)
    runs = fig2_runs(paths)
    styles = tuple(run_style(r) for r in runs)
    if sorted(styles) != sorted(DRAWING_ORDER):
        raise ValueError(f"Fig. 2: expected one run per forcing, found styles {styles}")
    out = {}
    for k, run in zip(styles, runs):
        pts = np.vstack([s.mean(axis=0, keepdims=True) if length(s) < 0.5 else s for s in run])
        d = _to_data(cal, pts)
        out[k] = d[np.argsort(-d[:, 0], kind="stable")]
    return out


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


if __name__ == "__main__":
    print(write_fig2())
