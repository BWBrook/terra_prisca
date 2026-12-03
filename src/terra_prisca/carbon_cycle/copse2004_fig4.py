"""COPSE Fig. 4: pCO2 of runs 1, 7 and 9 against the trace of the paper's raster figure.

    uv run python -m terra_prisca.carbon_cycle.copse2004_fig4

The rules were frozen, with the trace, before any model pCO2 series was set beside the trace (board
thread 201, the Fig. 4 freeze). Model pCO2 statistics were already known from Tier 1's printed checks.

* Targets: the points of ``copse2004_raster``, run 1's clean columns and every column of the dashes
  of runs 7 and 9. The primary support is the points that are not steep; steep points (an age error
  of half a point there moves the value by more than half a point) are scored apart. Run 1's
  crossed, ambiguous, merged and obscured columns are not scored; their counts are in the trace's
  calibration record.
* Model: pCO2 = 280 ppmv x A (the caption's PAL), joined linearly between whole Ma. Residuals are
  model minus figure, in ppmv and in PAL. A run that stops is scored only at ages before it stopped.
* Precision: Fig. 4 draws no curve twice, so, as for every unrepeated panel in Tier 1, the precision
  is half a point of the axis, 13.47 ppmv. A curve is within drawing precision when its RMS residual
  is at most twice that. The reading precision is reported, not used: the blind second trace
  (Codex) and the threshold sweep.
* Cases: on the reconstruction default at the freeze, R1(b) with R4(a)'s held spin-up Sun (pinned since
  R4(b) became the default, CP-R57): runs 1, 7 and 9; run 1 under each other single
  reading that can move pCO2 (R3(a), R3(a'), R3(c), R3(d), R4(b), R5(b), R7(b), R12(b), R13(b));
  and the ten nulls, against run 1's targets. Under R1(a), the printed product: runs 1, 7 and 9.
  R8 and R10 act only on the isotopes and R9(b) acts in no run (Tier 1), so they are not cases.
* Printed values (supplementary: the Tier 1 checks of the model stand as scored). The six printed
  pCO2 checks are taken from the figure on its scored points alone, never across a gap. The support
  is complete when points lie within 1 Myr of both ends of the window and no gap inside it exceeds
  5 Myr; otherwise it is labelled incomplete. An extremum's age is the span of point ages within
  1 px (6.46 ppmv) of the extremum, and agrees when the span overlaps the interval. Inequalities are
  strict. The model's statistic on the same ages is given beside the figure's, and the model's own
  over the whole window beside both. The early Paleozoic maximum over the Permo-Carboniferous
  minimum ("an order of magnitude drop", p. 420) is reported without a verdict.
"""

from __future__ import annotations

import csv
import math
from dataclasses import replace
from pathlib import Path

import numpy as np

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_fidelity as fid
from terra_prisca.carbon_cycle import copse2004_raster as ras

OUT_DIR = fid.OUT_DIR
PRECISION = 0.5 * 6000.0 / ((939 - 11) * 0.24)  # half a point of the axis: 6000 ppmv over 928 px of 0.24 pt
TIE = 6000.0 / 928.0                             # 1 px, ppmv
COVER_END, COVER_GAP = 1.0, 5.0                  # Myr
CHECKS = {"1.6": "run 1", "1.7": "run 1", "1.8": "run 1", "1.9": "run 1", "7.4": "run 7", "9.4": "run 9"}


def cases() -> dict[str, tuple[str, m.Reading]]:
    """name -> (the curve whose targets apply, reading)."""
    D = replace(m.FAITHFUL, spinup_sun="held", isotopes="steady", nfix_units="concentrations", forcing_source="fig2",
                ocdeg_taper=False, t_amend="atm", **m.R5A)  # as frozen
    assert D.anox == "quotient"
    out = {}
    for key in ("1", "7", "9"):
        out[f"run {key} R1(b)"] = (f"run {key}", replace(m.RUNS[key], name=f"run {key} R1(b)", spinup_sun="held",
                                                         isotopes="steady", nfix_units="concentrations",
                                                         forcing_source="fig2", ocdeg_taper=False, t_amend="atm",
                                                         **m.R5A))
    for label, kw in (("R3(a)", {"t_amend": "offset"}), ("R3(a')", {"t_amend": "offset_exact"}),
                      ("R3(c)", {"t_amend": "s0"}), ("R3(d)", {"t_amend": "greenhouse"}),
                      ("R4(b)", {"spinup_sun": "evolving"}), ("R5(b)", {"forcing_steps": "linear"}),
                      ("R7(b)", {"cpland_ages": m.R7_STEP}), ("R12(b)", {"w_plateau": "text"}),
                      ("R13(b)", {"b_today": "rescaled"})):
        out[f"run 1 R1(b) {label}"] = ("run 1", replace(D, name=f"run 1 R1(b) {label}", **kw))
    for name, r in m.controls(D).items():
        out[f"null {name} R1(b)"] = ("run 1", r)
    for key in ("1", "7", "9"):
        out[f"run {key} R1(a)"] = (f"run {key}", replace(m.RUNS[key], name=f"run {key} R1(a)", anox="printed",
                                                         spinup_sun="held", isotopes="steady",
                                                         nfix_units="concentrations", forcing_source="fig2", ocdeg_taper=False,
                                                         t_amend="atm", **m.R5A))
    return out


