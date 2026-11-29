"""GEOCARB I checks declared on thread 199, message 3994, before they were computed.

- Ronov (1994), Table 1, against the land-area trace of Fig. 3: a plausibility
  check on the input, not a GEOCARB input.
- R6: the f_C lower bound behind Fig. 19, by the ordering of the model's
  Permo-Carboniferous and Cretaceous organic-burial maxima.
- R1e: alpha_c over 140-0 Ma fitted to Table 3's young rows on shared starts.

Post hoc, after review: the R6 sweep under each alpha_c history after 140 Ma
(GC-G1, thread 200), and the declared isotope null of #3863, delta_o held
constant, beside the period contrast (GC-G2).
"""

from __future__ import annotations

import csv
import itertools
from dataclasses import replace
from functools import cache
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, least_squares, minimize

from . import geocarb1991 as g
from . import geocarb1991_fidelity as fid

RONOV_TABLE = Path("models/carbon_cycle/transcribed/ronov1994_table1.csv")
SOURCES = ("claude", "codex")
PRIMARY = g.Readings()

# Ronov's 1976 intervals as Berner & Canfield (1989, Table 1) print them, youngest
# first, each with the 1994 epochs it holds.
RONOV_1976 = (
    ("Pliocene", 2, 9, ("Pliocene",)),
    ("Miocene", 9, 25, ("Miocene",)),
    ("Oligocene", 25, 37, ("Oligocene",)),
    ("Eocene", 37, 58, ("Eocene",)),
    ("Paleocene", 58, 66, ("Paleocene",)),
    ("Upper Cretaceous", 66, 100, ("Late Cretaceous",)),
    ("Lower Cretaceous", 100, 132, ("Early Cretaceous",)),
    ("Jurassic", 132, 185, ("Late Jurassic", "Middle Jurassic", "Early Jurassic")),
    ("Upper Triassic", 185, 210, ("Late Triassic",)),
    ("Middle Triassic", 210, 220, ("Middle Triassic",)),
    ("Lower Triassic", 220, 235, ("Early Triassic",)),
    ("Upper Permian", 235, 255, ("Late Permian",)),
    ("Lower Permian", 255, 280, ("Early Permian",)),
    ("Upper and Middle Carboniferous", 280, 320, ("Late & Middle Carboniferous",)),
    ("Lower Carboniferous", 320, 345, ("Early Carboniferous",)),
    ("Upper Devonian", 345, 360, ("Late Devonian",)),
    ("Middle Devonian", 360, 376, ("Middle Devonian",)),
    ("Lower Devonian", 376, 400, ("Early Devonian",)),
    ("Silurian", 400, 435, ("Late Silurian", "Early Silurian")),
    ("Ordovician", 435, 490, ("Late Ordovician", "Middle Ordovician", "Early Ordovician")),
    ("Upper Cambrian", 490, 515, ("Late Cambrian",)),
    ("Middle Cambrian", 515, 545, ("Middle Cambrian",)),
    ("Lower Cambrian", 545, 570, ("Early Cambrian",)),
)


def ronov_table(path: Path = RONOV_TABLE) -> list[dict]:
    """The transcribed Table 1 (pp. 780-783), every unit row as printed."""
    out = []
    for r in csv.DictReader(path.open()):
        out.append(r | {k: float(r[k]) for k in ("young_Ma", "old_Ma", "erosion", "sedimentation",
                                                 "seas", "seas_pct")})
    return out


def ronov_sum_slips(rows: list[dict]) -> list[dict]:
    """Whole-continent cells that differ from the sum of their three units."""
    slips = []
    for ep in dict.fromkeys(r["epoch"] for r in rows):
        units = {r["unit"]: r for r in rows if r["epoch"] == ep}
        for col in ("erosion", "sedimentation", "seas"):
            s = sum(units[u][col] for u in ("platforms", "geosynclines", "orogenic belts"))
            w = units["whole continent"][col]
            if abs(s - w) > 0.005:
                slips.append({"epoch": ep, "column": col, "units_sum": round(s, 2), "printed": w})
    return slips


