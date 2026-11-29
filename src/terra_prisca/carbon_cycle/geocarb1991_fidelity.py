"""GEOCARB I fidelity runs: digitised forcings, labelled readings and the three scores.

Score 1 compares model f_B with Table 3; score 2 compares Table 3, converted
through Table 2, with Fig. 20; score 3 compares model RCO2 with Fig. 20. Each
is the RMS of the natural-log ratio over a stated support, and the figure
scores also give the declared RMS vertical residual in native pixels. An
inadmissible run is a failed row, never a partial score. Protocol: board
thread 199, messages 3904, 3907, 3924 and the GC-R33-R51 dispositions.
"""

from __future__ import annotations

import csv
import itertools
import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from . import geocarb1991 as g

TRACES = Path("models/carbon_cycle/digitised")
FIRST_FREEZE = TRACES / "first_freeze"
OUT = Path("models/carbon_cycle/fidelity")
FIGURE_OF = {"delta_o": "fig2_delta_o", "f_A": "fig3_f_A", "f_D": "fig3_f_D", "f_G": "fig4_f_G"}
T_AGES = np.array(sorted(g.TABLE3))
T_FB = np.array([g.TABLE3[a] for a in T_AGES])
SUPPORTS = {"all 58": T_AGES >= 0, "10-570 (R1d holdout)": T_AGES >= 10,
            ">=350": T_AGES >= 350, "<350": T_AGES < 350,
            "300-130 plateau": (T_AGES <= 300) & (T_AGES >= 130)}


def read_trace(name: str, source: str = "claude", root: Path = TRACES) -> list[dict]:
    return list(csv.DictReader((root / (name if source == "claude" else f"codex_{name}")
                                ).with_suffix(".csv").open()))


def per_px(name: str, root: Path = TRACES) -> float:
    cal = json.loads((root / "calibration.json").read_text())
    return cal[name.split("_")[0]]["axes"]["value_per_px"]