def targets(rows: list[dict] | None = None) -> dict[tuple[str, str], np.ndarray]:
    """(curve, support) -> rows of (age, ppmv), support "primary" or "steep"."""
    rows = ras.read() if rows is None else rows
    out = {}
    for curve in ("run 1", "run 7", "run 9"):
        for support, steep in (("primary", False), ("steep", True)):
            pts = [(r["age_Ma"], r["ppmv"]) for r in rows
                   if r["curve"] == curve and r["status"] == "clean" and r["steep"] == steep]
            out[(curve, support)] = np.array(pts).reshape(-1, 2)
    return out


def model_ppmv(out: dict, ages: np.ndarray) -> np.ndarray:
    return ras.PPM_PER_PAL * np.interp(ages, out["age"][::-1], out["A"][::-1])


def curve_score(out: dict, pts: np.ndarray) -> dict:
    keep = np.ones(len(pts), bool)
    if out["depleted"] is not None:
        keep &= pts[:, 0] > out["depleted"]["age"]
    row = {"n": int(keep.sum()), "precision_ppmv": PRECISION}
    if not keep.any():
        return row | {"status": "missing: no point before the run stopped"}
    ages, fig = pts[keep, 0], pts[keep, 1]
    r = model_ppmv(out, ages) - fig
    i = int(np.argmax(np.abs(r)))
    rms = float(np.sqrt(np.mean(r ** 2)))
    row |= {"oldest_Ma": float(ages.max()), "youngest_Ma": float(ages.min()), "rms_ppmv": rms,
            "rms_PAL": rms / ras.PPM_PER_PAL, "mean_ppmv": float(r.mean()),
            "rms_offset_removed_ppmv": float(np.sqrt(np.mean((r - r.mean()) ** 2))),
            "max_abs_ppmv": float(abs(r[i])), "age_at_max": float(ages[i]),
            "status": "within drawing precision" if rms <= 2 * PRECISION else "beyond drawing precision"}
    if out["depleted"] is not None:
        row["status"] += f"; scored only before {out['depleted']['age']:.2f} Ma"
    return row


def coverage(ages: np.ndarray, window: tuple[float, float]) -> tuple[bool, np.ndarray]:
    """Whether the points cover the window, and which of them lie in it."""
    old, young = window
    inside = (ages <= old) & (ages >= young)
    a = np.sort(ages[inside])
    if not len(a):
        return False, inside
    gaps = np.diff(np.concatenate([[young], a, [old]]))
    complete = bool(a[0] - young <= COVER_END and old - a[-1] <= COVER_END and gaps[1:-1].max(initial=0) <= COVER_GAP)
    return complete, inside


def statistic(ages: np.ndarray, vals: np.ndarray, p: fid.Printed) -> dict:
    """The printed check's statistic, in PAL, over the given points; extrema with their tied spans."""
    v = vals / ras.PPM_PER_PAL
    if p.stat == "range":
        return {"value": f"{v.min():.4g} to {v.max():.4g}", "lo": float(v.min()), "hi": float(v.max())}
    if p.stat in ("min", "argmin"):
        k = int(np.argmin(v))
        tied = ages[v <= v[k] + TIE / ras.PPM_PER_PAL]
    else:
        k = int(np.argmax(v))
        tied = ages[v >= v[k] - TIE / ras.PPM_PER_PAL]
    span = (float(tied.max()), float(tied.min()))
    if p.stat in ("argmin", "argmax"):
        return {"value": f"{span[0]:.1f} to {span[1]:.1f} Ma", "lo": span[1], "hi": span[0], "extremum": float(v[k])}
    return {"value": f"{v[k]:.4g}", "lo": float(v[k]), "hi": float(v[k]), "at_Ma": f"{span[0]:.1f} to {span[1]:.1f}"}