def ronov_epochs(rows: list[dict]) -> dict[str, dict]:
    """Per 1994 epoch: duration, unflooded fraction F = 1 - M/(E+S) and land A = E+S-M."""
    out = {}
    for r in rows:
        if r["unit"] == "whole continent":
            E, S, M = r["erosion"], r["sedimentation"], r["seas"]
            out[r["epoch"]] = {"young": r["young_Ma"], "old": r["old_Ma"],
                               "dur": r["old_Ma"] - r["young_Ma"], "F": 1 - M / (E + S),
                               "A": E + S - M}
    return out


def ronov_rows(matching: str = "1976 names") -> list[dict]:
    """Rows to compare, youngest first, with Ronov's F and A and the window of each.

    '1976 names' maps the 1994 epochs onto Ronov's 1976 intervals by name, the
    sub-epochs pooled as duration-weighted means; '1994 ages' keeps all 28
    epochs at their own printed ages.
    """
    ep = ronov_epochs(ronov_table())
    if matching == "1976 names":
        groups = [(name, lo, hi, members) for name, lo, hi, members in RONOV_1976]
    else:
        groups = [(name, e["young"], e["old"], (name,)) for name, e in ep.items()]
    out = []
    for name, lo, hi, members in groups:
        d = np.array([ep[m]["dur"] for m in members])
        F = float(np.dot(d, [ep[m]["F"] for m in members]) / d.sum())
        A = float(np.dot(d, [ep[m]["A"] for m in members]) / d.sum())
        mid = (lo + hi) / 2
        window = ("Lower Cambrian" if hi >= 570 else "570-140 headline" if mid > 140
                  else "140-0 (Barron)")
        out.append({"matching": matching, "interval": name, "young_Ma": lo, "old_Ma": hi,
                    "mid_Ma": mid, "window": window, "ronov_F": F, "ronov_A": A})
    return out


def _interval_mean(f, lo: float, hi: float, per_myr: int = 100) -> float:
    n = max(1, round((hi - lo) * per_myr))
    xs = lo + (np.arange(n) + 0.5) * (hi - lo) / n
    return float(np.mean([f(x) for x in xs]))


def ronov_comparison() -> tuple[list[dict], list[dict]]:
    """Per-row values and per-window summaries for the declared comparison (3994, item 1)."""
    traces = {s: fid.forcings(source=s).f_A for s in SOURCES}
    rows, summary = [], []
    for matching in ("1976 names", "1994 ages"):
        base = ronov_rows(matching)
        plio = base[0]
        for r in base:
            r |= {"ronov_F_over_pliocene": r["ronov_F"] / plio["ronov_F"],
                  "ronov_A_over_pliocene": r["ronov_A"] / plio["ronov_A"]}
            for s, f in traces.items():
                r[f"{s}_midpoint"] = f(r["mid_Ma"])
                r[f"{s}_interval_mean"] = _interval_mean(f, r["young_Ma"], r["old_Ma"])
            rows.append(r)
        for s in SOURCES:
            for sampling in ("midpoint", "interval_mean"):
                for window in ("570-140 headline", "Lower Cambrian", "140-0 (Barron)"):
                    w = [r for r in base if r["window"] == window]
                    t = np.log([r[f"{s}_{sampling}"] for r in w])
                    for measure in ("F", "A"):
                        ro = np.log([r[f"ronov_{measure}"] for r in w])
                        levels = ({"today=1": ro, "over Pliocene": ro - np.log(plio["ronov_F"])}
                                  if measure == "F" else {"over Pliocene": ro - np.log(plio["ronov_A"])})
                        out = {"matching": matching, "trace": s, "sampling": sampling,
                               "window": window, "measure": measure, "n": len(w)}
                        if len(w) > 1:
                            dev = (t - t.mean()) - (ro - ro.mean())
                            out |= {"pearson_r_log": float(np.corrcoef(t, ro)[0, 1]),
                                    "rms_scale_free": float(np.sqrt(np.mean(dev ** 2))),
                                    "null_rms_scale_free": float(np.std(ro))}
                        for lab, ref in levels.items():
                            out |= {f"mean_log_{lab}": float(np.mean(t - ref)),
                                    f"rms_log_{lab}": float(np.sqrt(np.mean((t - ref) ** 2)))}
                        summary.append(out)
    return rows, summary


