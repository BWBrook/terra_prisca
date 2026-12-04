"""COPSE: diagnostics after the Tier 1 freeze, answering Codex's reviews from CP-R24 (thread 201).

    uv run python -m terra_prisca.carbon_cycle.copse2004_supplement

Nothing here changes the frozen Tier 1 scores, which stay pinned to R1(a) in ``copse2004_fidelity``.
Run 11 is pinned to R15(a) in every row computed before CP-R44; its R15(b) rows say so (CP-R44).
Every number was computed after them; each row names the review item, the quantity and its rule, the
case and the value. Cases are on the reconstruction default, R1(b), unless they say R1(a). Writes
``copse2004_scores/supplement.csv``.

* Residuals follow the frozen rule (model minus figure at each drawn vertex, edge vertices dropped)
  unless a row says "every whole Ma": then both curves are sampled at the whole Ma they share.
* A paired comparison subtracts two curves of one panel in the figure and the same two runs in the
  model, which cancels whatever the runs share (CP-R31, R32, R36).
* The coal-ramp intervals are R7's mask, within 5 Myr of the CP_land ramps (360-340 and 295-275 Ma).
* A printed check's figure support is complete when the curve covers every age the statistic uses,
  any subtracted endpoint included, to within 1 Myr (CP-R27). Extremum ages are spans of the whole Ma
  that tie (CP-R25), and inequalities are strict (CP-R35).
"""

from __future__ import annotations

import csv
import json
import math
from dataclasses import replace
from functools import cache
from pathlib import Path

import numpy as np

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_archive as arc
from terra_prisca.carbon_cycle import copse2004_fidelity as fid
from terra_prisca.carbon_cycle import copse2004_fig4 as f4
from terra_prisca.carbon_cycle import copse2004_raster as ras
from terra_prisca.carbon_cycle import copse2004_vector as vec

OUT = fid.OUT_DIR / "supplement.csv"
Q = replace(m.FAITHFUL, spinup_sun="held", isotopes="steady", nfix_units="concentrations",
            forcing_source="fig2", ocdeg_taper=False, t_amend="atm", **m.R5A)  # as computed
P = replace(Q, anox="printed")              # R1(a), the printed product
LAWS = (("R1(b)", "quotient"), ("R1(a)", "printed"))
STRICT = {"9.2", "9.3", "2+3.2", "2+3.3"}  # "> 1.6", "> 1.1", "somewhat higher": equality fails
PRIMARY = (("fig3a", "run 1", "O2", False), ("fig5", "run 1", "T", False), ("fig6a", "P run 1", "PO4", False),
           ("fig6a", "N run 1", "NO3", False), ("fig6b", "run 1", "SO4", False), ("fig6c", "run 1", "Ca", False),
           ("fig7b", "total", "Corg", True), ("fig7b", "marine", "Corg_marine", False),
           ("fig7b", "land", "Corg_land", True), ("fig8a", "run 1", "d13C", False), ("fig9", "run 1", "d34S", False))


@cache
def run(r: m.Reading) -> dict:
    return m.run(r)


def reading(key: str, anox: str = "quotient", **kw) -> m.Reading:
    return replace(m.RUNS[key], anox=anox,
                   **({"spinup_sun": "held", "isotopes": "steady", "nfix_units": "concentrations",
                       "forcing_source": "fig2", "ocdeg_taper": False, "t_amend": "atm"} | m.R5A | kw))


def rms(x) -> float:
    return float(np.sqrt(np.mean(np.square(x))))


def in_ramps(ages: np.ndarray) -> np.ndarray:
    return np.any([(ages <= old) & (ages >= young) for old, young in fid.R7_MASK], axis=0)


def row(item: str, quantity: str, case: str, value, unit: str = "", note: str = "") -> dict:
    return {"item": item, "quantity": quantity, "case": case,
            "value": f"{value:.6g}" if isinstance(value, float) else value, "unit": unit, "note": note}


def residuals(out: dict, panel: str, curve: str, q: str, figs: dict, masked: bool = False):
    """Drawn vertices kept by the frozen rule, and model minus figure there."""
    rows = figs[(panel, curve)]
    keep = (rows[:, 2] == 0) | (q == "Corg_land")
    if masked:
        keep &= ~in_ramps(rows[:, 0])
    if out["depleted"] is not None:
        keep &= rows[:, 0] > out["depleted"]["age"]
    return rows[keep, 0], fid.model_at(out, q, rows[keep, 0]) - rows[keep, 1]


def grid(figs: dict, *keys) -> tuple[np.ndarray, list[np.ndarray]]:
    """The whole Ma every named curve covers, and each curve there."""
    s = [fid._series(figs[k]) for k in keys]
    g = np.arange(max(math.ceil(a[0]) for a, _ in s), min(math.floor(a[-1]) for a, _ in s) + 1.0)
    return g, [np.interp(g, a, v) for a, v in s]


def frozen_scores() -> list[dict]:
    with open(fid.OUT_DIR / "figure_scores.csv") as f:
        return list(csv.DictReader(f))


def frozen_rms(scores, case, panel, curve, support="all") -> float:
    return float(next(r for r in scores if (r["case"], r["panel"], r["curve"], r["support"]) ==
                      (case, panel, curve, support))["rms"])


# --- CP-R29: the oxygen verdict and the sampling; the nutrient gains ---

def r29(figs: dict, prec: dict, scores: list[dict]) -> list[dict]:
    out = []
    for lab, anox in LAWS:
        o = run(reading("1", anox))
        for panel in ("fig3a", "fig3b", "fig3c"):
            _, r = residuals(o, panel, "run 1", "O2", figs)
            g, (f,) = grid(figs, (panel, "run 1"))
            out += [row("CP-R29", f"{panel} O2 RMS, every drawn vertex (the frozen rule)", f"run 1 {lab}", rms(r), "PAL"),
                    row("CP-R29", f"{panel} O2 RMS, every whole Ma", f"run 1 {lab}",
                        rms(fid.model_at(o, "O2", g) - f), "PAL")]
    g, fs = grid(figs, *fid.REPEATS["O2"])
    spread = float(np.median([rms(fs[i] - fs[j]) for i in range(3) for j in range(i + 1, 3)]))
    out += [row("CP-R29", "O2 redraw spread, each pair on its own shared Ma (the frozen precision)", "figure",
                prec["O2"], "PAL", "within means RMS <= twice this"),
            row("CP-R29", f"O2 redraw spread, all three pairs on {g[0]:.0f}-{g[-1]:.0f} Ma", "figure", spread, "PAL")]
    for panel, curve, q in (("fig6a", "P run 1", "PO4"), ("fig6a", "N run 1", "NO3"), ("fig3a", "run 1", "O2")):
        a, b = frozen_rms(scores, "run 1", panel, curve), frozen_rms(scores, "run 1 R1(b)", panel, curve)
        out.append(row("CP-R29", f"{q} RMS ratio, R1(a) over R1(b), frozen scores ({a:.5g} / {b:.5g})",
                       "run 1", a / b))
    return out


# --- CP-R30: carbonate d13C, the mean offset and what is left ---

def r30(figs: dict, r15: str = "R15(a)") -> list[dict]:
    """CP-R30's shape of the d13C residual. Run 11 is pinned to the R15 reading named, R15(a) as computed
    for CP-R30 under the case label "run 11 R1(b)"; R15(b), its default since CP-R44, is labelled as such."""
    out = []
    for panel, curve, key, q in fid.FIGURE_TARGETS:
        if q != "d13C" or (r15 == "R15(b)" and key != "11"):
            continue
        land = m.J_O2 if r15 == "R15(a)" else 0.0
        a, r = residuals(run(reading("11", j_o2_land=land) if key == "11" else reading(key)), panel, curve, q, figs)
        c = r - r.mean()
        ramp = in_ramps(a)
        case = f"run {key} R1(b)" + (" R15(b)" if r15 == "R15(b)" else "")
        out += [row("CP-R30", f"{panel} {curve}: mean residual", case, float(r.mean()), "permil"),
                row("CP-R30", f"{panel} {curve}: residual range", case, f"{r.min():.4g} to {r.max():.4g}", "permil"),
                row("CP-R30", f"{panel} {curve}: RMS with the mean removed", case, rms(c), "permil"),
                row("CP-R30", f"{panel} {curve}: share of the centred squared error in the coal ramps", case,
                    float((c[ramp] ** 2).sum() / (c ** 2).sum())),
                row("CP-R30", f"{panel} {curve}: centred RMS outside the coal ramps", case, rms(c[~ramp]), "permil")]
    return out


# --- CP-R31, R32, R36: paired differences within a panel ---

def paired(figs, panel, a, b, q, out_a, out_b):
    g, (fa, fb) = grid(figs, (panel, a), (panel, b))
    return g, fid.model_at(out_a, q, g) - fid.model_at(out_b, q, g) - (fa - fb), fa - fb


def r31_r32_r36(figs: dict) -> list[dict]:
    out = []
    one = run(reading("1"))
    for lab, r in (("R15(a)", reading("11", j_o2_marine=0.0, j_o2_land=m.J_O2)),
                   ("R15(b)", reading("11", j_o2_marine=0.0, j_o2_land=0.0))):
        g, e, fd = paired(figs, "fig8d", "run 11", "run 1", "d13C", run(r), one)
        k = int(np.argmin(np.abs(g - 290)))
        out += [row("CP-R31", f"fig8d (run 11 - run 1) RMS error, {g[0]:.0f}-{g[-1]:.0f} Ma", f"run 11 {lab} R1(b)",
                    rms(e), "permil"),
                row("CP-R31", "fig8d (run 11 - run 1) error at 290 Ma", f"run 11 {lab} R1(b)", float(e[k]), "permil"),
                row("CP-R31", "fig8d (run 11 - run 1) RMS error outside the coal ramps", f"run 11 {lab} R1(b)",
                    rms(e[~in_ramps(g)]), "permil")]
    out.append(row("CP-R31", "fig8d (run 11 - run 1) RMS if the model gave no difference", "figure", rms(fd), "permil"))
    g, e, fd = paired(figs, "fig8d", "run 10", "run 1", "d13C", run(reading("10")), one)
    switch = np.isin(g, (335.0, 180.0, 30.0))
    out += [row("CP-R32", f"fig8d (run 10 - run 1) RMS error, {g[0]:.0f}-{g[-1]:.0f} Ma", "run 10 R1(b)", rms(e), "permil")]
    out += [row("CP-R32", f"fig8d (run 10 - run 1) error at {a:.0f} Ma (an aragonite switch, p. 426)", "run 10 R1(b)",
                float(v), "permil") for a, v in zip(g[switch], e[switch])]
    out += [row("CP-R32", "share of the squared error at the three switch ages", "run 10 R1(b)",
                float((e[switch] ** 2).sum() / (e ** 2).sum())),
            row("CP-R32", "RMS error at the other ages", "run 10 R1(b)", rms(e[~switch]), "permil")]
    four, five = run(reading("4")), run(reading("5"))
    g, e, fd = paired(figs, "fig3b", "run 4", "run 5", "O2", four, five)
    out += [row("CP-R36", f"fig3b (run 4 - run 5) RMS error, {g[0]:.0f}-{g[-1]:.0f} Ma", "runs 4, 5 R1(b)", rms(e), "PAL"),
            row("CP-R36", "fig3b (run 4 - run 5) RMS if the model gave no difference", "figure", rms(fd), "PAL")]
    for key, o in (("4", four), ("5", five)):
        a, r = residuals(o, "fig3b", f"run {key}", "O2", figs)
        out += [row("CP-R36", f"fig3b run {key} O2 RMS", f"run {key} R1(b)", rms(r), "PAL"),
                row("CP-R36", f"fig3b run {key} O2 RMS outside the coal ramps", f"run {key} R1(b)",
                    rms(r[~in_ramps(a)]), "PAL")]
    for key, what in (("6", "stronger fire"), ("7", "no fire")):
        g, e, fd = paired(figs, "fig3c", f"run {key}", "run 1", "O2", run(reading(key)), one)
        out += [row("CP-R36", f"fig3c (run {key} - run 1) RMS error, {what}", f"run {key} R1(b)", rms(e), "PAL"),
                row("CP-R36", f"fig3c (run {key} - run 1) RMS if the model gave no difference", "figure", rms(fd), "PAL")]
    return out


