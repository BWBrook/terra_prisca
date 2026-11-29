"""GEOCARB I fidelity runs: digitised forcings, labelled readings and the three scores.

Score 1 compares model f_B with Table 3 at its 58 ages; score 2 compares
Table 3, converted through Table 2, with Fig. 20; score 3 compares model RCO2
with Fig. 20. Each is the RMS of the natural-log ratio over a fixed age set.
An inadmissible or non-finite run is a failed row, never a partial score.
The protocol is on board thread 199 (messages 3904, 3907 and 3924).
"""

from __future__ import annotations

import csv
import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from . import geocarb1991 as g

TRACES = Path("models/carbon_cycle/digitised")
FIGURE_OF = {"delta_o": "fig2_delta_o", "f_A": "fig3_f_A", "f_D": "fig3_f_D", "f_G": "fig4_f_G"}


def read_trace(name: str, source: str = "claude") -> list[dict]:
    path = TRACES / (name + ".csv" if source == "claude" else f"codex_{name}.csv")
    return list(csv.DictReader(path.open()))


def _per_px(name: str) -> float:
    cal = json.loads((TRACES / "calibration.json").read_text())
    return cal[name.split("_")[0]]["axes"]["value_per_px"]


def series(name: str, source: str = "claude", ages: str = "traced", pin: float | None = 1.0,
           shift_px: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """(ages ascending, values) for one trace, with the declared options (R8)."""
    rows = read_trace(name, source)
    a = np.array([float(r["age_Ma"] if ages == "traced" else r["node_Ma"]) for r in rows])
    v = np.array([float(r["value"]) for r in rows]) + shift_px * _per_px(name)
    order = np.argsort(a)
    a, v = a[order], v[order]
    if pin is not None:
        a[0], v[0] = 0.0, pin
    return a, v


def forcings(source: str = "claude", ages: str = "traced", pin: bool = True,
             shift_px: float = 0.0) -> g.Forcings:
    """Piecewise-linear forcings through the markers, held constant beyond them."""
    tab = {k: series(n, source, ages, 1.0 if pin else None, shift_px) for k, n in FIGURE_OF.items()}

    def f(k):
        xa, ya = tab[k]
        return lambda age: float(np.interp(age, xa, ya))
    return g.Forcings(f_A=f("f_A"), f_D=f("f_D"), f_G=f("f_G"), delta_o=f("delta_o"))


def figure20(ages: str = "traced") -> tuple[np.ndarray, np.ndarray]:
    a, v = series("fig20_rco2", pin=None, ages=ages)
    return a, v


def rms_log(model: np.ndarray, target: np.ndarray) -> float:
    with np.errstate(all="ignore"):
        r = np.log(model / target)
    return float(np.sqrt(np.mean(r ** 2))) if np.all(np.isfinite(r)) else float("nan")


def score_row(label: str, start_label: str, r: g.Run | None, extra: dict | None = None,
              fig_ages: str = "traced") -> dict:
    row = {"reading": label, "start": start_label}
    if r is None:
        return row | (extra or {}) | {"status": "failed"}
    fails = r.failures()
    res = r.residuals()
    row |= {"status": "ok" if not fails else "failed",
            "failures": "; ".join(f"{k} at {len(v)} ages ({v.max():g}-{v.min():g} Ma)"
                                  for k, v in fails.items()),
            "eq1_max": res["eq1"], "eq2_max": res["eq2"], "eq11_max": res["eq11"]}
    ages = r.ages
    idx = {int(round(a * 1000)): i for i, a in enumerate(ages)}
    fb = r.series("f_B")
    t_ages = np.array(sorted(g.TABLE3))
    t3 = np.array([fb[idx[a * 1000]] for a in t_ages])
    tv = np.array([g.TABLE3[a] for a in t_ages])
    old_ = t_ages >= 350
    fa, fv = figure20(fig_ages)
    model_rco2 = np.interp(fa, ages[::-1], r.rco2[::-1])
    if not fails:
        row |= {"score1_fB_vs_table3": rms_log(t3, tv),
                "score1_paleozoic_ge350": rms_log(t3[old_], tv[old_]),
                "score1_post350": rms_log(t3[~old_], tv[~old_]),
                "score3_rco2_vs_fig20": rms_log(model_rco2, fv),
                "f_B_0": fb[-1], "rco2_0": r.rco2[-1], "f_B_570": fb[0],
                "C_570": r.states[0].C, "dC_570": r.states[0].dC,
                "C_end": r.states[-1].C, "dC_end": r.states[-1].dC}
    return row | (extra or {})


def run_all() -> list[dict]:
    F = forcings()
    R = g.Readings()
    shot = g.shoot(F, R)
    rows = []
    if not shot.ok:
        rows.append(score_row("primary", "standard", None,
                              {"failures": f"standard shot failed: {shot.failures}"}))
        return rows
    std = shot.start
    rows.append(score_row("primary", "standard", g.run(F, R, std),
                          {"shot_roots": shot.roots, "shot_miss_C": shot.miss[0],
                           "shot_miss_dC": shot.miss[1]}))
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
        rows.append(score_row(label, "standard", g.run(F, rd, std)))
        if label.startswith(("R1", "R4", "R7")):
            s = g.shoot(F, rd)
            extra = {"shot_roots": s.roots, "shot_miss_C": s.miss[0], "shot_miss_dC": s.miss[1]}
            if s.ok:
                rows.append(score_row(label, "re-shot", g.run(F, rd, s.start), extra))
            else:
                rows.append(score_row(label, "re-shot", None, extra | {
                    "failures": "; ".join(f"{k} at {len(v)} ages" for k, v in s.failures.items())}))
    ident = g.run(F, R, g.IDENTITY_START)
    rows.append(score_row("R2b identity start", "identity", ident))
    for label, F2, fig_ages in (
            ("R8b +1 px", forcings(shift_px=1.0), "traced"),
            ("R8b -1 px", forcings(shift_px=-1.0), "traced"),
            ("R8c second trace (Codex)", forcings(source="codex"), "traced"),
            ("R8d traced present day", forcings(pin=False), "traced"),
            ("R8e node ages (post hoc)", forcings(ages="nodes"), "nodes")):
        s = g.shoot(F2, R)
        if s.ok:
            rows.append(score_row(label, "re-shot", g.run(F2, R, s.start), fig_ages=fig_ages))
        else:
            rows.append(score_row(label, "re-shot", None, {"failures": str(list(s.failures))}))
    rows.append(score_row("control: Table 1 rocks fixed", "Table 1", g.table1_control(F, R)))
    tv = np.array([g.TABLE3[a] for a in sorted(g.TABLE3)])
    rows.append({"reading": "null: constant f_B at Table 3 mean", "start": "-", "status": "ok",
                 "score1_fB_vs_table3": rms_log(np.full_like(tv, tv.mean()), tv)})
    ratio = np.array([g.forcing_ratio(a, F, R) for a in sorted(g.TABLE3)])
    k = np.exp(np.mean(np.log(tv / ratio)))
    rows.append({"reading": "comparator: forcing ratio, best scale", "start": "-", "status": "ok",
                 "score1_fB_vs_table3": rms_log(k * ratio, tv), "scale": k})
    return rows


COLUMNS = ["reading", "start", "status", "score1_fB_vs_table3", "score1_paleozoic_ge350",
           "score1_post350", "score3_rco2_vs_fig20", "f_B_0", "rco2_0", "f_B_570", "C_570",
           "dC_570", "C_end", "dC_end", "eq1_max", "eq2_max", "eq11_max", "shot_roots",
           "shot_miss_C", "shot_miss_dC", "scale", "failures"]


def write(rows: list[dict], path: str | Path = "models/carbon_cycle/fidelity/scores.csv") -> None:
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return f"{v:.6g}"
        return str(v).replace(",", ";")
    lines = [",".join(COLUMNS)] + [",".join(fmt(r.get(c, "")) for c in COLUMNS) for r in rows]
    Path(path).write_text("\n".join(lines) + "\n", newline="\n")


if __name__ == "__main__":
    write(run_all())