R6_WINDOWS = {"P": (235.0, 345.0), "K": (66.0, 132.0)}  # Ronov 1976 period boundaries
R6_GRID = tuple(round(0.05 * i, 2) for i in range(1, 31))  # 0.05-1.50; > 1.0 is diagnostic


def burial_peaks(r: g.Run) -> dict:
    a, fb = r.ages, r.series("F_bg")
    out = {}
    for k, (lo, hi) in R6_WINDOWS.items():
        sel = (a >= lo) & (a <= hi)
        i = int(np.argmax(fb[sel]))
        out |= {f"{k}_peak": float(fb[sel][i]), f"{k}_age": float(a[sel][i])}
    out["P_over_K"] = out["P_peak"] / out["K_peak"]
    return out


def r6_run(F: g.Forcings, start: str, c: float, standard: g.State,
           base: g.Readings = PRIMARY) -> dict:
    """One sweep point: the run, whether an exact start exists, and its failures.

    A re-shot start can be an exact endpoint root that fails the declared
    checks (GC-R87), so numerical convergence and admissibility are kept apart.
    """
    R = replace(base, f_C_old=c)
    if start == "re-shot":
        shot = g.shoot(F, R)
        exact = shot.roots > 0
        r = g.run(F, R, shot.start) if exact else None
        return {"run": r, "exact_root": exact, "admissible": shot.ok,
                "failures": "; ".join(sorted(shot.failures)), "start": shot.start}
    r = (g.run(F, R, standard) if start == "standard" else
         g.run(F, R, g.IDENTITY_START) if start == "identity" else g.table1_control(F, R))
    return {"run": r, "exact_root": "", "admissible": r.admissible,
            "failures": "; ".join(sorted(r.failures())),
            "start": standard if start == "standard" else g.IDENTITY_START}


def _ranges(cs: list[float]) -> str:
    out, grid = [], list(R6_GRID)
    for c in cs:
        if out and grid.index(c) == grid.index(out[-1][1]) + 1:
            out[-1][1] = c
        else:
            out.append([c, c])
    return ", ".join(f"{a:.2f}" if a == b else f"{a:.2f}-{b:.2f}" for a, b in out) or "none"


def _r6_interval(run, c0: float, c1: float) -> tuple[float | None, float | None]:
    """The root of P/K = 1 over the admissible part of one grid interval, and its edge.

    When exactly one end passes, the edge is bisected to 1e-4 from that end and
    the root is sought up to the last passing point found (GC-R106). The edge is
    returned rounded to 0.001 toward the admissible side. Each returned root and
    edge is checked to pass the declared checks.
    """
    ok0, ok1 = run(c0)["admissible"], run(c1)["admissible"]
    if not (ok0 or ok1):
        return None, None
    lo, hi, edge = c0, c1, None
    if ok0 != ok1:
        good, bad = (c0, c1) if ok0 else (c1, c0)
        while abs(good - bad) > 1e-4:
            m = (good + bad) / 2
            good, bad = (m, bad) if run(m)["admissible"] else (good, m)
        edge = float(np.ceil(good * 1000) / 1000 if ok1 else np.floor(good * 1000) / 1000)
        assert run(edge)["admissible"], (c0, c1, edge)
        lo, hi = (c0, good) if ok0 else (good, c1)

    def gap(c):
        return burial_peaks(run(c)["run"])["P_over_K"] - 1
    if lo == hi or gap(lo) * gap(hi) >= 0:
        return None, edge
    root = brentq(gap, lo, hi, xtol=1e-4)
    assert run(root)["admissible"] and abs(gap(root)) < 1e-3, (c0, c1, root)
    return root, edge


