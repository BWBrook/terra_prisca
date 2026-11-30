"""COPSE: diagnostics after the Tier 1 freeze, answering Codex's review CP-R24 to CP-R42 (thread 201).

    uv run python -m terra_prisca.carbon_cycle.copse2004_supplement

Nothing here changes the frozen Tier 1 scores, which stay pinned to R1(a) in ``copse2004_fidelity``.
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
import math
from dataclasses import replace
from functools import cache
from pathlib import Path

import numpy as np

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_fidelity as fid
from terra_prisca.carbon_cycle import copse2004_vector as vec

OUT = fid.OUT_DIR / "supplement.csv"
Q = m.FAITHFUL                            # R1(b), the quotient: the default
P = replace(m.FAITHFUL, anox="printed")  # R1(a), the printed product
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
    return replace(m.RUNS[key], anox=anox, **kw)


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

def r30(figs: dict) -> list[dict]:
    out = []
    for panel, curve, key, q in fid.FIGURE_TARGETS:
        if q != "d13C":
            continue
        a, r = residuals(run(reading(key)), panel, curve, q, figs)
        c = r - r.mean()
        ramp = in_ramps(a)
        case = f"run {key} R1(b)"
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
    for lab, r in (("R15(a)", reading("11")), ("R15(b)", reading("11", j_o2_land=0.0))):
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
        o = run(replace(m.RUNS[p.run], anox="quotient"))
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


def rows_all() -> list[dict]:
    figs = vec.read_figures()
    prec = fid.drawing_precision(figs)
    scores = frozen_scores()
    return (r29(figs, prec, scores) + r30(figs) + r31_r32_r36(figs) + r33(figs, prec, scores) + r38(figs, scores)
            + r39_r41(figs) + amplitudes(figs) + printed_revisited(figs, scores))


def write(path: Path = OUT) -> Path:
    rows = rows_all()
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, ("item", "quantity", "case", "value", "unit", "note"), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return path


if __name__ == "__main__":
    print(write())