# --- CP-R33: the nulls under the quotient ---

def r33(figs: dict, prec: dict, scores: list[dict]) -> list[dict]:
    out = []
    base = run(Q)
    b = {t: fid.figure_score(base, Q, t[0], t[1], t[2], figs[t[:2]], 1.0, t[3])["rms"] for t in PRIMARY}
    worse_everywhere = []
    for name, r in m.controls(Q).items():
        o = run(r)
        better = []
        for t in PRIMARY:
            s = fid.figure_score(o, r, t[0], t[1], t[2], figs[t[:2]], 1.0, t[3])
            if "rms" in s and s["rms"] < b[t]:
                better.append(f"{t[0]} {t[1]}: {s['rms']:.5g} < {b[t]:.5g}")
        if better:
            out.append(row("CP-R33", "primary curves where this null beats the baseline (absolute RMS)",
                           f"null {name} R1(b)", "; ".join(better)))
        else:
            worse_everywhere.append(name)
    out.append(row("CP-R33", "nulls worse than the baseline on every primary curve", "R1(b)",
                   ", ".join(worse_everywhere)))
    fixed_b = run(m.controls(Q)["present_B"])
    for panel in ("fig8a", "fig8b", "fig8c", "fig8d"):
        for lab, o in (("run 1", base), ("null present_B", fixed_b)):
            _, r = residuals(o, panel, "run 1", "d13C", figs)
            out += [row("CP-R33", f"{panel} run 1 d13C RMS", f"{lab} R1(b)", rms(r), "permil"),
                    row("CP-R33", f"{panel} run 1 d13C RMS with the mean removed", f"{lab} R1(b)", rms(r - r.mean()),
                        "permil")]
    for panel in ("fig8a", "fig8b", "fig8c", "fig8d"):
        out.append(row("CP-R33", f"{panel} run 1 d13C RMS, frozen scores: baseline / B held at present", "R1(a)",
                       f"{frozen_rms(scores, 'run 1', panel, 'run 1'):.5g} / "
                       f"{frozen_rms(scores, 'null present_B', panel, 'run 1'):.5g}", "permil"))
    return out


# --- CP-R38: how far apart the readings' curves are ---

def r38(figs: dict, scores: list[dict]) -> list[dict]:
    out = []
    forms = ("atm", "offset", "offset_exact", "s0", "greenhouse")
    for lab, anox in LAWS:
        rows = figs[("fig5", "run 1")]
        a = rows[rows[:, 2] == 0, 0]
        T = {f: fid.model_at(run(replace(Q, anox=anox, t_amend=f)), "T", a) for f in forms}
        pair = [(rms(T[x] - T[y]), float(np.abs(T[x] - T[y]).max())) for i, x in enumerate(forms) for y in forms[i + 1:]]
        out += [row("CP-R38", "largest RMS separation between two R3 forms, at Fig. 5's vertices", f"run 1 {lab}",
                    max(p[0] for p in pair), "C"),
                row("CP-R38", "largest separation at one vertex", f"run 1 {lab}", max(p[1] for p in pair), "C")]
    out.append(row("CP-R38", "half a point of Fig. 5's axis", "figure", 0.5 * fid.UNITS_PER_PT["fig5"], "C"))
    for case, panel, curve in (("run 1 R5(b)", "fig8a", "run 1"), ("run 1 R5(b)", "fig6a", "P run 1"),
                               ("run 1 R4(b)", "fig9", "run 1")):
        out.append(row("CP-R38", f"{panel} {curve} RMS, frozen scores: baseline / {case[6:]}", "R1(a)",
                       f"{frozen_rms(scores, 'run 1', panel, curve):.6g} / {frozen_rms(scores, case, panel, curve):.6g}"))
    return out


# --- CP-R39: anoxia and production over the oxic interval; CP-R41: run 2 crossed ---

def r39_r41(figs: dict) -> list[dict]:
    out = []
    for lab, anox in LAWS:
        o = run(reading("1", anox))
        sel = (o["age"] <= 330) & (o["age"] >= 150)
        newp = o["newp"] / m.NEWP0  # newp', as the model defines it
        out += [row("CP-R39", "newp' range, 330-150 Ma (181 whole Ma)", f"run 1 {lab}",
                    f"{newp[sel].min():.4g} to {newp[sel].max():.4g}"),
                row("CP-R39", "anoxic fraction range, 330-150 Ma", f"run 1 {lab}",
                    f"{o['anox'][sel].min():.4g} to {o['anox'][sel].max():.4g}"),
                row("CP-R39", "whole Ma with no anoxia, 330-150 Ma", f"run 1 {lab}", int((o["anox"][sel] == 0).sum()))]
        two = run(reading("2", anox))
        s2 = (two["age"] <= 300) & (two["age"] >= 200)
        out.append(row("CP-R39", "largest anoxic fraction, 300-200 Ma", f"run 2 {lab}", float(two["anox"][s2].max())))
        for cp in ("lw2000", "printed"):
            r14 = "R14(a)" if cp == "lw2000" else "R14(b)"
            o2 = run(reading("2", anox, cp_law=cp))
            _, r = residuals(o2, "fig3a", "run 2", "O2", figs)
            out.append(row("CP-R41", "fig3a run 2 O2 RMS", f"run 2 {lab} {r14}", rms(r), "PAL"))
            d = run(reading("2+3", anox, cp_law=cp))["depleted"]
            out.append(row("CP-R41", "runs 2+3: stops at", f"runs 2+3 {lab} {r14}",
                           f"{d['age']:.2f} Ma ({d['reservoir']})" if d else "completes"))
    return out


# --- the printed checks revisited: support, ties, strictness, windows, endpoints (CP-R25-R28, R34, R35, R42) ---

def figure_series(figs: dict, p: fid.Printed):
    src = fid.FIGURE_FOR_PRINTED.get((p.run, p.quantity))
    if src is None:
        return None
    panel, curve, field, scale, shift = src
    a, v = fid._series(figs[(panel, curve)])
    return a, v * scale + shift, f"{panel} {curve}", field


def needed(p: fid.Printed) -> list[float]:
    """Every age the statistic reads: the window's ends, and any subtracted endpoint."""
    if p.stat == "at":
        return [float(p.window)]
    if p.stat == "drop":
        return [p.window[0][0], p.window[1][1]]
    ages = [p.window[0], p.window[1]]
    return ages + [0.0] if p.stat == "below_present" else ages


def series_stat(ages: np.ndarray, vals: np.ndarray, p: fid.Printed, window=None) -> dict:
    """The statistic over whole Ma of one series (ascending ages), with the tied span of an extremum."""
    old, young = window or (p.window if p.stat not in ("at", "drop") else (None, None))
    lo, hi = max(young, ages[0]), min(old, ages[-1])
    g = np.arange(math.ceil(lo), math.floor(hi) + 1.0)
    if p.stat != "mean":  # an extremum may sit on a drawn vertex between whole Ma
        g = np.union1d(g, ages[(ages >= lo) & (ages <= hi)])
    v = np.interp(g, ages, vals)
    if p.stat == "mean":
        return {"value": float(v.mean()), "median": float(np.median(v)), "lo": float(v.min()), "hi": float(v.max())}
    if p.stat in ("max", "argmax", "min", "argmin", "below_present"):
        k = v.max() if p.stat in ("max", "argmax") else v.min()
        tied = g[np.abs(v - k) <= 1e-9 * max(1.0, abs(k))]
        return {"value": float(k), "span": (float(tied.max()), float(tied.min()))}
    if p.stat == "range":
        return {"value": (float(v.min()), float(v.max())), "at": (float(g[np.argmin(v)]), float(g[np.argmax(v)]))}
    if p.stat == "amplitude":
        return {"value": float(v.max() - v.min())}
    raise ValueError(p.stat)


def printed_revisited(figs: dict, scores: list[dict]) -> list[dict]:
    out = []
    one = run(Q)
    for p in fid.PRINTED:
        fs = figure_series(figs, p)
        if fs is None or p.stat in ("at", "drop", "above_baseline"):
            continue
        a, v, name, _ = fs
        miss = [t for t in needed(p) if not (a[0] - 1.0 <= t <= a[-1] + 1.0)]
        support = "complete" if not miss else "incomplete: the figure lacks " + ", ".join(f"{t:g} Ma" for t in miss)
        out.append(row("CP-R27", f"check {p.id}: figure support ({name}, {a[0]:.1f}-{a[-1]:.1f} Ma)", "figure", support))
        o = run(reading(p.run))
        mv = fid.QUANTITY[p.quantity](o)[::-1]
        ma = o["age"][::-1]
        if o["depleted"] is not None:
            out.append(row("CP-R27", f"check {p.id}: no model statistic", f"run {p.run} R1(b)",
                           f"the run stops at {o['depleted']['age']:.2f} Ma"))
            if p.stat in ("max", "min", "argmax", "argmin"):
                out.append(row("CP-R25", f"check {p.id}: extremum and the drawn ages that tie", "figure",
                               _fmt(series_stat(a, v, p))))
            continue
        if miss and p.stat != "below_present":
            w = (min(p.window[0], a[-1]), max(p.window[1], a[0]))
            fs_, ms_ = series_stat(a, v, p, w), series_stat(ma, mv, p, w)
            out += [row("CP-R27", f"check {p.id}: {p.stat} over the figure's part of the window, "
                        f"{w[0]:g}-{w[1]:g} Ma", "figure", _fmt(fs_)),
                    row("CP-R27", f"check {p.id}: the same, model", f"run {p.run} R1(b)", _fmt(ms_)),
                    row("CP-R27", f"check {p.id}: {p.stat} over the whole window, model", f"run {p.run} R1(b)",
                        _fmt(series_stat(ma, mv, p)))]
        if p.stat == "below_present":
            trough = series_stat(a, v - 273.15, replace(p, stat="min"), (p.window[0], max(p.window[1], a[0])))
            out += [row("CP-R27", f"check {p.id}: published trough", "figure", _fmt(trough), "C"),
                    row("CP-R27", f"check {p.id}: the drawn curve's youngest point", "figure",
                        f"{a[0]:.4f} Ma, {v[0] - 273.15:.5g} C"),
                    row("CP-R27", f"check {p.id}: model anomaly (trough minus its own present)", f"run {p.run} R1(b)",
                        float(fid.printed_statistic(o, p)), "C")]
            if p.run != "1":
                a1, v1 = fid._series(figs[("fig5", "run 1")])
                out.append(row("CP-R27", f"check {p.id}: published trough minus run 1's drawn present ({a1[0]:.2f} Ma)",
                               "figure", float(trough["value"] - (v1[0] + 0.0)), "C"))
        if p.stat in ("max", "min", "argmax", "argmin"):
            fst, mst = series_stat(a, v, p), series_stat(ma, mv, p)
            out += [row("CP-R25", f"check {p.id}: extremum and the drawn ages that tie", "figure", _fmt(fst)),
                    row("CP-R35", f"check {p.id}: extremum and its age", f"run {p.run} R1(b)", _fmt(mst))]
    for p in fid.PRINTED:
        if p.id in STRICT and p.run in ("9",):
            o = run(reading(p.run))
            val = fid.printed_statistic(o, p)
            out.append(row("CP-R35", f"check {p.id}: strict '> {p.lo:g}'", f"run {p.run} R1(b)",
                           f"{val:.5g}: {'agrees' if val > p.lo else 'differs'}"))
    base = run(Q)
    for key in ("2+3",):
        o = run(reading(key))
        for p in fid.PRINTED:
            if p.run == key and p.stat == "above_baseline":
                val = fid.printed_statistic(o, p, base)
                out.append(row("CP-R35", f"check {p.id}: strict 'above the baseline'", "runs 2+3 R1(b)",
                               f"{val:.5g}: {'agrees' if val > 0 else 'differs'}"))
    nulls = [r for r in _frozen_printed() if r["case"].startswith("null") and r["check"] in ("1.8", "1.9")]
    for chk in ("1.8", "1.9"):
        rs = [r for r in nulls if r["check"] == chk]
        out.append(row("CP-R35", f"check {chk}: frozen nulls that pass", "R1(a)",
                       f"{sum(r['status'] == 'agrees' for r in rs)} of {len(rs)}; " +
                       "; ".join(f"{r['case'][5:]} {r['model']}" for r in rs)))
    out += r34(figs) + r42(figs, one)
    return out