def _r6_sweep(F: g.Forcings, start: str, standard: g.State, base: g.Readings = PRIMARY):
    """One start over R6_GRID: the points, P/K at each, the roots of P/K = 1 over
    the admissible part of each grid interval, and the admissibility edges, keyed
    by the grid interval they fall in."""
    run = cache(lambda c: r6_run(F, start, c, standard, base))
    pts = {c: run(c) for c in R6_GRID}
    pk = {c: burial_peaks(p["run"])["P_over_K"] if p["run"] is not None else None
          for c, p in pts.items()}
    roots, edges = [], {}
    for c0, c1 in itertools.pairwise(R6_GRID):
        root, edge = _r6_interval(run, c0, c1)
        if root is not None:
            roots.append(root)
        if edge is not None:
            edges[c0, c1] = edge
    return pts, pk, roots, edges


def _spans(pts: dict, edges: dict) -> str:
    """Runs of passing grid points widened to their admissibility edges; a run
    reaching 0.05 or 1.50 stops at the sweep's limit."""
    grid, runs = list(R6_GRID), []
    for i, c in enumerate(grid):
        if pts[c]["admissible"]:
            if runs and runs[-1][1] == i - 1:
                runs[-1][1] = i
            else:
                runs.append([i, i])
    return ", ".join(f"{edges[grid[i - 1], grid[i]] if i else grid[i]:.3f}-"
                     f"{edges[grid[j], grid[j + 1]] if j < len(grid) - 1 else grid[j]:.3f}"
                     for i, j in runs) or "none"


def r6_rows() -> tuple[list[dict], list[dict]]:
    """The declared f_C_old sweep (3994, item 2): burial-peak ordering and admissibility.

    Boundaries are bisected to 1e-4 and rounded toward the admissible side, so
    each reported value passes the declared checks; they are conditional on
    those checks (GC-R89).
    """
    sweep, summary = [], []
    for s in SOURCES:
        F = fid.forcings(source=s)
        standard = g.shoot(F, g.Readings()).start
        for start in ("standard", "re-shot", "identity", "frozen"):
            points, pk, roots, edges = _r6_sweep(F, start, standard)
            for c, pt in points.items():
                row = {"trace": s, "start": start, "f_C_old": c, "exact_root": pt["exact_root"],
                       "admissible": pt["admissible"], "failures": pt["failures"],
                       "start_G": pt["start"].G, "start_dG": pt["start"].dG}
                if pt["run"] is not None:
                    row |= burial_peaks(pt["run"])
                sweep.append(row)
            good = [c for c in R6_GRID if points[c]["admissible"]]
            bad = [c for c in R6_GRID if not points[c]["admissible"]]

            below = [c for c in bad if good and c < min(good)]
            above = [c for c in bad if good and c > max(good)]
            fails = lambda cs: "; ".join(sorted({r["failures"] for r in sweep if r["trace"] == s  # noqa: E731
                                                 and r["start"] == start and r["f_C_old"] in cs}))
            summary.append({"trace": s, "start": start,
                            "P_over_K_at_0.5": pk[0.5], "P_over_K_at_0.75": pk[0.75],
                            "P_over_K_at_1.0": pk[1.0],
                            "C_star": "; ".join(f"{x:.4f}" for x in roots) or "none in 0.05-1.50",
                            "admissible_grid": _ranges(good),
                            "largest_failing_full_grid": max(bad) if bad else "none",
                            "largest_failing_to_1.0": max((c for c in bad if c <= 1.0), default="none"),
                            "lower_boundary": edges[max(below), min(good)] if below else "",
                            "failing_below": fails(below),
                            "upper_boundary": edges[max(good), min(above)] if above else "",
                            "failing_above": fails(above)})
    return sweep, summary


R1E_AGES = tuple(range(130, -1, -10))  # Table 3 rows fitted; 140 Ma and older cannot move
R1E_SEED = 1991


