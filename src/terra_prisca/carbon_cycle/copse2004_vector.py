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
    """Eq. (1)."""
    age = np.asarray(age, float)
    return np.where(age >= 150.0, 0.75, 0.75 + 0.25 * (1.0 - np.exp(-0.03 * (150.0 - age))))


def _to_data(cal: dict, pts: np.ndarray) -> np.ndarray:
    return np.column_stack([cal["ax"] + cal["bx"] * pts[:, 0], cal["ay"] + cal["by"] * pts[:, 1]])


def fig2_curves(paths: list[dict] | None = None) -> dict[str, np.ndarray]:
    """Fig. 2's five forcings as arrays of (age Ma, value), sorted by age, oldest first.

    Classes by dash geometry: E is the only solid curve; D is dotted (dots of
    zero length in dense chains, 1.06 pt apart); U has long dashes (9-15 pt);
    W has medium dashes (4.5-9 pt); B is dash-dot, medium dashes with single
    dots between them, and sits on eq. (1). Short pieces (0.5-4.5 pt) are
    dash remnants at turns and are assigned to the nearest dashed curve.
    """
    paths = page_paths(FIG2.page) if paths is None else paths
    cal = FIG2.calibration(paths)
    subs = FIG2.inside(paths)
    dots, medium, long_, short, solid = [], [], [], [], []
    for s in subs:
        L = length(s)
        if L < 0.5:
            dots.append(s.mean(axis=0))
        elif L < 4.5:
            short.append(s)
        elif L < 9.0:
            medium.append(s)
        elif L < 15.0:
            long_.append(s)
        else:
            solid.append(s)
    dots = np.array(dots)
    # D's dots form a chain 2.2-2.9 pt apart; B's come in pairs 2.6 pt apart, one pair
    # per dash-dot-dot period of ~27 Myr, on eq. (1). A dot is D's if it has two
    # neighbours within 3.6 pt or lies off eq. (1).
    d2 = np.sort(np.hypot(dots[:, None, 0] - dots[None, :, 0], dots[:, None, 1] - dots[None, :, 1]), axis=1)
    dd = _to_data(cal, dots)
    on_b = np.abs(dd[:, 1] - b_formula(dd[:, 0])) < 0.004
    in_d = (d2[:, 2] < 3.6) | ~on_b
    D = dd[in_d]
    b_dots = dd[~in_d]
    E = _to_data(cal, np.vstack(solid))
    # Any dash lying on eq. (1) within 0.004 is B's. W's plateau is drawn at 0.744,
    # 0.8 pt below B's 0.750, so the two never share a dash.
    B_pts, W_pts, U_pts = [b_dots], [], []
    for group, home in ((medium, W_pts), (long_, U_pts)):
        for s in group:
            d = _to_data(cal, s)
            (B_pts if np.all(np.abs(d[:, 1] - b_formula(d[:, 0])) < 0.004) else home).append(d)
    for s in short:
        d = _to_data(cal, s)
        if np.all(np.abs(d[:, 1] - b_formula(d[:, 0])) < 0.004):
            B_pts.append(d)
            continue
        du = np.mean(np.abs(d[:, 1] - series(np.vstack(U_pts), d[:, 0])))
        dw = np.mean(np.abs(d[:, 1] - series(np.vstack(W_pts), d[:, 0])))
        (U_pts if du < dw else W_pts).append(d)
    out = {"D": D, "U": np.vstack(U_pts), "E": E, "W": np.vstack(W_pts), "B": np.vstack(B_pts)}
    return {k: v[np.argsort(-v[:, 0], kind="stable")] for k, v in out.items()}


def series(points: np.ndarray, ages) -> np.ndarray:
    """Linear interpolation through extracted (age, value) points; duplicate ages are averaged."""
    a, inv = np.unique(np.round(points[:, 0], 6), return_inverse=True)
    v = np.bincount(inv, weights=points[:, 1]) / np.bincount(inv)
    return np.interp(np.asarray(ages, float), a, v)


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