def _fmt(s: dict) -> str:
    v = s["value"]
    txt = f"{v[0]:.5g} to {v[1]:.5g}" if isinstance(v, tuple) else f"{v:.5g}"
    if "span" in s:
        txt += f" at {s['span'][0]:g}-{s['span'][1]:g} Ma" if s["span"][0] != s["span"][1] else f" at {s['span'][0]:g} Ma"
    if "at" in s:
        txt += f" (min at {s['at'][0]:g}, max at {s['at'][1]:g} Ma)"
    if "median" in s:
        txt += f" (median {s['median']:.5g}, range {s['lo']:.5g} to {s['hi']:.5g})"
    return txt


def _frozen_printed() -> list[dict]:
    with open(fid.OUT_DIR / "printed_scores.csv") as f:
        return list(csv.DictReader(f))


def e_onset() -> float:
    """The oldest age at which Fig. 2's E leaves zero: the start of its rise."""
    a, v = vec.read_fig2()["E"].T if isinstance(vec.read_fig2()["E"], np.ndarray) else vec.read_fig2()["E"]
    order = np.argsort(a)[::-1]
    a, v = a[order], v[order]
    k = int(np.argmax(v > 0))
    return float(a[k - 1]) if k > 0 else float(a[0])


def r34(figs: dict) -> list[dict]:
    out = []
    onset = e_onset()
    windows = ((550.0, onset), fid.EARLY_PALEOZOIC, (550.0, 416.0))
    for pid in ("1.1", "1.11", "2.1", "2+3.1", "3.1", "9.1", "1.6"):
        p = next(x for x in fid.PRINTED if x.id == pid)
        fs = figure_series(figs, p)
        o = run(reading(p.run))
        if o["depleted"] is not None:
            continue
        for w in windows:
            label = f"check {pid}: {p.stat} over {w[0]:g}-{w[1]:g} Ma"
            if fs is not None:
                out.append(row("CP-R34", label, "figure", _fmt(series_stat(fs[0], fs[1], p, w))))
            out.append(row("CP-R34", label, f"run {p.run} R1(b)",
                           _fmt(series_stat(o["age"][::-1], fid.QUANTITY[p.quantity](o)[::-1], p, w))))
    three = figure_series(figs, next(x for x in fid.PRINTED if x.id == "3.1"))
    for w in windows:
        out.append(row("CP-R34", f"check 3.1: max over {w[0]:g}-{w[1]:g} Ma", "figure",
                       _fmt(series_stat(three[0], three[1], next(x for x in fid.PRINTED if x.id == "3.1"), w))))
    out.append(row("CP-R34", "onset of E in Fig. 2 (its last zero vertex)", "figure", onset, "Ma"))
    return out


def r42(figs: dict, one: dict) -> list[dict]:
    out = []
    p = next(x for x in fid.PRINTED if x.id == "1.14")
    fa, fv, _, _ = figure_series(figs, p)
    ma, mv = one["age"][::-1], one["dS"][::-1]
    for lab, a, v in (("figure", fa, fv), ("run 1 R1(b)", ma, mv)):
        g = np.arange(200.0, 401.0)
        trough = float(np.interp(g, a, v).min())
        hi = np.arange(400.0, 551.0)
        out.append(row("CP-R42", "check 1.14: the 550-400 Ma high minus the 400-200 Ma trough (the frozen rule)",
                       lab, float(np.interp(hi, a, v).max()) - trough, "permil"))
        for start in (e_onset(), 443.7):
            out.append(row("CP-R42", f"check 1.14: the value at {start:g} Ma minus the same trough", lab,
                           float(np.interp(start, a, v)) - trough, "permil"))
    a = one["age"]
    ep = one["A"][(a <= 550) & (a >= 443.7)].max()
    pc = one["A"][(a <= 359.2) & (a >= 251.0)].min()
    out += [row("CP-R42", "pCO2: Early Paleozoic maximum over Permo-Carboniferous minimum", "run 1 R1(b)",
                f"{ep:.4g} / {pc:.4g} = {ep / pc:.3g}"),
            row("CP-R42", "pCO2: the same ratio from the printed levels (14 to 18 over ~3.0)", "print",
                f"{14 / 3.0:.3g} to {18 / 3.0:.3g}")]
    return out


def amplitudes(figs: dict) -> list[dict]:
    """CP-R26: run 12's amplitude and its rank against run 8 in Fig. 9."""
    out = []
    for curve in ("run 12", "run 8", "run 1", "run 2", "run 3"):
        _, v = fid._series(figs[("fig9", curve)])
        out.append(row("CP-R26", f"fig9 {curve}: drawn amplitude ({v.min():.5g} to {v.max():.5g})", "figure",
                       float(v.max() - v.min()), "permil"))
    o = run(reading("12"))
    out.append(row("CP-R26", "d34S amplitude, 550-0 Ma", "run 12 R1(b)", float(o["dS"].max() - o["dS"].min()), "permil"))
    return out


# R7's one-change histories for CP_land (CP-R45): post-freeze, never cases of the Fig. 4 freeze
CPLAND_ONE_CHANGE = (
    ("R7(a): ramps 355-345 and 290-280 Ma (default)", m.FAITHFUL.cpland_ages),
    ("R7(b): a step over 359.2-251.0 Ma", m.R7_STEP),
    ("abrupt switches at R7(a)'s midpoints, 350 and 285 Ma", (350.0, 350.0 - 1e-9, 285.0 + 1e-9, 285.0)),
    ("10-Myr ramps centred on 359.2 and 251.0 Ma", (364.2, 354.2, 256.0, 246.0)),
    ("R7(a)'s onset, then a step down at 251.0 Ma", (355.0, 345.0, 251.0 + 1e-9, 251.0)),
    ("a step up at 359.2 Ma, then R7(a)'s ramp down", (359.2, 359.2 - 1e-9, 290.0, 280.0)),
)


def blind_items() -> list[dict]:
    return json.loads((ras.OUT / "codex_copse2004_fig4.json").read_text())["items"]


def blind_clean(curve: str) -> np.ndarray:
    pts = [(it["age_Ma"], it["ppmv"]) for it in blind_items()
           if it["curve"] == curve and it["support"] == "clean" and it["ppmv"] is not None]
    return np.array(pts, dtype=float).reshape(-1, 2)


def trace_px() -> list[dict]:
    """The frozen trace with each point's pixel position."""
    with open(ras.FIG4_CSV) as f:
        return [{"curve": r["curve"], "age_Ma": float(r["age_Ma"]), "ppmv": float(r["ppmv"]), "status": r["status"],
                 "steep": r["steep"] == "1", "x_px": float(r["x_px"]), "y_px": float(r["y_px"])}
                for r in csv.DictReader(f)]


def columns(curve: str) -> dict[float, tuple[float, float]]:
    """The frozen trace's primary points of a curve by pixel column: x -> (age, ppmv)."""
    return {r["x_px"]: (r["age_Ma"], r["ppmv"]) for r in trace_px()
            if r["curve"] == curve and r["status"] == "clean" and not r["steep"]}