def _fb_at(r: g.Run, ages) -> np.ndarray:
    return np.interp(ages, r.ages[::-1], r.series("f_B")[::-1])


def r1e_readings(knots) -> g.Readings:
    return replace(g.Readings(), alpha="R1e", alpha_knots=tuple(float(k) for k in knots))


def r1e_fit(F: g.Forcings, start: g.State) -> dict:
    """Multi-start bounded least squares on the 14 rows; knots rounded to 0.01 permil."""
    target = np.array([g.TABLE3[a] for a in R1E_AGES])
    lo, hi = g.ALPHA_RECENT_RANGE
    n = len(g.R1E_KNOT_AGES) - 1

    def resid(k):
        r = g.run(F, r1e_readings(np.clip(k, lo, hi)), start)
        fb = _fb_at(r, R1E_AGES)
        return np.where(np.isfinite(fb) & (fb > 0), np.log(np.abs(fb) / target), 10.0)
    rng = np.random.default_rng(R1E_SEED)
    x0s = [np.full(n, lo), np.full(n, g.ALPHA_OLD), np.full(n, hi)] + \
          [rng.uniform(lo, hi, n) for _ in range(8)]
    fits = [least_squares(resid, x0, bounds=(lo, hi), method="trf") for x0 in x0s]
    costs = np.array([2 * f.cost for f in fits])
    best = fits[int(np.argmin(costs))]
    near = [f.x for f, c in zip(fits, costs) if c <= costs.min() + 1e-6]
    knots = tuple(float(np.round(k, 2)) for k in best.x)
    return {"knots": knots, "loss_best": float(costs.min()), "loss_worst": float(costs.max()),
            "starts_at_best": len(near),
            "knot_spread_at_best": float(np.max(np.ptp(np.array(near), axis=0)))}


def implied_alpha_frozen(F: g.Forcings, age: float) -> float:
    """The alpha_c that returns Table 3 at ``age`` on Table 1 rocks (unbounded)."""
    x = g.factors(age, F, g.Readings())
    def f(al):
        return g.f_B_closed(g.IDENTITY_START, replace(x, alpha=al)) - g.TABLE3[age]
    grid = np.linspace(5.0, 80.0, 301)
    vals = [f(a) for a in grid]
    for a0, a1, v0, v1 in zip(grid, grid[1:], vals, vals[1:]):
        if v0 * v1 <= 0:
            return float(brentq(f, a0, a1, xtol=1e-10))
    return float("nan")