def series(name: str, source: str = "claude", clock: str = "measured", present: str = "pinned",
           shift_px: float = 0.0, drop: tuple = (), root: Path = TRACES,
           oldest: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(ages ascending, values) for one input trace under the R8 options.

    ``present`` 'pinned' puts 1 at 0 Ma (primary); 'traced' puts the youngest
    marker's own value at 0 Ma (R8d). ``oldest`` replaces the oldest value
    (R8h, the printed f_A = 1). ``drop`` removes nodes, which are then
    interpolated (R8g).
    """
    rows = [r for r in read_trace(name, source, root) if int(r["node_Ma"]) not in drop]
    a = np.array([float(r["age_Ma"] if clock == "measured" else r["node_Ma"]) for r in rows])
    v = np.array([float(r["value"]) for r in rows]) + shift_px * per_px(name, root)
    order = np.argsort(a)
    a, v = a[order], v[order]
    a[0] = 0.0
    if present == "pinned":
        v[0] = 1.0
    if oldest is not None:
        a[-1], v[-1] = max(a[-1], 570.0), oldest
    return a, v


def forcings(source: str = "claude", clock: str = "measured", present: str = "pinned",
             shifts: dict | None = None, drop: dict | None = None, root: Path = TRACES,
             f_A_570: float | None = None) -> g.Forcings:
    """Piecewise-linear forcings through the markers, held constant beyond them."""
    tab = {k: series(n, source, clock, present, (shifts or {}).get(k, 0.0),
                     (drop or {}).get(k, ()), root, f_A_570 if k == "f_A" else None)
           for k, n in FIGURE_OF.items()}

    def f(k):
        xa, ya = tab[k]
        return lambda age: float(np.interp(age, xa, ya))
    return g.Forcings(f_A=f("f_A"), f_D=f("f_D"), f_G=f("f_G"), delta_o=f("delta_o"))


def figure_markers(source: str = "claude", clock: str = "measured"):
    """Fig. 20 markers inside the model's 0-570 Ma domain: (ages, values, nodes, excluded)."""
    rows = read_trace("fig20_rco2", source)
    a = np.array([float(r["age_Ma"] if clock == "measured" else r["node_Ma"]) for r in rows])
    v = np.array([float(r["value"]) for r in rows])
    n = np.array([int(r["node_Ma"]) for r in rows])
    keep = (a >= 0) & (a <= 570)
    return a[keep], v[keep], n[keep], [int(x) for x in n[~keep]]


FIG20_PX = per_px("fig20_rco2")


def rms_log(model, target) -> float:
    with np.errstate(all="ignore"):
        r = np.log(np.asarray(model, float) / np.asarray(target, float))
    return float(np.sqrt(np.mean(r ** 2))) if np.all(np.isfinite(r)) else float("nan")


def rms_px(model, target, value_per_px: float = FIG20_PX) -> float:
    d = (np.asarray(model, float) - np.asarray(target, float)) / value_per_px
    return float(np.sqrt(np.mean(d ** 2)))


def rco2_at(r: g.Run, ages) -> np.ndarray:
    return np.interp(ages, r.ages[::-1], r.rco2[::-1])


def score3_cols(rco2_of_age) -> dict:
    """Score 3 on Claude's Fig. 20 trace, on the blind trace, and on the nominal-node clock.

    Both losses are given: RMS log ratio and the declared RMS vertical pixel
    residual, the latter also split at the 350 Ma node label.
    """
    out = {}
    for tag, src, clock in (("", "claude", "measured"), ("_blind_target", "codex", "measured"),
                            ("_nominal_clock", "claude", "nominal")):
        a, v, n, excl = figure_markers(src, clock)
        m = rco2_of_age(a)
        out |= {f"score3{tag}": rms_log(m, v), f"score3{tag}_px": rms_px(m, v), f"n3{tag}": len(a)}
        if tag == "":
            old = n >= 350
            out |= {"score3_px_ge350": rms_px(m[old], v[old]),
                    "score3_px_lt350": rms_px(m[~old], v[~old]),
                    "fig20_excluded": " ".join(map(str, excl))}
    return out


def score1_cols(fb_at_tables: np.ndarray, support: str = "all 58") -> dict:
    """Score 1 on the reading's support; every sub-score is intersected with it."""
    s = SUPPORTS[support]
    out = {"support1": support, "n1": int(s.sum()), "score1": rms_log(fb_at_tables[s], T_FB[s])}
    for key, sub_ in (("ge350", ">=350"), ("lt350", "<350"), ("plateau", "300-130 plateau")):
        m = s & SUPPORTS[sub_]
        out |= {f"score1_{key}": rms_log(fb_at_tables[m], T_FB[m]), f"n1_{key}": int(m.sum())}
    return out


def table_fb(r: g.Run) -> np.ndarray:
    idx = {int(round(a * 1000)): i for i, a in enumerate(r.ages)}
    fb = r.series("f_B")
    return np.array([fb[idx[a * 1000]] for a in T_AGES])


def row(label: str, start: str, r: g.Run | None, inputs: str = "Claude trace",
        support: str = "all 58", note: str = "", extra: dict | None = None) -> dict:
    base = {"reading": label, "start": start, "inputs": inputs, "note": note}
    if r is None:
        return base | {"status": "failed"} | (extra or {})
    fails = r.failures()
    res = r.residuals()
    base |= {"status": "ok" if not fails else "failed",
             "failures": "; ".join(f"{k} at {len(v)} ages ({v.max():g}-{v.min():g} Ma)"
                                   for k, v in fails.items()),
             "eq1_max": res["eq1"], "eq2_max": res["eq2"], "eq11_max": res["eq11"]}
    if fails:
        return base | (extra or {})
    s0, s1 = r.states[0], r.states[-1]
    f1 = r.fluxes[-1]
    base |= score1_cols(table_fb(r), support) | score3_cols(lambda a: rco2_at(r, a))
    base |= {"f_B_570": r.series("f_B")[0], "f_B_0": r.series("f_B")[-1], "rco2_0": r.rco2[-1],
             "C_570": s0.C, "G_570": s0.G, "dC_570": s0.dC, "dG_570": s0.dG,
             "C_0": s1.C, "G_0": s1.G, "dC_0": s1.dC, "dG_0": s1.dG,
             "F_bc_0": f1.F_bc, "F_bg_0": f1.F_bg, "F_ws_0": f1.F_ws,
             "G_range": float(r.series("G").max() / r.series("G").min())}
    return base | (extra or {})


def shot_row(label, F, rd, inputs="Claude trace", support="all 58", note=""):
    s = g.shoot(F, rd)
    extra = {"shot_roots": s.roots, "shot_miss_C": s.miss[0], "shot_miss_dC": s.miss[1]}
    if s.ok:
        return row(label, "re-shot", g.run(F, rd, s.start), inputs, support, note, extra)
    return row(label, "re-shot", None, inputs, support, note, extra | {
        "failures": "; ".join(f"{k} at {len(v)} ages" for k, v in s.failures.items())})


def forcing_only(F, R, scale: float = 1.0):
    """GC-R9 control: f_G f_C / (f_A f_D f_R f_E), normalised to today, as f_B."""
    return lambda a: scale * np.array([g.forcing_ratio(x, F, R) for x in np.atleast_1d(a)])


def run_all() -> tuple[list[dict], dict]:
    F, R = forcings(), g.Readings()
    shot = g.shoot(F, R)
    std = shot.start
    runs = {"primary": g.run(F, R, std), "identity": g.run(F, R, g.IDENTITY_START),
            "frozen": g.table1_control(F, R)}
    rows = [row("primary", "standard", runs["primary"], extra={
        "shot_roots": shot.roots, "shot_miss_C": shot.miss[0], "shot_miss_dC": shot.miss[1]})]
    variants = {
        "R1b alpha 21.8": {"alpha": "R1b"}, "R1c alpha 30.0": {"alpha": "R1c"},
        "R1d alpha ramp": {"alpha": "R1d"}, "R3b blend inverses": {"mix": "blend_inverse"},
        "R4b f_C Table 2": {"f_C": "table2"}, "R5b f_E 0.16": {"pre_plant_f_E": 0.16},
        "R7b midpoint": {"forcing_point": "midpoint"}, "R7c dt 0.1": {"dt": 0.1},
        "R9b lagged": {"solve": "lagged"}, "R9c two passes": {"solve": "two_pass"},
        "R9b lagged, seed 1": {"solve": "lagged", "first_seed": 1.0},
    }
    for label, kw in variants.items():
        rd = replace(R, **kw)
        sup = "10-570 (R1d holdout)" if label.startswith("R1d") else "all 58"
        rows.append(row(label, "standard", g.run(F, rd, std), support=sup))
        if label.startswith(("R1", "R4", "R7")):
            rows.append(shot_row(label, F, rd, support=sup))
    rows.append(row("R2b identity start", "identity", runs["identity"]))
    inputs = {
        "R8c blind forcing trace": dict(source="codex"),
        "R8d traced present-day values": dict(present="traced"),
        "R8e nominal-node clock (post hoc)": dict(clock="nominal"),
        "R8f first freeze (dd95518)": dict(root=FIRST_FREEZE),
        "R8g f_A(240) from its neighbours": dict(drop={"f_A": (240,)}),
        "R8h f_A(570) = 1 as printed": dict(f_A_570=1.0),
    }
    for label, kw in inputs.items():
        F2 = forcings(**kw)
        rows.append(row(label, "standard", g.run(F2, R, std), inputs=label.split(" ", 1)[1]))
        if label.startswith(("R8c", "R8f")):
            rows.append(shot_row(label, F2, R, inputs=label.split(" ", 1)[1]))
    for label, start, r2 in (
            ("R8c blind forcing trace", "identity", g.run(forcings(source="codex"), R, g.IDENTITY_START)),
            ("R8c blind forcing trace, rocks frozen", "Table 1", g.table1_control(forcings(source="codex"), R))):
        rows.append(row(label, start, r2, inputs="blind forcing trace"))
    jitter = []
    for signs in itertools.product((-1.0, 1.0), repeat=4):
        r2 = g.run(forcings(shifts=dict(zip(FIGURE_OF, signs))), R, std)
        a, v, _, _ = figure_markers()
        m = rco2_at(r2, a)
        jitter.append({"score1": rms_log(table_fb(r2), T_FB), "score3": rms_log(m, v),
                       "score3_px": rms_px(m, v), "signs": signs})
    for col in ("score1", "score3", "score3_px"):
        for tag, j in (("min", min(jitter, key=lambda q: q[col])), ("max", max(jitter, key=lambda q: q[col]))):
            rows.append({"reading": f"R8b ±1 px, 16 sign choices: {col} {tag}", "start": "standard",
                         "inputs": "Claude trace shifted", "status": "ok", "support1": "all 58",
                         "n1": 58, "n3": 57, "score1": j["score1"], "score3": j["score3"],
                         "score3_px": j["score3_px"],
                         "note": "signs (delta_o f_A f_D f_G) " + " ".join(f"{s:+.0f}" for s in j["signs"])})
    rows.append(row("control: rocks frozen at Table 1", "Table 1", runs["frozen"]))
    ratio = forcing_only(F, R)
    fb_ratio = ratio(T_AGES)
    k = float(np.exp(np.mean(np.log(T_FB / fb_ratio))))
    for label, sc, note in (("control: forcing ratio, as declared", 1.0, "normalised to today; no fit"),
                            ("calibration: forcing ratio x fitted scale", k,
                             f"scale {k:.5f} fitted to the 58 Table 3 rows")):
        fr = forcing_only(F, R, sc)
        rows.append({"reading": label, "start": "-", "inputs": "Claude trace", "status": "ok",
                     "note": note} | score1_cols(fr(T_AGES))
                    | score3_cols(lambda a, fr=fr: np.array([g.rco2(x, y) for x, y in zip(a, fr(a))])))
    rows.append({"reading": "null: constant f_B at the Table 3 mean", "start": "-", "status": "ok",
                 "support1": "all 58", "n1": 58,
                 "score1": rms_log(np.full_like(T_FB, T_FB.mean()), T_FB)})
    rd = replace(R, plant_f_E=0.63)
    for label, start, r2 in (("post hoc: f_E plateau 0.63", "standard", g.run(F, rd, std)),
                             ("post hoc: f_E plateau 0.63", "identity", g.run(F, rd, g.IDENTITY_START)),
                             ("post hoc: f_E plateau 0.63, rocks frozen", "Table 1", g.table1_control(F, rd))):
        rows.append(row(label, start, r2, note="Berner (1990) Table 2 alternative; 0.75 stays standard"))
    return rows, runs


def timing_rows(runs: dict) -> list[dict]:
    """Score 1 with the table shifted: model f_B(t) against Table 3 at t + lag, 10-560 Ma."""
    ages = T_AGES[(T_AGES >= 10) & (T_AGES <= 560)]
    out = []
    for k, r in runs.items():
        fb = dict(zip(T_AGES, table_fb(r)))
        for lag in (-10, 0, 10):
            m = np.array([fb[a] for a in ages])
            tv = np.array([g.TABLE3[a + lag] for a in ages])
            out.append({"run": k, "lag_Myr": lag, "convention": "Table 3 at t + lag against model at t",
                        "support": "10-560 Ma", "n": len(ages), "rms_log": rms_log(m, tv)})
    return out


TRANSITION_NODES = (340, 330, 320, 310, 120, 110, 100, 90)


def score2_rows() -> list[dict]:
    """Table 3 through Table 2 against Fig. 20, by clock, conversion, interpolation and shift."""
    out = []
    for mix in ("fixed_r", "blend_inverse"):
        conv = {a: g.rco2(a, fb, mix) for a, fb in g.TABLE3.items()}
        a, v, n, excl = figure_markers("claude", "nominal")
        for shift in (0, -10, 10):
            for sup, keep in (("all 58", (n + shift >= 0) & (n + shift <= 570) & (shift == 0)),
                              ("10-560", (n >= 10) & (n <= 560))):
                if not keep.any():
                    continue
                m = np.array([conv[x + shift] for x in n[keep]])
                out.append({"conversion": mix, "clock": "nominal nodes", "interpolated": "-",
                            "shift_Myr": shift, "support": sup, "n": int(keep.sum()),
                            "rms_log": rms_log(m, v[keep]), "rms_px": rms_px(m, v[keep])})
        a, v, n, excl = figure_markers("claude", "measured")
        for shift in (0, -10, 10):
            for interp in ("RCO2", "f_B"):
                for sup, keep in (("0-570", (a >= 0) & (shift == 0)),
                                  ("10-560", (a >= 10) & (a <= 560))):
                    if not keep.any():
                        continue
                    ages = a[keep] + shift
                    if interp == "RCO2":
                        m = np.interp(ages, T_AGES, [conv[x] for x in T_AGES])
                    else:
                        fbi = np.interp(ages, T_AGES, T_FB)
                        m = np.array([g.rco2(x, y, mix) for x, y in zip(ages, fbi)])
                    out.append({"conversion": mix, "clock": "measured ages",
                                "interpolated": interp, "shift_Myr": shift, "support": sup,
                                "n": int(keep.sum()), "rms_log": rms_log(m, v[keep]),
                                "rms_px": rms_px(m, v[keep])})
        an, vn, nn, _ = figure_markers("claude", "nominal")
        am, vm, nm, _ = figure_markers("claude", "measured")
        windows = (("eight interior transition nodes", np.isin(nn, TRANSITION_NODES), np.isin(nm, TRANSITION_NODES)),
                   ("linear regime, nodes 570-350", nn >= 350, am >= 350))
        for name, kn, km in windows:
            mn = np.array([conv[x] for x in nn[kn]])
            mm = np.interp(am[km], T_AGES, [conv[x] for x in T_AGES])
            for clock, m, v in (("nominal nodes", mn, vn[kn]), ("measured ages, RCO2 interpolated", mm, vm[km])):
                rel = 100 * (m / v - 1)
                out.append({"conversion": mix, "clock": clock, "interpolated": "RCO2" if "measured" in clock else "-",
                            "shift_Myr": 0, "support": name, "n": len(v), "rms_log": rms_log(m, v),
                            "rms_px": rms_px(m, v), "rms_rel_pct": float(np.sqrt(np.mean(rel ** 2))),
                            "max_abs_rel_pct": float(np.abs(rel).max())})
    return out


def residual_tables(runs: dict) -> tuple[list[str], list[str]]:
    F, R = forcings(), g.Readings()
    fbs = {k: table_fb(r) for k, r in runs.items()}
    fbs["R1d_standard"] = table_fb(g.run(F, replace(R, alpha="R1d"), g.shoot(F, R).start))
    fbs["forcing_only"] = forcing_only(F, R)(T_AGES)
    t_lines = ["age_Ma,f_B_table3," + ",".join(f"f_B_{k},pct_{k}" for k in fbs)]
    for i, a in enumerate(T_AGES):
        t_lines.append(f"{a},{T_FB[i]:.2f}," + ",".join(
            f"{fbs[k][i]:.5f},{100 * (fbs[k][i] / T_FB[i] - 1):+.3f}" for k in fbs))
    rows = read_trace("fig20_rco2")
    blind = {int(r["node_Ma"]): float(r["value"]) for r in read_trace("fig20_rco2", "codex")}
    conv = {m: {a: g.rco2(a, fb, m) for a, fb in g.TABLE3.items()} for m in ("fixed_r", "blend_inverse")}
    f_lines = ["node_Ma,age_Ma,in_domain,fig20,fig20_blind,"
               "table3_fixed_r_at_node,table3_blend_inverse_at_node,"
               "table3_fixed_r_at_age_RCO2_interp,table3_fixed_r_at_age_fB_interp,"
               + ",".join(f"model_{k}_at_age" for k in runs)
               + ",px_table3_fixed_r_at_node,px_table3_fixed_r_at_age_RCO2_interp,"
               + ",".join(f"px_model_{k}_at_age" for k in runs) + ",flag"]
    nan = float("nan")
    for r in rows:
        n, a, v = int(r["node_Ma"]), float(r["age_Ma"]), float(r["value"])
        dom = 0 <= a <= 570
        mods = [float(rco2_at(runs[k], a)) if dom else nan for k in runs]
        at_r = float(np.interp(a, T_AGES, [conv["fixed_r"][x] for x in T_AGES])) if dom else nan
        at_f = float(g.rco2(a, float(np.interp(a, T_AGES, T_FB)))) if dom else nan
        f_lines.append(
            f"{n},{a:.3f},{int(dom)},{v:.5f},{blind.get(n, nan):.5f},"
            f"{conv['fixed_r'][n]:.5f},{conv['blend_inverse'][n]:.5f},{at_r:.5f},{at_f:.5f},"
            + ",".join(f"{m:.5f}" for m in mods)
            + f",{(conv['fixed_r'][n] - v) / FIG20_PX:+.2f},{(at_r - v) / FIG20_PX:+.2f},"
            + ",".join(f"{(m - v) / FIG20_PX:+.2f}" for m in mods) + "," + r["flag"])
    return t_lines, f_lines


FIG18_PX = per_px("fig18_F_bg_standard")


def no_tectonics(F: g.Forcings) -> g.Forcings:
    """Fig. 18's second run: f_A = f_D = f_G = 1 (so f_R = 1), delta_o from Fig. 2."""
    one = lambda a: 1.0  # noqa: E731
    return g.Forcings(f_A=one, f_D=one, f_G=one, delta_o=F.delta_o)


def fig18_trace(curve: str, source: str = "claude", clock: str = "measured",
                shared_footprint: bool = False):
    """(nodes, ages, values, quality) of one Fig. 18 curve, inside 0-570 Ma on that clock.

    Stars that neither reader could resolve inside a shared footprint are
    left out unless ``shared_footprint`` asks for the labelled sensitivity.
    """
    rows = [r for r in read_trace(f"fig18_F_bg_{curve}", source)
            if shared_footprint or "unresolved" not in r.get("flag", "")]
    n = np.array([int(r["node_Ma"]) for r in rows])
    a = np.array([float(r["age_Ma"]) for r in rows]) if clock == "measured" else n.astype(float)
    v = np.array([float(r["value"]) for r in rows])
    q = np.array([(r.get("quality") or ("uncertain" if "uncertain" in r.get("flag", "") else "clear"))
                  for r in rows])
    keep = (a >= 0) & (a <= 570)
    return n[keep], a[keep], v[keep], q[keep]


def fig18_runs() -> list[tuple[str, str, g.Run, g.Run | None]]:
    """(label, start, standard-forcing run, no-tectonics run on the same initial rocks)."""
    F, R = forcings(), g.Readings()
    std = g.shoot(F, R).start
    Fn, Rn = no_tectonics(F), replace(R, f_C="unit")
    out = [("exact shot", "standard shot", g.run(F, R, std), g.run(Fn, Rn, std)),
           ("identity start", "identity", g.run(F, R, g.IDENTITY_START), g.run(Fn, Rn, g.IDENTITY_START)),
           ("rocks frozen", "Table 1", g.table1_control(F, R), g.table1_control(Fn, Rn))]
    for al, lab in (("R1b", "R1b alpha 21.8"), ("R1c", "R1c alpha 30.0"), ("R1d", "R1d alpha ramp")):
        out.append((f"{lab} (identity start)", "identity",
                    g.run(F, replace(R, alpha=al), g.IDENTITY_START), None))
        out.append((f"{lab} (standard start)", "standard shot", g.run(F, replace(R, alpha=al), std), None))
    shot_n = g.shoot(Fn, Rn)
    out.append(("re-shot for no tectonics", "re-shot", None,
                g.run(Fn, Rn, shot_n.start) if shot_n.ok else None))
    return out


def _f_bg(r: g.Run, ages) -> np.ndarray:
    return np.interp(ages, r.ages[::-1], r.series("F_bg")[::-1])


def fig18_rows(shared_footprint: bool = False) -> tuple[list[dict], list[list], list[dict]]:
    """Score 4: model organic burial F_bg against Fig. 18, and the paired difference.

    F_bg depends on the rock state and the isotopes but not on f_E or the CO2
    law. No parameter is selected with Fig. 18. The paired score (GC-R64)
    compares standard minus no-tectonics burial, each pair of runs sharing its
    initial rocks, with each prediction taken at its own marker's age.
    """
    runs = fig18_runs()
    single, resid, pairs = [], [["trace", "curve", "run", "node_Ma", "age_Ma", "fig18",
                                 "model_F_bg_at_age", "px"]], []
    for source in ("claude", "codex"):
        for clock in ("measured", "nominal"):
            for curve, idx in (("standard", 2), ("no_tectonics", 3)):
                n, a, v, q = fig18_trace(curve, source, clock, shared_footprint)
                for label, start, *rr in runs:
                    r = rr[idx - 2]
                    if r is None or r.failures():
                        continue
                    m = _f_bg(r, a)
                    sel = {"all": np.ones(len(a), bool), "ge350": n >= 350, "lt350": n < 350,
                           "lt140": n < 140}
                    single.append({"trace": source, "clock": clock, "curve": curve, "run": label,
                                   "start": start, "n": len(a)}
                                  | {f"rms_px_{k}" if k != "all" else "rms_px":
                                     rms_px(m[s], v[s], FIG18_PX) for k, s in sel.items() if s.any()}
                                  | {"rms_log": rms_log(m, v), "model_F_bg_570": r.series("F_bg")[0],
                                     "model_F_bg_0": r.series("F_bg")[-1]})
                    if clock == "measured":
                        resid += [[source, curve, label, nn, f"{aa:.3f}", f"{vv:.4f}", f"{mm:.4f}",
                                   f"{(mm - vv) / FIG18_PX:+.2f}"] for nn, aa, vv, mm in zip(n, a, v, m)]
            ns, as_, vs, qs = fig18_trace("standard", source, clock, shared_footprint)
            nt, at, vt, qt = fig18_trace("no_tectonics", source, clock, shared_footprint)
            common = sorted(set(ns) & set(nt))
            i_s = [list(ns).index(c) for c in common]
            i_t = [list(nt).index(c) for c in common]
            fig_d = vs[i_s] - vt[i_t]
            clear = np.array([qs[i] == "clear" and qt[j] == "clear" for i, j in zip(i_s, i_t)])
            for label, start, rs, rt in runs[:3]:
                md = _f_bg(rs, as_[i_s]) - _f_bg(rt, at[i_t])
                for subset, keep in (("all pairs", np.ones(len(common), bool)), ("clear pairs", clear)):
                    if source == "claude" and subset == "clear pairs":
                        continue
                    pairs.append({"trace": source, "clock": clock, "subset": subset, "run": label,
                                  "start": start, "n_pairs": int(keep.sum()),
                                  "rms_px": rms_px(md[keep], fig_d[keep], FIG18_PX)})
            for subset, keep in (("all pairs", np.ones(len(common), bool)), ("clear pairs", clear)):
                if source == "claude" and subset == "clear pairs":
                    continue
                pairs.append({"trace": source, "clock": clock, "subset": subset,
                              "run": "zero response (control)", "start": "-",
                              "n_pairs": int(keep.sum()),
                              "rms_px": rms_px(np.zeros(int(keep.sum())), fig_d[keep], FIG18_PX)})
    return single, resid, pairs


def joint_balance(F_ws0: float = g.F_WS0) -> list[dict]:
    """GC-R67: what Table 3's f_B and Fig. 18's F_bg jointly imply for the rocks.

    Eqs 1 and 11 give F_bg = m C + h G - S f_B with m = k_mc f_G f_C,
    h = k_wg f_A f_D f_R + k_mg f_G and S = F_ws(0) f_A f_D f_R f_E. With
    C + G = 6250 the two printed outputs fix G; Eq. 8 then integrates the
    plotted burial forward. Conditional on Table 1's coefficients and total,
    the standard forcings and linear interpolation between markers.
    """
    R = g.Readings()
    out = []
    for source in ("claude", "codex"):
        F = forcings(source)
        n, a, v, _ = fig18_trace("standard", source, "nominal")
        burial = lambda age: float(np.interp(age, a[::-1], v[::-1]))  # noqa: E731

        def coef(age):
            x = g.factors(age, F, R)
            return (g.K_MC * x.f_G * x.f_C, g.K_WG * x.f_A * x.f_D * x.f_R + g.K_MG * x.f_G,
                    F_ws0 * x.f_A * x.f_D * x.f_R * x.f_E)
        implied = {}
        for age in (570, 520, 0):
            m, h, S = coef(age)
            frozen_need = m * g.C0 + h * g.G0 - S * g.TABLE3[age]
            G = (burial(age) + S * g.TABLE3[age] - 6250 * m) / (h - m)
            implied[age] = G
            out.append({"F_ws0": F_ws0, "forcings": source, "age_Ma": age, "table3_f_B": g.TABLE3[age],
                        "fig18_F_bg": burial(age), "F_bg_needed_with_Table1_rocks": frozen_need,
                        "G_implied": G})
        G = implied[570]
        for age in range(570, 520, -1):
            _, h, _ = coef(age)
            G += burial(age) - h * G
        out.append({"F_ws0": F_ws0, "forcings": source, "age_Ma": 520,
                    "note": "Eq. 8 integrated from G_implied(570) along the plotted burial",
                    "G_integrated": G, "G_gap": implied[520] - G,
                    "max_burial_supply": sum(burial(age) for age in range(570, 520, -1))})
    return out


def _csv(rows: list[dict], path: Path) -> None:
    cols = list(dict.fromkeys(k for r in rows for k in r))

    def fmt(v):
        return f"{v:.6g}" if isinstance(v, (float, np.floating)) else v
    with path.open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        w.writerows([[fmt(r.get(c, "")) for c in cols] for r in rows])


def write_all(out: Path = OUT) -> None:
    rows, runs = run_all()
    _csv(rows, out / "scores.csv")
    _csv(score2_rows(), out / "score2.csv")
    _csv(timing_rows(runs), out / "timing.csv")
    t_lines, f_lines = residual_tables(runs)
    (out / "residuals_table3.csv").write_text("\n".join(t_lines) + "\n", newline="\n")
    (out / "residuals_fig20.csv").write_text("\n".join(f_lines) + "\n", newline="\n")
    s4, resid, pairs = fig18_rows()
    s4f, _, pairsf = fig18_rows(shared_footprint=True)
    _csv(s4 + [r | {"note": "shared-footprint sensitivity"} for r in s4f if r["trace"] == "claude"],
         out / "score4_fig18.csv")
    _csv(pairs + [r | {"note": "shared-footprint sensitivity"} for r in pairsf if r["trace"] == "claude"],
         out / "score4_pairs.csv")
    with (out / "residuals_fig18.csv").open("w", newline="") as fh:
        csv.writer(fh, lineterminator="\n").writerows(resid)
    _csv(joint_balance() + [r | {"note": (r.get("note", "") + "; post hoc: Table 1's earlier "
                                      "Berner-Lasaga-Garrels value").lstrip("; ")}
                            for r in joint_balance(5.9)], out / "joint_balance.csv")
    from . import geocarb1991_checks
    geocarb1991_checks.write_all(out)


if __name__ == "__main__":
    write_all()