def fig4_review(figs: dict) -> list[dict]:
    """CP-R43 to R53: the second review's questions on Fig. 4 and the frozen readings, after both freezes."""
    out = []
    t = f4.targets()
    one = {lab: run(reading("1", anox=anox)) for lab, anox in LAWS}
    # CP-R43: what the blind trace's agreement measures, and the models on its own clean readings
    pts = t[("run 1", "primary")]
    shared = [it for it in blind_items() if it["curve"] == "run 1" and it["ppmv"] is not None
              and np.abs(pts[:, 0] - it["age_Ma"]).min() <= 0.25]
    out += [row("CP-R43", "fig4 run 1: blind-trace ages within 0.25 Myr of the primary support", "blind trace",
                len(shared), "ages"),
            row("CP-R43", "fig4 run 1: of those, ages the blind trace marks merged", "blind trace",
                sum(it["support"] == "merged" for it in shared), "ages"),
            row("CP-R43", "fig4 run 1: blind-trace clean ages younger than 190 Ma", "blind trace",
                int((blind_clean("run 1")[:, 0] < 190.0).sum()), "ages")]
    for lab, anox in LAWS:
        for c in ("run 1", "run 7", "run 9"):
            b = blind_clean(c)
            e = f4.model_ppmv(run(reading(c.split()[1], anox=anox)), b[:, 0]) - b[:, 1]
            out.append(row("CP-R43", f"fig4 {c}: RMS error on the blind trace's clean readings ({len(e)} ages)",
                           f"{c} {lab}", rms(e), "ppmv"))
    # CP-R45: one change to CP_land's history at a time, on the frozen and the blind support
    b1 = blind_clean("run 1")
    for lab, ages in CPLAND_ONE_CHANGE:
        o = run(replace(Q, cpland_ages=ages))
        e, eb = f4.model_ppmv(o, pts[:, 0]) - pts[:, 1], f4.model_ppmv(o, b1[:, 0]) - b1[:, 1]
        out += [row("CP-R45", f"fig4 run 1: RMS error on the primary support ({len(e)} points)",
                    f"run 1 R1(b), CP_land {lab}", rms(e), "ppmv", "post-freeze"),
                row("CP-R45", f"fig4 run 1: RMS error on the blind clean ages ({len(eb)})",
                    f"run 1 R1(b), CP_land {lab}", rms(eb), "ppmv", "post-freeze")]
    # CP-R46: run 7's drawn Cretaceous peak, at its vertices
    a, v = fid._series(figs[("fig3c", "run 7")])
    top = np.argsort(v)[::-1][:2]
    out += [row("CP-R46", f"fig3c run 7: drawn vertex at {a[k]:.2f} Ma", "figure", float(v[k]), "PAL") for k in top]
    # CP-R47: the sulfur minimum's level and age, and check 1.2's low endpoint
    o = one["R1(b)"]
    i300, i299 = (int(np.where(o["age"] == x)[0][0]) for x in (300.0, 299.0))
    _, fv = fid._series(figs[("fig9", "run 1")])
    out += [row("CP-R47", "d34S at 299 Ma minus at 300 Ma, the model's minimum", "run 1 R1(b)",
                float(o["dS"][i299] - o["dS"][i300]), "permil"),
            row("CP-R47", "d34S: the model's minimum minus the figure's drawn minimum, 550-0 Ma", "run 1 R1(b)",
                float(o["dS"].min() - fv.min()), "permil", f"{o['dS'].min():.4f} against {fv.min():.4f}"),
            row("CP-R47", "fig9: half a point of the axis", "figure", 0.5 * fid.UNITS_PER_PT["fig9"], "permil")]
    p12 = next(x for x in fid.PRINTED if x.id == "1.2")
    lo_m = fid.printed_statistic(o, p12)[0]
    lo_f = fid.printed_statistic(fid.figure_as_output(figs, p12)[0], p12)[0]
    out.append(row("CP-R47", "check 1.2: the low endpoint, model minus figure", "run 1 R1(b)",
                   float(lo_m - lo_f), "PAL", f"{lo_m:.4f} against {lo_f:.4f}"))
    # CP-R48: check 1.7's trough under the frozen seven-tick fit and between the two nearest ticks
    cal = json.loads(ras.FIG4_JSON.read_text())
    trough = min((r for r in trace_px() if r["curve"] == "run 1" and r["status"] == "clean"
                  and fid.PERMO_CARBONIFEROUS[1] <= r["age_Ma"] <= fid.PERMO_CARBONIFEROUS[0]),
                 key=lambda r: r["ppmv"])
    y0, y1 = (next(tk["px"] for tk in cal["y_ticks"] if tk["ppmv"] == val) for val in (0.0, 1000.0))
    two = 1000.0 * (y0 - trough["y_px"]) / (y0 - y1)
    note = f"pixel ({trough['x_px']:.0f}, {trough['y_px']:.1f}), {trough['age_Ma']:.2f} Ma; the bound is 3.05 PAL, 854 ppmv"
    out += [row("CP-R48", "fig4 run 1 trough: the frozen seven-tick fit", "figure", trough["ppmv"], "ppmv", note),
            row("CP-R48", "fig4 run 1 trough: between the 0 and 1,000 ppmv ticks", "figure", two, "ppmv", note)]
    # CP-R49: run 9 at the age of the dash-dot pattern's dot, measured on the scan (CP-R49)
    o9 = run(reading("9"))
    out.append(row("CP-R49", "fig4 run 9: model pCO2 at 300.54 Ma, the dot's age", "run 9 R1(b)",
                   float(f4.model_ppmv(o9, np.array([300.54]))[0]), "ppmv"))
    # CP-R50: the signed residuals at the start
    for c in ("run 1", "run 9"):
        p = t[(c, "primary")]
        oc = run(reading(c.split()[1]))
        for target in (p[:, 0].max(), 547.0):
            k = int(np.argmin(np.abs(p[:, 0] - target)))
            out.append(row("CP-R50", f"fig4 {c}: residual at {p[k, 0]:.3f} Ma", f"{c} R1(b)",
                           float(f4.model_ppmv(oc, p[k:k + 1, 0])[0] - p[k, 1]), "ppmv"))
    # CP-R51: run 10 minus run 1 in Fig. 8D just after the first switch
    g, e, fd = paired(figs, "fig8d", "run 10", "run 1", "d13C", run(reading("10")), one["R1(b)"])
    for age in (334.0, 333.0):
        k = int(np.where(g == age)[0][0])
        out += [row("CP-R51", f"fig8d (run 10 - run 1) at {age:.0f} Ma", "figure", float(fd[k]), "permil"),
                row("CP-R51", f"fig8d (run 10 - run 1) at {age:.0f} Ma", "run 10 R1(b)", float(fd[k] + e[k]), "permil")]
    # CP-R52: the responses to removing fire feedback (run 7) and the sulfur cycle (run 9), paired in Fig. 4
    base = columns("run 1")
    for c in ("run 7", "run 9"):
        var = columns(c)
        xs = sorted(set(base) & set(var))
        ages = np.array([base[x][0] for x in xs])
        fdiff = np.array([var[x][1] - base[x][1] for x in xs])
        bb, bv = blind_clean("run 1"), blind_clean(c)
        both = np.intersect1d(bb[:, 0], bv[:, 0])
        bdiff = (np.array([bv[bv[:, 0] == x, 1][0] for x in both]) - np.array([bb[bb[:, 0] == x, 1][0] for x in both]))
        for lab, anox in LAWS:
            oc, o1 = run(reading(c.split()[1], anox=anox)), one[lab]
            md = f4.model_ppmv(oc, ages) - f4.model_ppmv(o1, ages)
            mb = f4.model_ppmv(oc, both) - f4.model_ppmv(o1, both)
            out += [row("CP-R52", f"fig4 ({c} - run 1): RMS error on shared primary columns ({len(xs)})",
                        f"{c} {lab}", rms(md - fdiff), "ppmv", "post-freeze"),
                    row("CP-R52", f"fig4 ({c} - run 1): RMS error on blind ages clean in both ({len(both)})",
                        f"{c} {lab}", rms(mb - bdiff), "ppmv", "post-freeze")]
        out += [row("CP-R52", f"fig4 ({c} - run 1): RMS if the model gave no response, shared primary columns",
                    "figure", rms(fdiff), "ppmv"),
                row("CP-R52", f"fig4 ({c} - run 1): RMS if the model gave no response, blind ages", "blind trace",
                    rms(bdiff), "ppmv")]
    # CP-R53: check 1.9 on the whole window, on the frozen trace and on the blind trace's later readings
    p19 = next(x for x in fid.PRINTED if x.id == "1.9")
    lo, hi = fid.printed_statistic(one["R1(b)"], p19)
    out.append(row("CP-R53", "check 1.9: the model's range over 300-0 Ma", "run 1 R1(b)", f"{lo:.4g} to {hi:.4g}", "PAL"))
    for it in blind_items():
        if it["curve"] == "run 1" and it["age_Ma"] in (110, 15):
            hw = it["halfwidth_ppmv"]
            out.append(row("CP-R53", f"fig4 run 1: the blind trace at {it['age_Ma']} Ma ({it['support']})",
                           "blind trace", it["ppmv"] / ras.PPM_PER_PAL, "PAL",
                           f"{it['ppmv']} ppmv" + (f" +/- {hw}" if hw else "")))
    return out


def new_default(figs: dict) -> list[dict]:
    """CP-R56: run 1 under today's defaults, R1(b) with R4(b), on the frozen Tier 1 rule (11 primary curves)."""
    prec = fid.drawing_precision(figs)
    default = replace(m.RUNS["1"], spinup_sun="evolving", isotopes="steady", nfix_units="concentrations",
                      forcing_source="fig2", ocdeg_taper=False, t_amend="atm", **m.R5A)  # pinned
    o = run(default)
    out = []
    for panel, curve, q, masked in PRIMARY:
        s = fid.figure_score(o, default, panel, curve, q, figs[(panel, curve)], arc.precision(figs, prec, panel, q),
                             masked)
        out.append(row("CP-R56", f"{panel} {curve}: RMS residual, frozen Tier 1 rule" + (" (masked)" if masked else ""),
                       "run 1, the default since CP-R56 (R1(b), R4(b))", s["rms"], q, s["status"]))
    return out


def tier3_seeds(figs: dict) -> list[dict]:
    """Tier 3, prediction 1 (CP-R62): R8(c), the 5_14 seeds both later codes use, against the drawings on the
    frozen Tier 1 rule, beside R8(a); run 1 under today's defaults."""
    prec = fid.drawing_precision(figs)
    out = []
    base = replace(m.RUNS["1"], spinup_sun="evolving", nfix_units="concentrations", forcing_source="fig2",
                   ocdeg_taper=False, t_amend="atm", **m.R5A)
    for lab, r in (("R8(a)", replace(base, isotopes="steady")), ("R8(c)", replace(base, isotopes="code"))):
        o = run(r)
        case = f"run 1, today's defaults, {lab}"
        for panel in ("fig8a", "fig8b", "fig8c", "fig8d", "fig9"):
            q = "d34S" if panel == "fig9" else "d13C"
            s = fid.figure_score(o, r, panel, "run 1", q, figs[(panel, "run 1")], arc.precision(figs, prec, panel, q))
            a, e = residuals(o, panel, "run 1", q, figs)
            c, ramp = e - e.mean(), in_ramps(a)
            out += [row("Tier 3", f"{panel} run 1: RMS residual, frozen Tier 1 rule", case, s["rms"], "permil",
                        s["status"]),
                    row("Tier 3", f"{panel} run 1: RMS with the mean removed", case, rms(c), "permil"),
                    row("Tier 3", f"{panel} run 1: share of the centred squared error in the coal ramps", case,
                        float((c[ramp] ** 2).sum() / (c ** 2).sum())),
                    row("Tier 3", f"{panel} run 1: centred RMS outside the coal ramps", case, rms(c[~ramp]), "permil")]
    return out


def run3_rules(figs: dict) -> list[dict]:
    """CP-R78: run 3 under the later code's two low-O2 rules, apart and together, against the paper's run-3
    curves on the frozen Tier 1 rule; run 9 and run 1 with the 5_14 degassing taper, which that code says 5_14
    applies always. Today's defaults."""
    prec = fid.drawing_precision(figs)
    early = fid.EARLY_PALEOZOIC
    out = []
    cases = (("3", "printed", {}), ("3", "R17(a) weathering o/(o + 1e-6)", {"oxw_halfsat": 1e-6}),
             ("3", "R17(b) degassing taper", {"ocdeg_taper": True}),
             ("3", "R17(a) and (b)", {"oxw_halfsat": 1e-6, "ocdeg_taper": True}),
             ("9", "printed", {}), ("9", "R17(b) degassing taper", {"ocdeg_taper": True}),
             ("1", "R17(b) degassing taper", {"ocdeg_taper": True}))
    for key, lab, kw in cases:
        r = replace(m.RUNS[key], **({"anox": "quotient", "spinup_sun": "evolving", "isotopes": "code",
                                     "nfix_units": "stocks", "t_amend": "atm", "forcing_source": "fig2",
                                     "ocdeg_taper": False} | m.R5A | kw))  # the defaults at CP-R82, by value
        o = run(r)
        case = f"run {key}, R1(b) R4(b) R8(c), {lab}"
        if o["depleted"] is not None:
            out.append(row("CP-R78", "the run stops", case, o["depleted"]["age"], "Ma",
                           f"{o['depleted']['reservoir']} exhausted"))
            continue
        sel = (o["age"] <= early[0]) & (o["age"] >= early[1])
        out.append(row("CP-R78", "O2 over 550-443.7 Ma: least to greatest", case,
                       f"{o['O'][sel].min():.4g} to {o['O'][sel].max():.4g}", "PAL"))
        for panel, q in (("fig3a", "O2"), ("fig8a", "d13C"), ("fig9", "d34S")):
            if (panel, f"run {key}") not in figs:
                continue
            rows_ = figs[(panel, f"run {key}")]
            s = fid.figure_score(o, r, panel, f"run {key}", q, rows_, arc.precision(figs, prec, panel, q))
            out.append(row("CP-R78", f"{panel} run {key}: RMS residual, frozen Tier 1 rule", case, s["rms"], q,
                           s["status"]))
            if panel == "fig3a":
                e = rows_[(rows_[:, 0] <= early[0]) & (rows_[:, 0] >= early[1]) & (rows_[:, 2] == 0)]
                d = fid.model_at(o, q, e[:, 0]) - e[:, 1]
                out.append(row("CP-R78", f"{panel} run {key}: RMS residual over 550-443.7 Ma", case, rms(d), q))
    return out


# The defaults at CP-R82, by value, then the forcing source and degassing before CP-R86 and since CP-R90
R82 = {"anox": "quotient", "spinup_sun": "evolving", "isotopes": "code", "nfix_units": "stocks", "t_amend": "atm"} | m.R5A
BEFORE_R86 = R82 | {"forcing_source": "fig2", "ocdeg_taper": False}
SINCE_R90 = R82 | {"forcing_source": "table", "ocdeg_taper": True}