def r1e_rows() -> tuple[list[dict], list[dict]]:
    """Fits, comparisons and the frozen-rock control declared in 3994, item 3."""
    fits, implied = [], []
    t_young = np.array([g.TABLE3[a] for a in R1E_AGES])
    t_all = np.array([g.TABLE3[a] for a in fid.T_AGES])
    for s in SOURCES:
        F = fid.forcings(source=s)
        standard = g.shoot(F, g.Readings()).start
        n18, a18, v18, _ = fid.fig18_trace("standard", s, "measured")
        young18 = n18 < 140
        for start_lab, start in (("standard", standard), ("identity", g.IDENTITY_START)):
            fit = r1e_fit(F, start)
            base = g.run(F, g.Readings(), start)
            row = {"trace": s, "start": start_lab}
            row |= {f"knot_{a}": k for a, k in zip(g.R1E_KNOT_AGES[1:], fit["knots"])}
            row["knots_on_bound"] = " ".join(
                str(a) for a, k in zip(g.R1E_KNOT_AGES[1:], fit["knots"])
                if k in g.ALPHA_RECENT_RANGE) or "none"
            row |= {k: v for k, v in fit.items() if k != "knots"}
            labels = {"R1e": r1e_readings(fit["knots"]), "R1a": g.Readings()} | {
                al: replace(g.Readings(), alpha=al) for al in ("R1b", "R1c", "R1d")}
            for lab, rd in labels.items():
                r = g.run(F, rd, start)
                if r.failures():
                    row[f"{lab}_status"] = "inadmissible: " + "; ".join(sorted(r.failures()))
                    continue
                row[f"{lab}_rms_log_14_rows"] = fid.rms_log(_fb_at(r, R1E_AGES), t_young)
                row[f"{lab}_fig18_rms_px_lt140"] = fid.rms_px(fid._f_bg(r, a18[young18]),
                                                             v18[young18], fid.FIG18_PX)
            mx, path = max_f_B_130(F, start)
            alt = g.run(F, replace(g.Readings(), alpha="R1c", plant_f_E=0.63), start)
            row |= {"table3_f_B_130": g.TABLE3[130], "max_f_B_130_found": mx,
                    "max_path_alpha_139_to_130": " ".join(f"{v:g}" for v in path),
                    "post_hoc_f_B_130_alpha30_plateau_0.63": float(_fb_at(alt, [130])[0]),
                    "post_hoc_plateau_0.63_admissible": alt.admissible}
            r = g.run(F, labels["R1e"], start)
            older = fid.T_AGES >= 140
            assert np.array_equal(_fb_at(r, fid.T_AGES[older]), _fb_at(base, fid.T_AGES[older]))
            end = r.states[-1]
            row |= {"end_C": end.C, "end_G": end.G, "end_dC": end.dC, "end_dG": end.dG}
            shot = g.shoot(F, labels["R1e"])
            rr = g.run(F, labels["R1e"], shot.start)
            row["reshot_diagnostic"] = ("failed: " + "; ".join(sorted(shot.failures))
                                        if not shot.ok else
                                        f"score 1 over 58 rows {fid.rms_log(_fb_at(rr, fid.T_AGES), t_all):.4f}")
            fits.append(row)
        for a in R1E_AGES:
            al = implied_alpha_frozen(F, a)
            implied.append({"trace": s, "age_Ma": a, "table3_f_B": g.TABLE3[a],
                            "alpha_implied_on_Table1_rocks": al,
                            "outside_21.8-30.0": bool(not (g.ALPHA_RECENT_RANGE[0] <= al
                                                         <= g.ALPHA_RECENT_RANGE[1]))})
    return fits, implied


R1E_LEVELS = tuple(round(21.8 + 0.2 * i, 1) for i in range(42))  # 21.8-30.0 permil


def r1e_level_profile() -> list[dict]:
    """Post hoc (GC-R90): all seven knots at one level, scored on both targets.

    The 140 Ma knot stays at 25.0, so alpha_c ramps to the level over 140-120 Ma.
    """
    rows, t = [], np.array([g.TABLE3[a] for a in R1E_AGES])
    for s in SOURCES:
        F = fid.forcings(source=s)
        standard = g.shoot(F, g.Readings()).start
        n18, a18, v18, _ = fid.fig18_trace("standard", s, "measured")
        young = n18 < 140
        for lab, st in (("standard", standard), ("identity", g.IDENTITY_START)):
            for level in R1E_LEVELS:
                r = g.run(F, r1e_readings((level,) * 7), st)
                rows.append({"trace": s, "start": lab, "knot_level": level, "admissible": r.admissible,
                             "rms_log_14_rows": fid.rms_log(_fb_at(r, R1E_AGES), t),
                             "fig18_rms_px_lt140": fid.rms_px(fid._f_bg(r, a18[young]), v18[young],
                                                              fid.FIG18_PX)})
    return rows


def f_B_130_function(F: g.Forcings, start: g.State):
    """f_B at 130 Ma as a function of alpha_c at 139, ..., 130 Ma (140 Ma fixed
    at 25.0), stepping the published equations from the primary run's 140 Ma state."""
    base = g.run(F, g.Readings(), start)
    s140 = base.states[list(base.ages).index(140)]
    x = {a: g.factors(a, F, g.Readings()) for a in range(140, 129, -1)}

    def fb(path) -> float:
        s_ = s140
        for a, al in zip(range(140, 130, -1), (g.ALPHA_OLD, *path[:-1])):
            xa = replace(x[a], alpha=al)
            s_ = g.advance(s_, g.fluxes(s_, xa, g.f_B_closed(s_, xa)), xa, 1.0)
        return float(g.f_B_closed(s_, replace(x[130], alpha=path[-1])))
    return fb