def verdict(s: dict, p: fid.Printed) -> str:
    """Rounding intervals [lo, hi); a stated inequality strict; an extremum's age by overlap."""
    if p.stat in ("argmin", "argmax"):
        return "agrees" if s["lo"] <= p.hi and s["hi"] >= p.lo else "differs"
    lo_ok = s["lo"] > p.lo if math.isinf(p.hi) else s["lo"] >= p.lo
    hi_ok = s["hi"] < p.hi
    return "agrees" if lo_ok and hi_ok else "differs"


def printed_rows(name: str, out: dict | None, figure: dict[str, np.ndarray]) -> list[dict]:
    rows = []
    for p in fid.PRINTED:
        curve = CHECKS.get(p.id)
        if curve is None or (out is not None and not name.startswith(curve + " ")):
            continue
        pts = figure[curve]
        complete, inside = coverage(pts[:, 0], p.window)
        row = {"case": name or "figure", "check": p.id, "curve": curve, "quote": p.quote, "page": p.page,
               "interval": f"[{p.lo:g}, {p.hi:g})", "figure_support": "complete" if complete else "incomplete",
               "n_points": int(inside.sum())}
        if inside.any():
            f = statistic(pts[inside, 0], pts[inside, 1], p)
            row |= {"figure": f["value"], "figure_status": verdict(f, p)} | (
                {"figure_at_Ma": f["at_Ma"]} if "at_Ma" in f else {})
        if out is not None and inside.any():
            ms = statistic(pts[inside, 0], model_ppmv(out, pts[inside, 0]), p)
            row |= {"model_same_ages": ms["value"], "model_same_ages_status": verdict(ms, p)}
            ages = out["age"][(out["age"] <= p.window[0]) & (out["age"] >= p.window[1])]
            mw = statistic(ages, model_ppmv(out, ages), p)
            row |= {"model_window": mw["value"], "model_window_status": verdict(mw, p)}
        rows.append(row)
    return rows


def figure_support() -> dict[str, np.ndarray]:
    """Every scored point of each curve, steep or not, for the printed statistics."""
    t = targets()
    return {c: np.vstack([t[(c, "primary")], t[(c, "steep")]]) for c in ("run 1", "run 7", "run 9")}


def drop(pts: np.ndarray) -> float | None:
    """Early Paleozoic maximum over Permo-Carboniferous minimum, on the given points."""
    ep = pts[(pts[:, 0] <= fid.EARLY_PALEOZOIC[0]) & (pts[:, 0] >= fid.EARLY_PALEOZOIC[1]), 1]
    pc = pts[(pts[:, 0] <= fid.PERMO_CARBONIFEROUS[0]) & (pts[:, 0] >= fid.PERMO_CARBONIFEROUS[1]), 1]
    return float(ep.max() / pc.min()) if len(ep) and len(pc) else None


def score(selected: dict | None = None) -> tuple[list[dict], list[dict]]:
    tg = targets()
    figure = figure_support()
    curve_rows = []
    printed = printed_rows("", None, figure)
    for row in printed:
        row["case"] = "figure"
    selected = cases() if selected is None else selected
    for name, (curve, reading) in selected.items():
        out = m.run(reading)
        for support in ("primary", "steep"):
            curve_rows.append({"case": name, "curve": curve, "support": support} | curve_score(out, tg[(curve, support)]))
        printed += printed_rows(name, out, figure)
        if name in ("run 1 R1(b)", "run 1 R1(a)"):
            pts = figure["run 1"]
            ages = out["age"][out["age"] <= fid.EARLY_PALEOZOIC[0]]
            printed.append({"case": name, "check": "drop", "curve": "run 1",
                            "quote": "an order of magnitude drop", "page": 420,
                            "figure": f"{drop(pts):.3g}",
                            "model_same_ages": f"{drop(np.column_stack([pts[:, 0], model_ppmv(out, pts[:, 0])])):.3g}",
                            "model_window": f"{drop(np.column_stack([ages, model_ppmv(out, ages)])):.3g}"})
    return curve_rows, printed


def write(curve_rows: list[dict], printed: list[dict], out_dir: Path = OUT_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in (("fig4_scores.csv", curve_rows), ("fig4_printed.csv", printed)):
        keys = list(dict.fromkeys(k for r in rows for k in r))
        with open(out_dir / name, "w", newline="") as f:
            w = csv.DictWriter(f, keys, lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == "__main__":
    write(*score())
    print(OUT_DIR)