def r89_defaults(figs: dict) -> list[dict]:
    """CP-R89: run 1 under the defaults before CP-R86 and since CP-R90, against all 17 run-1 vector curves and
    the 11 primary ones on the frozen Tier 1 rule, and Fig. 4's run 1 on its primary support. A review check."""
    prec = fid.drawing_precision(figs)
    out = []
    for label, kw in (("run 1, defaults before CP-R86 (R11(a), eq. 11)", BEFORE_R86),
                      ("run 1, defaults since CP-R90 (R11(c), R17(b))", SINCE_R90)):
        r = replace(m.RUNS["1"], **kw)
        o = run(r)
        for panel, curve, target, q in fid.FIGURE_TARGETS:
            if target == "1":
                sc = fid.figure_score(o, r, panel, curve, q, figs[(panel, curve)], arc.precision(figs, prec, panel, q))
                out.append(row("CP-R89", f"{panel} {curve}: RMS residual, frozen Tier 1 rule", label, sc["rms"], q,
                               sc["status"]))
        within = 0
        for panel, curve, q, masked in PRIMARY:
            sc = fid.figure_score(o, r, panel, curve, q, figs[(panel, curve)], arc.precision(figs, prec, panel, q),
                                  masked)
            within += sc["status"] == "within drawing precision"
        out.append(row("CP-R89", "primary curves within drawing precision, frozen Tier 1 rule", label, within, "",
                       f"of {len(PRIMARY)}"))
        sc = f4.curve_score(o, f4.targets()[("run 1", "primary")])
        out.append(row("CP-R89", "fig4 run 1, primary support: RMS residual", label, sc["rms_ppmv"], "ppmv",
                       sc["status"]))
    return out


def r90_low_o2(figs: dict) -> list[dict]:
    """CP-R90 and R91: runs 9, 3 and 1 under the defaults since CP-R90, with and without R17(b), and run 3 with
    R17(a), against the paper's curves on the frozen Tier 1 rule, the early Paleozoic apart; run 9's printed
    checks. A review check."""
    prec = fid.drawing_precision(figs)
    early = fid.EARLY_PALEOZOIC
    out = []
    cases = (("9", "eq. (11) as printed", {"ocdeg_taper": False}), ("9", "R17(b)", {}),
             ("3", "eq. (11) as printed", {"ocdeg_taper": False}),
             ("3", "R17(a) alone", {"ocdeg_taper": False, "oxw_halfsat": 1e-6}), ("3", "R17(b) alone", {}),
             ("3", "R17(a) and (b)", {"oxw_halfsat": 1e-6}))
    for key, lab, kw in cases:
        r = replace(m.RUNS[key], **(SINCE_R90 | kw))
        o = run(r)
        case = f"run {key}, defaults since CP-R90, {lab}"
        if o["depleted"] is not None:
            out.append(row("CP-R90", "the run stops", case, o["depleted"]["age"], "Ma",
                           f"{o['depleted']['reservoir']} exhausted"))
            continue
        sel = (o["age"] <= early[0]) & (o["age"] >= early[1])
        out.append(row("CP-R90", "O2 over 550-443.7 Ma: least to greatest", case,
                       f"{o['O'][sel].min():.4g} to {o['O'][sel].max():.4g}", "PAL"))
        for panel, q in (("fig3a", "O2"), ("fig5", "T"), ("fig8a", "d13C"), ("fig8c", "d13C"), ("fig9", "d34S")):
            if (panel, f"run {key}") not in figs:
                continue
            sc = fid.figure_score(o, r, panel, f"run {key}", q, figs[(panel, f"run {key}")],
                                  arc.precision(figs, prec, panel, q))
            out.append(row("CP-R90", f"{panel} run {key}: RMS residual, frozen Tier 1 rule", case, sc["rms"], q,
                           sc["status"]))
            if q in ("O2", "d13C"):
                a, e = residuals(o, panel, f"run {key}", q, figs)
                out.append(row("CP-R90", f"{panel} run {key}: RMS residual over 550-443.7 Ma", case,
                               rms(e[(a <= early[0]) & (a >= early[1])]), q))
        for p in fid.PRINTED:
            if p.run == key:
                sc = fid.printed_score(o, p)
                out.append(row("CP-R90", f"check {p.id}: {p.quote}", case, sc["model"], p.quantity, sc["status"]))
    one = {lab: run(replace(m.RUNS["1"], **(SINCE_R90 | kw))) for lab, kw in (("R17(b)", {}),
                                                                              ("eq. 11", {"ocdeg_taper": False}))}
    out.append(row("CP-R90", "run 1: greatest |O2 difference| between R17(b) and eq. (11) as printed, 600-0 Ma",
                   "run 1, defaults since CP-R90", float(np.abs(one["R17(b)"]["O"] - one["eq. 11"]["O"]).max()), "PAL",
                   f"least O2 {one['R17(b)']['O'].min():.4g} PAL"))
    return out


# The defaults since CP-R105, by value: R3(e) on the defaults since CP-R90; and since CP-R120, R5(c) on those
SINCE_R105 = SINCE_R90 | {"t_amend": "code"}
SINCE_R120 = SINCE_R105 | m.R5C


def r105_climate(figs: dict) -> list[dict]:
    """CP-R105 to R107 and R110: R3(e), the default since CP-R105, beside R3(b). The conditional checks evaluate
    CK92 on the archive's own CO2 and each row's Sun, within the joint rounding of CO2 and T; the coupled checks
    integrate runs 1, 7 and 9 under the defaults since CP-R90 with each R3 reading, by value. A review check."""
    from scipy.optimize import brentq
    cols, dec = arc.read()
    age = cols["time_My_"]
    sun = np.array([m.solar(float(a)) for a in age])
    ha, ht = 0.5 * 10.0 ** -dec["CO2"], 0.5 * 10.0 ** -dec["T"]
    spin = age > m.SPINUP_END
    t_lo, t_hi = cols["T"] + 273.15 - ht, cols["T"] + 273.15 + ht
    out = []

    def bar(s, T):  # the CO2 pressure (bar) at which CK92 with 0.194 K inside gives T (K) under insolation s
        return 10.0 ** brentq(lambda lp: m._ck_T(s, 10.0 ** lp, m.CODE_TEMPCORRECT) - T, -5.0, -1.0, xtol=1e-14)

    per_pal = m.PCO2_PAL * 1e-6
    lo = np.array([bar(s, t) for s, t in zip(sun, t_lo)]) / (per_pal * (cols["CO2"] + ha))
    hi = np.array([bar(s, t) for s, t in zip(sun, t_hi)]) / (per_pal * (cols["CO2"] - ha))
    for window, sel in (("600-0 Ma", np.ones(len(age), bool)), ("600-551 Ma", spin)):
        i, j = int(np.argmax(np.where(sel, lo, -np.inf))), int(np.argmin(np.where(sel, hi, np.inf)))
        out.append(row("CP-R106", f"CO2 pressure scale every row allows, 0.194 K inside, {window}: least to greatest",
                       "archive's CO2 and T within rounding", f"{lo[i]:.9f} to {hi[j]:.9f}", "x 280e-6 bar per PAL",
                       f"set by {age[i]:g} and {age[j]:g} Ma"))
    for scale in (m.ARCHIVE_P_SCALE, m.ATM, 1.0):
        out.append(row("CP-R106", "rows whose CO2 and T within rounding the scale reaches, 0.194 K inside",
                       f"scale {scale:g}", int(((lo <= scale) & (scale <= hi)).sum()), "of 601"))
    p = per_pal * m.ARCHIVE_P_SCALE  # CP-R105: an offset added after the solve, in place of 0.194 K inside
    need = t_lo - np.array([m._ck_T(s, p * (a + ha)) for s, a in zip(sun, cols["CO2"])])
    allow = t_hi - np.array([m._ck_T(s, p * (a - ha)) for s, a in zip(sun, cols["CO2"])])
    i, j = int(np.argmax(need)), int(np.argmin(allow))
    out.append(row("CP-R105", "an offset after the CK92 solve at scale 1.013: least any row needs, greatest any allows",
                   "archive's CO2 and T within rounding", f"{need[i]:.4f} at {age[i]:g} Ma, {allow[j]:.4f} at {age[j]:g} Ma",
                   "K"))
    prec = fid.drawing_precision(figs)
    fwd = (age <= arc.FORWARD[0]) & (age >= arc.FORWARD[1])
    laws = (("R3(b)", SINCE_R90), ("R3(e)", SINCE_R105))
    diff = {lab: {c: arc.in_archive_units(run(replace(m.RUNS["1"], **kw)), c) - cols[c] for c in arc.COLUMNS}
            for lab, kw in laws}
    case = "run 1, defaults since CP-R90 (R11(c), R17(b), R5(a))"
    for lab, _ in laws:
        for c, unit in (("T", "C"), ("CO2", "PAL"), ("O2", "PAL")):
            out.append(row("CP-R107", f"{c}, coupled run minus archive, RMS, 550-0 Ma", f"{case}, {lab}",
                           rms(diff[lab][c][fwd]), unit))
    fit = {lab: {c: rms(diff[lab][c][fwd]) for c in arc.COLUMNS} for lab, _ in laws}
    closer = sum(fit["R3(e)"][c] < fit["R3(b)"][c] for c in arc.COLUMNS)
    further = sum(fit["R3(e)"][c] > fit["R3(b)"][c] for c in arc.COLUMNS)
    out.append(row("CP-R107", "archive columns, RMS 550-0 Ma: closer under R3(e) than R3(b), further, equal", case,
                   f"{closer}, {further}, {len(arc.COLUMNS) - closer - further}", f"of {len(arc.COLUMNS)}"))
    for lab, _ in laws:  # CP-R110: the integrated spin-up, no archived value supplied
        for c in ("T", "O2", "N", "CO2"):
            n = int((np.abs(diff[lab][c][spin]) <= 0.5 * 10.0 ** -dec[c] + 1e-12).sum())
            out.append(row("CP-R110", f"spin-up rows within half {c}'s last printed digit, 600-551 Ma",
                           f"{case}, {lab}", n, f"of {int(spin.sum())}"))
        e = diff[lab]["CO2"][spin]
        k = int(np.argmax(np.abs(e)))
        out.append(row("CP-R110", "CO2, coupled run minus archive, RMS, 600-551 Ma", f"{case}, {lab}", rms(e), "PAL",
                       f"largest at {age[spin][k]:g} Ma: {cols['CO2'][spin][k] + e[k]:.6f} against "
                       f"{cols['CO2'][spin][k]:.3f}"))
    for lab, kw in laws:
        r = replace(m.RUNS["1"], **kw)
        o = run(r)
        within = sum(fid.figure_score(o, r, panel, curve, q, figs[(panel, curve)], arc.precision(figs, prec, panel, q),
                                      masked)["status"] == "within drawing precision"
                     for panel, curve, q, masked in PRIMARY)
        out.append(row("CP-R107", "primary curves within drawing precision, frozen Tier 1 rule", f"{case}, {lab}",
                       within, "", f"of {len(PRIMARY)}"))
        for key in ("1", "7", "9"):
            rk = replace(m.RUNS[key], **kw)
            ok = run(rk)
            label = f"run {key}, defaults since CP-R90, {lab}"
            sc = fid.figure_score(ok, rk, "fig5", f"run {key}", "T", figs[("fig5", f"run {key}")],
                                  arc.precision(figs, prec, "fig5", "T"))
            out.append(row("CP-R107", f"fig5 run {key}: RMS residual, frozen Tier 1 rule", label, sc["rms"], "C",
                           sc["status"]))
            sc = f4.curve_score(ok, f4.targets()[(f"run {key}", "primary")])
            out.append(row("CP-R107", f"fig4 run {key}, primary support: RMS residual", label, sc["rms_ppmv"], "ppmv",
                           sc["status"]))
    return out