def max_f_B_130(F: g.Forcings, start: g.State) -> tuple[float, tuple]:
    """Post hoc (GC-R92): the largest f_B at 130 Ma found over alpha_c paths
    inside 21.8-30 permil, one value per Myr after 140 Ma (corners, then
    bounded refinement). A value reached bounds the supremum from below;
    Codex's interval bound (GC-R92) bounds it from above."""
    lo, hi = g.ALPHA_RECENT_RANGE
    fb = f_B_130_function(F, start)
    corner = max(itertools.product((lo, hi), repeat=10), key=fb)
    res = minimize(lambda v: -fb(v), np.array(corner), bounds=[(lo, hi)] * 10, method="L-BFGS-B")
    best = res.x if -res.fun > fb(corner) else np.array(corner)
    return fb(best), tuple(float(round(v, 2)) for v in best)


def r6_alpha_variants() -> dict[str, g.Readings]:
    """alpha_c after 140 Ma: the declared readings, and Fig. 18's optimum level
    (r1e_level_profile.csv) ramped from 25 permil over 140-120 Ma."""
    return {"R1b": replace(g.Readings(), alpha="R1b"), "R1d": replace(g.Readings(), alpha="R1d"),
            "R1a": g.Readings(), "level 26.5": r1e_readings((26.5,) * 7),
            "R1c": replace(g.Readings(), alpha="R1c")}


def r6_alpha_rows() -> list[dict]:
    """Post hoc (GC-G1, thread 200): the R6 sweep repeated under each alpha_c
    history after 140 Ma; the declared sweep holds R1a.

    A fixed start keeps its Permo-Carboniferous maximum, so only K moves; a
    re-shot start moves both. The 26.5 permil level was chosen on Fig. 18's
    young markers, the curve that also carries Berner's K peak. Grid entries
    (admissible_grid, largest_failing_*) are kept apart from the bisected
    admissible spans and the roots, which are continuous (GC-R106).
    """
    rows = []
    for s in SOURCES:
        F = fid.forcings(source=s)
        standard = g.shoot(F, g.Readings()).start
        for lab, base in r6_alpha_variants().items():
            for start in ("standard", "re-shot", "identity", "frozen"):
                pts, pk, roots, edges = _r6_sweep(F, start, standard, base)
                bad = [c for c in R6_GRID if not pts[c]["admissible"]]
                rows.append({"trace": s, "alpha": lab, "start": start,
                             "P_over_K_at_0.5": pk[0.5], "P_over_K_at_0.75": pk[0.75],
                             "P_over_K_at_1.0": pk[1.0],
                             "inadmissible_at": " ".join(f"{c:g}" for c in (0.5, 0.75, 1.0)
                                                         if not pts[c]["admissible"]) or "none",
                             "C_star": "; ".join(f"{x:.4f}" for x in roots) or "none in 0.05-1.50",
                             "admissible_grid": _ranges([c for c in R6_GRID if pts[c]["admissible"]]),
                             "largest_failing_full_grid": max(bad) if bad else "none",
                             "largest_failing_to_1.0": max((c for c in bad if c <= 1.0), default="none"),
                             "admissible_spans": _spans(pts, edges),
                             "start_G_at_0.75": pts[0.75]["start"].G,
                             "start_dG_at_0.75": pts[0.75]["start"].dG})
    return rows


PERIODS = {"Mesozoic": (66.0, 235.0), "Permo-Carboniferous": (235.0, 345.0)}  # Ronov 1976


def held_delta_o(F: g.Forcings, value: float) -> g.Forcings:
    return replace(F, delta_o=lambda a: value)


