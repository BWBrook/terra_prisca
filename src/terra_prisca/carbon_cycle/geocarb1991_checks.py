"""GEOCARB I checks declared on thread 199, message 3994, before they were computed.

- Ronov (1994), Table 1, against the land-area trace of Fig. 3: a plausibility
  check on the input, not a GEOCARB input.
- R6: the f_C lower bound behind Fig. 19, by the ordering of the model's
  Permo-Carboniferous and Cretaceous organic-burial maxima.
- R1e: alpha_c over 140-0 Ma fitted to Table 3's young rows on shared starts.
"""

from __future__ import annotations

import csv
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, least_squares

from . import geocarb1991 as g
from . import geocarb1991_fidelity as fid

RONOV_TABLE = Path("models/carbon_cycle/transcribed/ronov1994_table1.csv")
SOURCES = ("claude", "codex")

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


def r6_run(F: g.Forcings, start: str, c: float, standard: g.State) -> g.Run | None:
    R = replace(g.Readings(), f_C_old=c)
    if start == "standard":
        return g.run(F, R, standard)
    if start == "identity":
        return g.run(F, R, g.IDENTITY_START)
    if start == "frozen":
        return g.table1_control(F, R)
    shot = g.shoot(F, R)
    return g.run(F, R, shot.start) if shot.ok else None


def r6_rows() -> tuple[list[dict], list[dict]]:
    """The declared f_C_old sweep (3994, item 2): burial-peak ordering and admissibility."""
    sweep, summary = [], []
    for s in SOURCES:
        F = fid.forcings(source=s)
        standard = g.shoot(F, g.Readings()).start
        for start in ("standard", "re-shot", "identity", "frozen"):
            def ratio(c):
                r = r6_run(F, start, c, standard)
                return None if r is None else (burial_peaks(r)["P_over_K"], r.admissible, r)
            pts = []
            for c in R6_GRID:
                res = ratio(c)
                row = {"trace": s, "start": start, "f_C_old": c}
                if res is None:
                    row["failures"] = "no exact root"
                    pts.append((c, None, False))
                else:
                    q, ok, r = res
                    row |= burial_peaks(r) | {"admissible": ok,
                                              "failures": "; ".join(sorted(r.failures()))}
                    pts.append((c, q, ok))
                sweep.append(row)
            roots = []
            for (c0, q0, ok0), (c1, q1, ok1) in zip(pts, pts[1:]):
                if q0 is not None and q1 is not None and ok0 and ok1 and (q0 - 1) * (q1 - 1) < 0:
                    roots.append(brentq(lambda c: ratio(c)[0] - 1, c0, c1, xtol=1e-4))
            ok_grid = [c for c, q, ok in pts if ok]

            def boundary(bad, good):
                while abs(good - bad) > 1e-3:
                    m = (bad + good) / 2
                    res = ratio(m)
                    bad, good = (bad, m) if res is not None and res[1] else (m, good)
                return round(good, 3)

            def failing(cs):
                return "; ".join(sorted({row["failures"] for row in sweep if row["trace"] == s
                                         and row["start"] == start and row["f_C_old"] in cs}))
            below = [c for c, q, ok in pts if not ok and ok_grid and c < min(ok_grid)]
            above = [c for c, q, ok in pts if not ok and ok_grid and c > max(ok_grid)]
            q = {c: qq for c, qq, ok in pts}
            summary.append({"trace": s, "start": start, "P_over_K_at_0.5": q[0.5],
                            "P_over_K_at_0.75": q[0.75], "P_over_K_at_1.0": q[1.0],
                            "C_star": "; ".join(f"{x:.4f}" for x in roots) or "none in 0.05-1.50",
                            "admissible_grid": f"{min(ok_grid):.2f}-{max(ok_grid):.2f}" if ok_grid else "none",
                            "lower_boundary": boundary(max(below), min(ok_grid)) if below else "",
                            "failing_below": failing(below),
                            "upper_boundary": boundary(min(above), max(ok_grid)) if above else "",
                            "failing_above": failing(above)})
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


def write_all(out: Path = fid.OUT) -> None:
    rows, summary = ronov_comparison()
    fid._csv(rows, out / "ronov1994_rows.csv")
    fid._csv(summary, out / "ronov1994_summary.csv")
    sweep, r6s = r6_rows()
    fid._csv(sweep, out / "r6_sweep.csv")
    fid._csv(r6s, out / "r6_summary.csv")
    fits, implied = r1e_rows()
    fid._csv(fits, out / "r1e_fits.csv")
    fid._csv(implied, out / "r1e_implied_alpha.csv")


if __name__ == "__main__":
    write_all()