def r111_timing(figs: dict) -> list[dict]:
    """CP-R111 to R118: the timing R5(c) (the Sun and CP_land continuous, B at the younger end of each Myr), then a
    candidate, replayed with Claude's own implementation, beside R5(a), on the defaults since CP-R105 by value. A
    review check: R5(a) was the default then, and R5(c) became it at CP-R120. The archived-style readout
    (``copse2004.archived_fluxes``) changes only what is reported, not the rates."""
    cols, dec = arc.read()
    age = cols["time_My_"]
    prec = fid.drawing_precision(figs)

    def window(old, young):
        return (age <= old) & (age >= young)

    def miss(o, c):
        return arc.in_archive_units(o, c) - cols[c]

    def digits(o, c, sel):
        return int((np.abs(miss(o, c)[sel]) <= 0.5 * 10.0 ** -dec[c] + 1e-12).sum())

    def reading(key="1", **kw):
        return replace(m.RUNS[key], **(SINCE_R105 | kw))

    fwd = window(*arc.FORWARD)
    units = {"CO2": "PAL", "O2": "PAL", "T": "C", "d13C": "permil", "d34S": "permil"}
    both = m.R5A | {"sun_step": "continuous", "cpland_step": "continuous"}
    out = []
    # CP-R116: each switch in the window where it alone acts
    for span, sel, c, variants in (
            ("550-475 Ma", window(550, 475), "CO2", (("R5(a)", m.R5A),
                                                     ("the Sun continuous", m.R5A | {"sun_step": "continuous"}))),
            ("the coal ramps, 360-340 and 295-275 Ma", window(360, 340) | window(295, 275), "d13C",
             (("R5(a)", m.R5A), ("CP_land continuous", m.R5A | {"cpland_step": "continuous"}),
              ("CP_land and the Sun continuous", both))),
            ("149-0 Ma", window(149, 0), "CO2",
             (("the Sun and CP_land continuous, B at the older end", both),
              ("the Sun and CP_land continuous, B continuous", both | {"b_step": "continuous"}),
              ("the Sun and CP_land continuous, B continuous half a Myr younger",
               both | {"b_step": "continuous", "b_lag": -0.5}),
              ("R5(c): the Sun and CP_land continuous, B at the younger end", m.R5C)))):
        for lab, kw in variants:
            o = run(reading(**kw))
            out.append(row("CP-R116", f"{c}, coupled run minus archive, RMS, {span}",
                           f"run 1, defaults since CP-R105, {lab}", rms(miss(o, c)[sel]), units[c]))
    held, cand = run(reading(**m.R5A)), run(reading(**m.R5C))
    for lab, o in (("R5(a)", held), ("R5(c)", cand), ("R5(c), R3(b)", run(reading(**m.R5C, t_amend="atm")))):
        for c in ("CO2", "T", "O2"):
            out.append(row("CP-R111", f"{c}, coupled run minus archive, RMS, 550-0 Ma",
                           f"run 1, defaults since CP-R105, {lab}", rms(miss(o, c)[fwd]), units[c],
                           f"{digits(o, c, fwd)} of {int(fwd.sum())} ages within half the last printed digit"))
    for c in ("d13C", "d34S"):  # CP-R118
        e = miss(cand, c)[fwd]
        out.append(row("CP-R118", f"{c}: ages within half the last printed digit, 550-0 Ma",
                       "run 1, defaults since CP-R105, R5(c)", digits(cand, c, fwd), f"of {int(fwd.sum())}",
                       f"largest difference {np.abs(e).max():.5f} {units[c]}"))
    # CP-R113: the same states read out two ways
    read = {"ordinary": cand, "archived-style": m.archived_fluxes(cand, reading(**m.R5C))}
    for lab, o in read.items():
        for c in ("silw", "carbw", "locb", "phsw", "V"):
            out.append(row("CP-R113", f"{c}, run minus archive, RMS, 550-0 Ma",
                           f"run 1, defaults since CP-R105, R5(c), {lab} readout", rms(miss(o, c)[fwd]),
                           "1e10 mol P/yr" if c == "phsw" else ("" if c == "V" else "1e12 mol/yr"),
                           f"{digits(o, c, fwd)} of {int(fwd.sum())} ages within half the last printed digit"))
    # CP-R114: the frozen Tier 1 rule, unchanged
    for lab, o, r in (("R5(a)", held, reading(**m.R5A)), ("R5(c)", cand, reading(**m.R5C)),
                      ("R5(c), archived-style readout", read["archived-style"], reading(**m.R5C))):
        case = f"run 1, defaults since CP-R105, {lab}"
        within = 0
        for panel, curve, q, masked in PRIMARY:
            sc = fid.figure_score(o, r, panel, curve, q, figs[(panel, curve)], arc.precision(figs, prec, panel, q),
                                  masked)
            within += sc["status"] == "within drawing precision"
            if (panel, curve) in (("fig8a", "run 1"), ("fig7b", "total")):
                out.append(row("CP-R114", f"{panel} {curve}: RMS residual, frozen Tier 1 rule"
                               + (" (masked)" if masked else ""), case, sc["rms"], q,
                               f"bound {2 * sc['precision']:.5f}; {sc['status']}"))
        out.append(row("CP-R114", "primary curves within drawing precision, frozen Tier 1 rule", case, within, "",
                       f"of {len(PRIMARY)}"))
        full = [fid.figure_score(o, r, panel, curve, q, figs[(panel, curve)], arc.precision(figs, prec, panel, q))
                for panel, curve, target, q in fid.FIGURE_TARGETS if target == "1"]
        out.append(row("CP-R114", "run-1 curves with RMS within twice their precision, full support", case,
                       sum(sc["rms"] <= 2 * sc["precision"] for sc in full), "", f"of {len(full)}"))
        sc = f4.curve_score(o, f4.targets()[("run 1", "primary")])
        out.append(row("CP-R114", "fig4 run 1, primary support: RMS residual", case, sc["rms_ppmv"], "ppmv",
                       sc["status"]))
    # CP-R112: the check declared in message 4210 before any variant was run: runs 7 and 9, and runs 4 and 5
    for key, checks in (("7", (("fig5", "T"), ("fig4", "CO2"))), ("9", (("fig5", "T"), ("fig4", "CO2"))),
                        ("4", (("fig3b", "O2"),)), ("5", (("fig3b", "O2"),))):
        for lab, kw in (("R5(a)", m.R5A), ("R5(c)", m.R5C)):
            r = reading(key, **kw)
            o = run(r)
            case = f"run {key}, defaults since CP-R105, {lab}"
            for panel, q in checks:
                if panel == "fig4":
                    sc = f4.curve_score(o, f4.targets()[(f"run {key}", "primary")])
                    out.append(row("CP-R112", f"fig4 run {key}, primary support: RMS residual", case,
                                   sc["rms_ppmv"], "ppmv", f"{sc['n']} points; {sc['status']}"))
                else:
                    sc = fid.figure_score(o, r, panel, f"run {key}", q, figs[(panel, f"run {key}")],
                                          arc.precision(figs, prec, panel, q))
                    out.append(row("CP-R112", f"{panel} run {key}: RMS residual, frozen Tier 1 rule", case,
                                   sc["rms"], q, f"bound {2 * sc['precision']:.5f}; {sc['status']}"))
    return out