def period_contrast() -> list[dict]:
    """Post hoc (GC-R97): median RCO2 at the measured Fig. 20 markers over the
    Mesozoic divided by the Permo-Carboniferous median, for the plotted curve,
    three rock treatments and the forcing ratio converted by the same laws.

    GC-G2 adds the isotope null declared in #3863 and dropped in #3904 as a
    duplicate of Fig. 15: delta_o held at Fig. 15's 1.0 permil (p. 365), and,
    as a sensitivity, at the trace's 570-0 Ma mean. Scores 1 (58 Table 3 rows)
    and 3 (57 Fig. 20 markers, px) sit beside each ratio.
    """
    R, rows = g.Readings(), []
    for s in SOURCES:
        F = fid.forcings(source=s)
        a, v, _, _ = fid.figure_markers(s, "measured")
        (m0, m1), (p0, p1) = PERIODS["Mesozoic"], PERIODS["Permo-Carboniferous"]
        meso, pc = (a >= m0) & (a <= m1), (a > p0) & (a <= p1)
        standard = g.shoot(F, R).start
        fo = fid.forcing_only(F, R)

        def run_cols(r: g.Run) -> tuple:
            return fid.rco2_at(r, a), fid.table_fb(r), "ok" if r.admissible else "inadmissible"
        series = {("plotted (Fig. 20)", ""): (v, None, ""),
                  ("primary, standard shot", ""): run_cols(g.run(F, R, standard)),
                  ("identity start", ""): run_cols(g.run(F, R, g.IDENTITY_START)),
                  ("rocks frozen at Table 1", ""): run_cols(g.table1_control(F, R)),
                  ("forcing ratio (control)", ""): (
                      np.array([g.rco2(x, fb, R.mix, R.fert) for x, fb in zip(a, fo(a))]),
                      fo(fid.T_AGES), "")}
        mean = float(np.mean([F.delta_o(t) for t in range(g.START_AGE, -1, -1)]))
        for held, tag in ((g.DELTA_O0, "delta_o held at 1.0"), (mean, "delta_o held at its mean")):
            Fh = held_delta_o(F, held)
            shot = g.shoot(Fh, R)
            series |= {(f"{tag}: standard start, inherited", held): run_cols(g.run(Fh, R, standard)),
                       (f"{tag}: re-shot", held): (run_cols(g.run(Fh, R, shot.start)) if shot.ok else
                                                   (None, None, "; ".join(sorted(shot.failures)))),
                       (f"{tag}: identity start", held): run_cols(g.run(Fh, R, g.IDENTITY_START)),
                       (f"{tag}: rocks frozen", held): run_cols(g.table1_control(Fh, R))}
        for (lab, held), (x, fb, status) in series.items():
            row = {"trace": s, "series": lab, "delta_o_held": held, "status": status,
                   "n_mesozoic": int(meso.sum()), "n_permo_carboniferous": int(pc.sum())}
            if x is not None:
                row |= {"median_mesozoic": float(np.median(x[meso])),
                        "median_permo_carboniferous": float(np.median(x[pc])),
                        "ratio": float(np.median(x[meso]) / np.median(x[pc])),
                        "score1_rms_log": fid.rms_log(fb, fid.T_FB) if fb is not None else "",
                        "score3_px": fid.rms_px(x, v) if fb is not None else ""}
            rows.append(row)
    return rows


def write_all(out: Path = fid.OUT) -> None:
    rows, summary = ronov_comparison()
    fid._csv(rows, out / "ronov1994_rows.csv")
    fid._csv(summary, out / "ronov1994_summary.csv")
    sweep, r6s = r6_rows()
    fid._csv(sweep, out / "r6_sweep.csv")
    fid._csv(r6s, out / "r6_summary.csv")
    fid._csv(r6_alpha_rows(), out / "r6_alpha.csv")
    fits, implied = r1e_rows()
    fid._csv(fits, out / "r1e_fits.csv")
    fid._csv(implied, out / "r1e_implied_alpha.csv")
    fid._csv(r1e_level_profile(), out / "r1e_level_profile.csv")
    fid._csv(period_contrast(), out / "period_contrast.csv")


if __name__ == "__main__":
    write_all()