def r121_transfer(figs: dict) -> list[dict]:
    """CP-R119 to R123, R130 and R132: R5(c), the timing adopted at CP-R120, beside R5(a), each on the defaults since
    CP-R105 otherwise, by value. Codex declared the transfer check before scoring (CP-R119): every frozen Tier 1
    figure target of a numbered run other than run 1, on its frozen support and bound, with the four scored before
    (CP-R112) reported apart. Burial is scored as integrated and under the archived-style readout, under both
    timings. Then run 1's counts under both, the printed checks, the isotopes over the spin-up and the forward run,
    and the Friend runs' paired response. A review check."""
    cols, dec = arc.read()
    age = cols["time_My_"]
    prec = fid.drawing_precision(figs)
    clocks = (("R5(a)", SINCE_R105), ("R5(c)", SINCE_R120))
    tested = {("fig5", "run 7"), ("fig5", "run 9"), ("fig3b", "run 4"), ("fig3b", "run 5")}
    burial = {"Corg", "Corg_marine", "Corg_land"}
    memo: dict = {}
    out = []

    def outputs(key, lab, kw):
        if (key, lab) not in memo:
            r = replace(m.RUNS[key], **kw)
            o = run(r)
            memo[(key, lab)] = (r, o, m.archived_fluxes(o, r))
        return memo[(key, lab)]

    def window(old, young):
        return (age <= old) & (age >= young)

    def ok(sc):
        return sc["status"].startswith("within")

    # CP-R121: the numbered runs' curves
    passes = {(lab, readout): set() for lab, _ in clocks for readout in ("ordinary", "archived-style")}
    fit: dict = {}
    for panel, curve, key, q in fid.FIGURE_TARGETS:
        if key == "1":
            continue
        note = "scored before (CP-R112)" if (panel, curve) in tested else "CP-R119's 25"
        for lab, kw in clocks:
            r, o, a = outputs(key, lab, kw)
            for readout, oo in (("ordinary", o), ("archived-style", a)):
                if readout == "archived-style" and q not in burial:
                    ok_ = (panel, curve) in passes[(lab, "ordinary")]
                else:
                    sc = fid.figure_score(oo, r, panel, curve, q, figs[(panel, curve)],
                                          arc.precision(figs, prec, panel, q))
                    ok_ = ok(sc)
                    fit[(panel, curve, lab, readout)] = sc["rms"]
                    out.append(row("CP-R121", f"{panel} {curve}: RMS residual, frozen Tier 1 rule",
                                   f"run {key}, defaults since CP-R105, {lab}"
                                   + (", archived-style readout" if readout == "archived-style" else ""),
                                   sc["rms"], q, f"{note}; bound {2 * sc['precision']:.5f}; {sc['status']}"))
                if ok_:
                    passes[(lab, readout)].add((panel, curve))
    targets = [(p, c) for p, c, k, _ in fid.FIGURE_TARGETS if k != "1" and (p, c) not in tested]
    smaller = sum(fit[(p, c, "R5(c)", "ordinary")] < fit[(p, c, "R5(a)", "ordinary")] for p, c in targets)
    out.append(row("CP-R121", "CP-R119's curves with a smaller RMS under R5(c) than R5(a), integrated output",
                   "numbered runs other than 1, defaults since CP-R105", smaller, f"of {len(targets)}"))
    for readout in ("ordinary", "archived-style"):
        n = {lab: len(passes[(lab, readout)] & set(targets)) for lab, _ in clocks}
        gained = sorted((passes[("R5(c)", readout)] - passes[("R5(a)", readout)]) & set(targets))
        lost = sorted((passes[("R5(a)", readout)] - passes[("R5(c)", readout)]) & set(targets))
        out.append(row("CP-R121", f"CP-R119's curves within drawing precision, {readout} readout for burial",
                       "numbered runs other than 1, defaults since CP-R105, R5(a) to R5(c)",
                       f"{n['R5(a)']} to {n['R5(c)']}", f"of {len(targets)}",
                       "gained: " + ", ".join(f"{p} {c}" for p, c in gained)
                       + "; lost: " + (", ".join(f"{p} {c}" for p, c in lost) or "none")))
    misses = [f"{p} {c}" for p, c in targets if (p, c) not in passes[("R5(c)", "archived-style")]]
    out.append(row("CP-R121", "CP-R119's curves beyond drawing precision under R5(c), archived-style readout for burial",
                   "numbered runs other than 1, defaults since CP-R105", len(misses), f"of {len(targets)}",
                   "; ".join(misses)))
    # CP-R132: run 1's counts under both timings and both readouts
    for lab, kw in clocks:
        r, o, a = outputs("1", lab, kw)
        for readout, oo in (("ordinary", o), ("archived-style", a)):
            primary = sum(ok(fid.figure_score(oo, r, panel, curve, q, figs[(panel, curve)],
                                              arc.precision(figs, prec, panel, q), masked))
                          for panel, curve, q, masked in PRIMARY)
            full = [fid.figure_score(oo, r, panel, curve, q, figs[(panel, curve)], arc.precision(figs, prec, panel, q))
                    for panel, curve, target, q in fid.FIGURE_TARGETS if target == "1"]
            case = f"run 1, defaults since CP-R105, {lab}, {readout} readout"
            out += [row("CP-R132", "primary curves within drawing precision, frozen Tier 1 rule", case, primary, "",
                        f"of {len(PRIMARY)}"),
                    row("CP-R132", "run-1 curves with RMS within twice their precision, full support", case,
                        sum(sc["rms"] <= 2 * sc["precision"] for sc in full), "", f"of {len(full)}")]
    # CP-R122: the printed checks, "above the baseline" against run 1 under the same timing
    status = {}
    for lab, kw in clocks:
        base = outputs("1", lab, kw)[1]
        for p in fid.PRINTED:
            status[(lab, p.id)] = fid.printed_score(outputs(p.run, lab, kw)[1], p, base)
        out.append(row("CP-R122", "printed checks that agree", f"numbered runs, defaults since CP-R105, {lab}",
                       sum(status[(lab, p.id)]["status"] == "agrees" for p in fid.PRINTED), f"of {len(fid.PRINTED)}"))
    for p in fid.PRINTED:
        a, c = status[("R5(a)", p.id)], status[("R5(c)", p.id)]
        if a["status"] != c["status"]:
            out.append(row("CP-R122", f"check {p.id}: {p.quote}", f"run {p.run}, R5(a) to R5(c)",
                           f"{a['model']} to {c['model']}", p.quantity,
                           f"{a['status']} to {c['status']}; printed interval [{p.lo:g}, {p.hi:g})"))
    figure = f4.figure_support()
    f4s = {}
    for lab, kw in clocks:
        for key in ("1", "7", "9"):
            for r_ in f4.printed_rows(f"run {key} {lab}", outputs(key, lab, kw)[1], figure):
                f4s[(lab, r_["check"])] = (r_.get("model_same_ages_status"), r_.get("model_window_status"))
    out.append(row("CP-R122", "Fig. 4's printed checks whose classification changes, figure ages or whole window",
                   "runs 1, 7 and 9, R5(a) to R5(c)", sum(f4s[("R5(a)", c)] != f4s[("R5(c)", c)] for c in f4.CHECKS),
                   f"of {len(f4.CHECKS)}"))
    # CP-R123: the isotopes, over the forward run and over the spin-up the two timings share
    o_a, o_c = outputs("1", "R5(a)", SINCE_R105)[1], outputs("1", "R5(c)", SINCE_R120)[1]
    spin, fwd, late = window(599, m.SPINUP_END + 1), window(*arc.FORWARD), window(149, 0)
    for c in ("d13C", "d34S"):
        for lab, o in (("R5(a)", o_a), ("R5(c)", o_c)):
            e = arc.in_archive_units(o, c) - cols[c]
            out.append(row("CP-R123", f"{c}, run minus archive, RMS, 550-0 Ma", f"run 1, defaults since CP-R105, {lab}",
                           rms(e[fwd]), "permil", f"149-0 Ma: {rms(e[late]):.5f}"))
        e = (arc.in_archive_units(o_c, c) - cols[c])[spin]
        same = float(np.abs(arc.in_archive_units(o_a, c) - arc.in_archive_units(o_c, c))[spin].max())
        out.append(row("CP-R123", f"{c}: spin-up ages beyond half the last printed digit, 599-551 Ma",
                       "run 1, defaults since CP-R105, either timing", int((np.abs(e) > 0.5 * 10.0 ** -dec[c] + 1e-12).sum()),
                       f"of {int(spin.sum())}", f"largest {np.abs(e).max():.5f} permil; the timings differ there by "
                       f"at most {same:.3g}"))
    # CP-R130: the Friend runs' paired response, on every whole Ma both Fig. 3B curves cover
    g, (fa, fb) = grid(figs, ("fig3b", "run 4"), ("fig3b", "run 5"))
    for lab, kw in clocks:
        e4 = fid.model_at(outputs("4", lab, kw)[1], "O2", g) - fa
        e5 = fid.model_at(outputs("5", lab, kw)[1], "O2", g) - fb
        case = f"runs 4 and 5, defaults since CP-R105, {lab}"
        out += [row("CP-R130", "fig3b run 4 minus run 5: RMS residual, every whole Ma both curves cover", case,
                    rms(e4 - e5), "O2", f"{len(g)} ages; no difference between the runs would give {rms(fa - fb):.5f}"),
                row("CP-R130", "fig3b runs 4 and 5: RMS of their mean residual, the level they share", case,
                    rms((e4 + e5) / 2), "O2", f"correlation of the two residuals {np.corrcoef(e4, e5)[0, 1]:.3f}")]
    return out


def r131_switches(figs: dict) -> list[dict]:
    """CP-R131: CP-R32's localisation repeated under R5(c), the timing adopted at CP-R120, on the defaults since CP-R105
    otherwise. The three aragonite switch ages' share of the squared error, in run 10 minus run 1 on every whole Ma both
    Fig. 8D curves cover, and in run 10 itself on its frozen vertices within 2 Myr of them. Computed by Codex in review
    (thread 201); committed for the snapshot (board thread 203). A review check."""
    ages = (335.0, 180.0, 30.0)
    ten, one = run(replace(m.RUNS["10"], **SINCE_R120)), run(replace(m.RUNS["1"], **SINCE_R120))
    case = "run 10, defaults since CP-R105, R5(c)"
    g, e, _ = paired(figs, "fig8d", "run 10", "run 1", "d13C", ten, one)
    switch = np.isin(g, ages)
    out = [row("CP-R131", "share of the squared error at the three switch ages, run 10 - run 1", case,
               float((e[switch] ** 2).sum() / (e ** 2).sum()), "", f"{len(g)} whole Ma, {g[0]:.0f}-{g[-1]:.0f} Ma"),
           row("CP-R131", "RMS error at the other ages, run 10 - run 1", case, rms(e[~switch]), "permil")]
    a, res = residuals(ten, "fig8d", "run 10", "d13C", figs)
    near = np.any([np.abs(a - s) <= 2.0 for s in ages], axis=0)
    out.append(row("CP-R131", "share of the squared error within 2 Myr of the three switch ages, run 10 itself", case,
                   float((res[near] ** 2).sum() / (res ** 2).sum()), "",
                   f"{int(near.sum())} of {len(a)} frozen vertices; RMS over all {rms(res):.5f} permil"))
    return out


def r227_contrasts(figs: dict) -> list[dict]:
    """CP-R227 and R235: each vector-figure contrast with run 1 (a numbered run minus run 1, on the whole Ma both
    drawn curves cover, as in CP-R138), against no response, a run that leaves run 1 unchanged and whose error is the
    drawn difference itself. The defaults since CP-R105 with R5(c), the ordinary readout. Computed by Codex in review
    (thread 201); committed for the snapshot after Codex's review of it (board thread 203, #4413). A review check."""
    case = "defaults since CP-R105, R5(c), ordinary readout"
    one = run(replace(m.RUNS["1"], **SINCE_R120))
    memo: dict = {}
    out, ratios = [], []
    for panel, curve, key, q in fid.FIGURE_TARGETS:
        if key == "1":
            continue
        if key not in memo:
            memo[key] = run(replace(m.RUNS[key], **SINCE_R120))
        base = curve.replace(f"run {key}", "run 1")
        g, e, fd = paired(figs, panel, curve, base, q, memo[key], one)
        ratios.append((rms(e) / rms(fd), f"{panel} {curve}"))
        out.append(row("CP-R227", f"{panel} {curve} minus {base}: RMS error as a share of no response's", case,
                       ratios[-1][0], "", f"RMS {rms(e):.6g} against {rms(fd):.6g} {q}, {len(g)} whole Ma"))
    low = sorted(r for r, _ in ratios if r < 0.1)
    high = sorted((r, n) for r, n in ratios if r >= 0.1)
    n = len(ratios)
    out += [row("CP-R227", "contrasts closer to the drawing than no response", case, sum(r < 1 for r, _ in ratios),
                f"of {n}"),
            row("CP-R227", "contrasts keeping under 10% of no response's RMS error", case, len(low), f"of {n}",
                f"{100 * low[0]:.6f}% to {100 * low[-1]:.6f}%"),
            row("CP-R227", "contrasts keeping 10% or more of no response's RMS error", case, len(high), f"of {n}",
                f"{100 * high[0][0]:.6f}% to {100 * high[-1][0]:.6f}%: " + "; ".join(c for _, c in high))]
    return out


def r138_responses(figs: dict) -> list[dict]:
    """CP-R134 and R138: how much of R5(c)'s gain on the numbered runs' curves comes from its better run 1. Declared
    by Codex before computing (CP-R134). The control keeps each run's R5(a) response, its curve minus run 1's, and adds
    it to run 1 under R5(c), on the frozen vertices; the contrasts compare each run minus run 1 on the whole Ma both
    drawn curves cover (CP-R31, R36), the same readout for both runs. The defaults since CP-R105, by value."""
    prec = fid.drawing_precision(figs)
    clocks = {"R5(a)": SINCE_R105, "R5(c)": SINCE_R120}
    tested = {("fig5", "run 7"), ("fig5", "run 9"), ("fig3b", "run 4"), ("fig3b", "run 5")}
    burial = {"Corg", "Corg_marine", "Corg_land"}
    memo: dict = {}

    def output(key, lab, readout):
        if (key, lab, readout) not in memo:
            r = replace(m.RUNS[key], **clocks[lab])
            o = run(r)
            memo[(key, lab, readout)] = o if readout == "ordinary" else m.archived_fluxes(o, r)
        return memo[(key, lab, readout)]

    out = []
    for readout in ("ordinary", "archived-style"):
        n = {"R5(a)": 0, "control": 0, "R5(c)": 0}
        share, beats, better, worse_list, apart = [], 0, 0, [], []
        for panel, curve, key, q in fid.FIGURE_TARGETS:
            if key == "1":
                continue
            bound = 2 * arc.precision(figs, prec, panel, q)
            a, e_a = residuals(output(key, "R5(a)", readout), panel, curve, q, figs)
            _, e_c = residuals(output(key, "R5(c)", readout), panel, curve, q, figs)
            shift = (fid.model_at(output("1", "R5(c)", readout), q, a)
                     - fid.model_at(output("1", "R5(a)", readout), q, a))
            e_x = e_a + shift
            base = curve.replace(f"run {key}", "run 1")
            _, c_a, _ = paired(figs, panel, curve, base, q, output(key, "R5(a)", readout), output("1", "R5(a)", readout))
            _, c_c, _ = paired(figs, panel, curve, base, q, output(key, "R5(c)", readout), output("1", "R5(c)", readout))
            if (panel, curve) in tested:
                if readout == "ordinary":
                    apart.append((rms(c_c) < rms(c_a), f"{panel} {curve} {rms(c_a):.5f} to {rms(c_c):.5f}"))
                continue
            r_a, r_x, r_c = rms(e_a), rms(e_x), rms(e_c)
            n["R5(a)"] += r_a <= bound
            n["control"] += r_x <= bound
            n["R5(c)"] += r_c <= bound
            if r_a > r_c:
                share.append((r_a - r_x) / (r_a - r_c))
            beats += r_c < r_x
            better += rms(c_c) < rms(c_a)
            if rms(c_c) >= rms(c_a):
                worse_list.append(f"{panel} {curve} {rms(c_a):.5f} to {rms(c_c):.5f}")
            if readout == "ordinary" or q in burial:
                out += [row("CP-R138", f"{panel} {curve}: RMS residual with run {key}'s R5(a) response on run 1's R5(c)",
                            f"run {key}, defaults since CP-R105, control, {readout} readout", r_x, q,
                            f"R5(a) {r_a:.5f}, R5(c) {r_c:.5f}; bound {bound:.5f}"),
                        row("CP-R138", f"{panel} {curve} minus {base}: RMS residual, every whole Ma both cover",
                            f"run {key}, defaults since CP-R105, R5(c), {readout} readout", rms(c_c), q,
                            f"R5(a) {rms(c_a):.5f}")]
        case = f"CP-R119's curves, defaults since CP-R105, {readout} readout for burial"
        out += [row("CP-R138", "within drawing precision: R5(a), the control, R5(c)", case,
                    f"{n['R5(a)']}, {n['control']}, {n['R5(c)']}", "of 25"),
                row("CP-R138", "median share of each curve's RMS reduction that the control gives", case,
                    float(np.median(share)), "", f"{len(share)} curves whose RMS falls"),
                row("CP-R138", "curves with a smaller RMS under R5(c) than under the control", case, int(beats), "of 25"),
                row("CP-R138", "contrasts with run 1 closer under R5(c), every whole Ma both cover", case, int(better),
                    "of 25", "not closer: " + ("; ".join(worse_list) or "none"))]
        if readout == "ordinary":
            out.append(row("CP-R138", "the four scored before (CP-R112): contrasts with run 1 closer under R5(c)",
                           "runs 4, 5, 7 and 9, defaults since CP-R105", sum(c for c, _ in apart), f"of {len(apart)}",
                           "; ".join(t for _, t in apart)))
    return out


def r139_phosphate(figs: dict) -> list[dict]:
    """CP-R135 and R139 to R141: phosphate against the archive, a post hoc archive diagnostic. The defaults since
    CP-R120, by value, beside the same with R9's deficit in Table 1's concentrations (nfix_units="concentrations",
    the default before CP-R82), and beside phosphate reported from the molar run with the concentrations' N:P
    coefficient. Only the reported phosphate is recomputed here; no run or readout changes. A review check."""
    cols, dec = arc.read()
    age = cols["time_My_"]
    prec = fid.drawing_precision(figs)
    fwd, spin = (age <= 550) & (age >= 0), age >= 551
    mol = replace(m.RUNS["1"], **SINCE_R120)
    conc = replace(mol, nfix_units="concentrations")
    o_m, o_c = run(mol), run(conc)
    a_m, a_c = m.archived_fluxes(o_m, mol), m.archived_fluxes(o_c, conc)
    half = {c: 0.5 * 10.0 ** -dec[c] for c in arc.COLUMNS}
    case_m = "run 1, defaults since CP-R120 (R9's deficit in moles), archived-style readout"
    case_c = "run 1, defaults since CP-R120 with R9's deficit in Table 1's concentrations, archived-style readout"

    def hits(o, c, sel):
        return int((np.abs(arc.in_archive_units(o, c) - cols[c])[sel] <= half[c] + 1e-12).sum())

    out = []
    counts = {c: hits(a_m, c, fwd) for c in arc.COLUMNS}
    out.append(row("CP-R139", "archive columns within half their last printed digit at 541 or more of 551 forward ages",
                   case_m, sum(v >= 541 for v in counts.values()), f"of {len(counts)}",
                   "below: " + "; ".join(f"{c} {v}" for c, v in counts.items() if v < 541)))
    pa, pm, h = cols["P"], arc.in_archive_units(o_m, "P"), half["P"]
    e = pm - pa
    k = int(np.argmax(np.abs(e) * fwd))
    out.append(row("CP-R139", "P (normalised), run minus archive, RMS, 550-0 Ma", case_m, rms(e[fwd]), "",
                   f"largest {abs(e[k]):.6f} at {age[k]:g} Ma"))
    sc = fid.figure_score(o_m, mol, "fig6a", "P run 1", "PO4", figs[("fig6a", "P run 1")],
                          arc.precision(figs, prec, "fig6a", "PO4"))
    out.append(row("CP-R139", "fig6a P run 1: RMS residual, frozen Tier 1 rule", case_m.replace(", archived-style readout",
                   ""), sc["rms"], "PO4", f"bound {2 * sc['precision']:.5f}; {sc['status']}"))
    # CP-R135: display corrections taken from the 50 spin-up rows alone, then scored on the forward rows
    lo, hi = (pa - h) / pm, (pa + h) / pm
    s_lo, s_hi = lo[spin].max(), hi[spin].min()
    c_lo, c_hi = (pa - h - pm)[spin].max(), (pa + h - pm)[spin].min()
    ratio = (m.P0 / m.P_CONC0) / (m.N0 / m.N_CONC0)
    trial = {f"scale {0.5 * (s_lo + s_hi):.7f}, the spin-up window's midpoint": pm * 0.5 * (s_lo + s_hi),
             f"offset {0.5 * (c_lo + c_hi):+.7f}, the spin-up window's midpoint": pm + 0.5 * (c_lo + c_hi),
             "truncated to three decimals": np.floor(pm * 1000.0 + 1e-9) / 1000.0,
             f"scale {ratio:.7f}, Table 1's stock-to-concentration ratio of P to N": pm * ratio,
             f"scale {1 / ratio:.7f}, its reciprocal": pm / ratio, "unchanged": pm}
    out.append(row("CP-R135", "P: the scale every spin-up row allows, 600-551 Ma", case_m,
                   f"{s_lo:.7f} to {s_hi:.7f}", "", f"an additive offset: {c_lo:+.7f} to {c_hi:+.7f}"))
    for lab, v in trial.items():
        out.append(row("CP-R135", "P: forward ages within half the last printed digit", f"{case_m}, P {lab}",
                       int((np.abs(v - pa)[fwd] <= h + 1e-12).sum()), "of 551"))
    i, j = int(np.argmax(np.where(fwd, lo, -np.inf))), int(np.argmin(np.where(fwd, hi, np.inf)))
    at = {a: int(np.where(age == a)[0][0]) for a in (104.0, 393.0)}
    out.append(row("CP-R139", "P: the scales the forward rows allow, greatest lower bound and least upper bound", case_m,
                   f"{lo[i]:.6f} at {age[i]:g} Ma, {hi[j]:.6f} at {age[j]:g} Ma", "",
                   f"at 104 Ma at least {lo[at[104.0]]:.6f}; at 393 Ma at most {hi[at[393.0]]:.6f}"))
    # CP-R140: the concentrations' coefficient, rerun and as a report on the molar run
    pc = arc.in_archive_units(o_c, "P")
    ec = pc - pa
    over = np.abs(ec[fwd]) > h + 1e-12
    out.append(row("CP-R140", "P: forward ages within half the last printed digit", case_c, hits(o_c, "P", fwd), "of 551",
                   f"RMS {rms(ec[fwd]):.7f} (moles: {rms(e[fwd]):.7f}); outside: {int(over.sum())}, largest "
                   f"{np.abs(ec[fwd]).max():.6f}; spin-up {hits(o_c, 'P', spin)} of {int(spin.sum())}"))
    for c in ("O2", "CO2"):
        out.append(row("CP-R140", f"{c}: forward ages within half the last printed digit", case_c, hits(a_c, c, fwd),
                       "of 551", f"moles: {hits(a_m, c, fwd)}"))
    eta_s, eta_c = m.N0 / (16.0 * m.P0), m.N_CONC0 / (16.0 * m.P_CONC0)
    n_m = o_m["N"]
    q = (o_m["P"] - eta_s * n_m) / (1.0 - eta_s)
    star = (1.0 - eta_c) * q + eta_c * n_m
    same = np.round(star, dec["P"]) == np.round(o_c["P"], dec["P"])
    out.append(row("CP-R140", "P reported from the molar run with the concentrations' coefficient, rounded as printed: "
                   "ages equal to the rerun's", case_m, int(same.sum()), f"of {len(age)}",
                   f"largest difference {np.abs(star - o_c['P'])[fwd].max():.8f} forward, "
                   f"{np.abs(star - o_c['P']).max():.8f} at any age; coefficients {eta_s:.8f} (stocks) and {eta_c:.8f} "
                   f"(concentrations); the P stock that gives the second at Table 1's N: "
                   f"{m.N0 / (16.0 * eta_c):.6g} mol"))
    limited = [bool(np.all(o["N"] * m.N_CONC0 / 16.0 < o["P"] * m.P_CONC0)) for o in (o_m, o_c)]
    out.append(row("CP-R140", "marine production nitrate-limited at every age", "run 1 under each R9 unit",
                   f"{limited[0]}, {limited[1]}", "moles, concentrations"))
    # CP-R141: the two explanations on every other archive column, and on Fig. 6A
    agree, differ = 0, []
    for c in arc.COLUMNS:
        if c == "P":
            continue
        x, y = arc.in_archive_units(a_m, c), arc.in_archive_units(a_c, c)
        eq = np.round(x, dec[c]) == np.round(y, dec[c])
        agree += int(eq.sum())
        for idx in np.where(~eq)[0]:
            better = "moles" if abs(x[idx] - cols[c][idx]) < abs(y[idx] - cols[c][idx]) else "concentrations"
            differ.append(f"{c} at {age[idx]:g} Ma, closer in {better}")
    out.append(row("CP-R141", "other archive columns: cells the two runs round alike", "run 1, moles and concentrations",
                   agree, f"of {(len(arc.COLUMNS) - 1) * len(age)}", "; ".join(differ)))
    for key in ("1", "2"):
        rm = replace(m.RUNS[key], **SINCE_R120)
        rc = replace(rm, nfix_units="concentrations")
        om, oc = run(rm), run(rc)
        qk = (om["P"] - eta_s * om["N"]) / (1.0 - eta_s)
        reported = {**om, "P": (1.0 - eta_c) * qk + eta_c * om["N"]}
        vals = []
        for lab, o, r in (("moles", om, rm), ("moles, P reported with the concentrations' coefficient", reported, rm),
                          ("concentrations", oc, rc)):
            sc = fid.figure_score(o, r, "fig6a", f"P run {key}", "PO4", figs[("fig6a", f"P run {key}")],
                                  arc.precision(figs, prec, "fig6a", "PO4"))
            vals.append(f"{lab} {sc['rms']:.5f}")
        out.append(row("CP-R141", f"fig6a P run {key}: RMS residual, frozen Tier 1 rule",
                       f"run {key}, defaults since CP-R120", "; ".join(vals), "PO4",
                       f"bound {2 * sc['precision']:.5f}"))
    return out


def rows_all() -> list[dict]:
    figs = vec.read_figures()
    prec = fid.drawing_precision(figs)
    scores = frozen_scores()
    return (r29(figs, prec, scores) + r30(figs) + r31_r32_r36(figs) + r33(figs, prec, scores) + r38(figs, scores)
            + r39_r41(figs) + amplitudes(figs) + printed_revisited(figs, scores) + r30(figs, "R15(b)")
            + fig4_review(figs) + new_default(figs) + tier3_seeds(figs) + run3_rules(figs) + r89_defaults(figs)
            + r90_low_o2(figs) + r105_climate(figs) + r111_timing(figs) + r121_transfer(figs) + r138_responses(figs)
            + r139_phosphate(figs) + r131_switches(figs) + r227_contrasts(figs))


def write(path: Path = OUT) -> Path:
    rows = rows_all()
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, ("item", "quantity", "case", "value", "unit", "note"), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return path


if __name__ == "__main__":
    print(write())
