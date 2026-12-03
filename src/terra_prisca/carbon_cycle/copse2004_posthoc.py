"""COPSE CP-R16, post hoc: tests run after the reveal of 2 December 2026, reported apart from the registered scores.

The registered rules and results (``copse2004_upstream`` and ``copse2004_scores/upstream.csv``) stand as written. There
Q3 failed: the three baselines anchored to the measured present ratio miss Berner's Fig. 2 triangles, while the printed
constants unanchored, U1(a), are consistent with them. So Q4's test of COPSE's uplift forcing U did not run. Codex's
ruling CP-R204 (thread 201, message 4334) cleared one post hoc test of U with that baseline. Every case here was posted
before it was run, and its results go in their own table, OUT. All of them are post hoc: the baseline was chosen
against the triangles after the reveal, and seven of COPSE's U values had been seen through the registered diagnostic.

* The primary: B under U2(b), Fig. 3's f_G from 570 Ma starting in equilibrium, with U1(a), the printed constants,
  integrated and unshifted. (A uniform shift to put B(0) at 0.709175 would be U1(c).) Raw uplift from eq. 16 with
  L = 2 against the native measured records: McArthur's centre for 509-1 Ma, Burke's line from 510 Ma. It uses the
  registered periods, grids, gaps, pixel movements and floor, and excludes 0 Ma.
* Its controls, judged on the paired ages as registered. U = 1 and B held at McArthur's 0.709175 decide the verdict, as
  in the registered rule. B held at each reader's own U1(a) B(0) keeps the same level without B's variation through
  time; whether it departs is reported beside the verdict.
* The normalised sensitivity (Bergman et al. 2004, p. 401, normalise the forcing to its present value): every uplift
  curve divided by its raw value at 0 Ma, eq. 16 with B(0) and 0.709175, from each reader's own baseline under each
  movement. U = 1 and B held at 0.709175 give 1 at 0 Ma, so they are unchanged.
* Beside: U2(a), conditional on COPSE's own D and its shorter history; and, raw, B as the instantaneous equilibrium at
  each age, which tests whether eq. 14's finite response time is needed (CP-R202).
* Q3, beside: the triangles against that instantaneous equilibrium, the control Codex ran after the reveal (CP-R202),
  and each anchor's RMS with its mean residual removed.

The present: B(0) and the raw uplift at 0 Ma, against COPSE's printed U(0) = 1.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from terra_prisca.carbon_cycle import copse2004_upstream as up

OUT = Path("models/carbon_cycle/copse2004_scores/upstream_posthoc.csv")
M0 = up.MCARTHUR_MODERN
RAW, NORM, Q3 = "Q4 post hoc, raw", "Q4 post hoc, normalised to the present", "Q3 post hoc"


def baseline(i: dict, u2: str, tab: dict):
    """U1(a)'s B under U2(u2): the printed constants integrated from the start in equilibrium, unshifted."""
    return up.b_curve(i, u2, "a", M0, tab)[0]


def b_today(i: dict, u2: str, tab: dict) -> float:
    """B(0) from the reader's own U1(a) baseline, which every movement of f_G carries."""
    return float(baseline(i, u2, tab)(0.0)[0])


def present(i: dict, u2: str, tab: dict) -> float:
    """The raw uplift at 0 Ma: eq. 16 with B(0) and McArthur's printed 0.709175."""
    return float(up.uplift(b_today(i, u2, tab), M0))


def instantaneous(i: dict, t) -> np.ndarray:
    """B as eq. 14's equilibrium with the printed constants at each age's f_G: no memory of past forcing (CP-R202)."""
    return up.equilibrium(i["fG"].at(t))


def q4(tab: dict, burke: dict) -> list[up.Comp]:
    """CP-R204: each U2's candidate and controls in both periods, raw and normalised, and the instantaneous beside."""
    U = up.table_fn(tab, "U")
    comps = []
    for u2 in ("b", "a"):
        uses = ("mc", "bk", "fG") if u2 == "b" else ("mc", "bk")
        tag = "" if u2 == "b" else ", conditional on COPSE's D"
        for per, t in up.q4_periods(burke, u2).items():
            for item in (RAW, NORM):
                grp = f"{item} {per} U2({u2})"

                def scale(i, item=item, u2=u2):
                    return present(i, u2, tab) if item == NORM else 1.0

                comps += [
                    up.Comp(item, per, f"table U minus f_R, U2({u2}), U1(a){tag}", uses, t,
                            lambda i, t=t, u2=u2, s=scale: U(t) - up.uplift(baseline(i, u2, tab)(t), up.m_curve(i, t))
                            / s(i), up.TABLE_RMS, "primary", grp),
                    up.Comp(item, per, f"control U2({u2}): U = 1", (), t, lambda i, t=t: U(t) - 1.0, up.TABLE_RMS,
                            "control", grp),
                    up.Comp(item, per, f"control U2({u2}): B held at 0.709175", ("mc", "bk"), t,
                            lambda i, t=t: U(t) - up.uplift(M0, up.m_curve(i, t)), up.TABLE_RMS, "control", grp),
                    up.Comp(item, per, f"control U2({u2}): B held at its own U1(a) B(0)", uses, t,
                            lambda i, t=t, u2=u2, s=scale: U(t) - up.uplift(b_today(i, u2, tab), up.m_curve(i, t))
                            / s(i), up.TABLE_RMS, "level", grp)]
            if u2 == "b":
                comps.append(up.Comp(RAW, per, "beside: B as the instantaneous equilibrium at each age (CP-R202), "
                                     "U2(b)", uses, t, lambda i, t=t: U(t) - up.uplift(instantaneous(i, t),
                                                                                         up.m_curve(i, t)),
                                     up.TABLE_RMS, "beside"))
    return comps


def q3(tab: dict) -> list[up.Comp]:
    n = up.Q3_NODES
    return [up.Comp(Q3, "550-10 Ma", "beside: triangles minus B as the instantaneous equilibrium, U2(b), the printed "
                    "constants (CP-R202)", ("fG", "tri"), n, lambda i: i["tri"].at(n) - instantaneous(i, n),
                    role="beside")]


def verdict_rows(comps: list[up.Comp], runs: dict, fulls: dict) -> list[dict]:
    """The registered verdict rule on each group: consistent if the candidate is consistent and both registered
    controls depart on the ages each pair grades; departs or unscorable as the candidate is; otherwise unresolved. The
    constant-B control is reported beside it."""
    groups: dict = {}
    for c in comps:
        if c.group:
            groups.setdefault(c.group, []).append(c)
    rows = []
    for members in groups.values():
        p = next(c for c in members if c.role == "primary")
        oks, level = [], None
        for c in members:
            if c.role in ("control", "level"):
                d = up.discriminate(runs[p.key], runs[c.key], fulls[p.key], fulls[c.key])
                rows += up.disc_rows(p.question, f"{p.period}: {p.case} | {c.case}", d)
                if c.role == "control":
                    oks.append(d["ok"])
                else:
                    level = d
        g = fulls[p.key]["grade"]
        v = up.period_verdict([p.case] if g == "consistent" and all(oks) else [], [g])
        u2 = p.case.split(", ")[1]
        rows.append(row := up.row(p.question, "verdict", f"{p.period}, {u2}",
                                  v + (" (control-limited)" if g == "consistent" and not all(oks) else "")))
        held = ("no age that both grade" if not level["ages"].size else
                f"{level['control']['grade']} on the {level['ages'].size} ages both grade, where the candidate is "
                f"{level['primary']['grade']}")
        rows.append(up.row(p.question, "B held at its own B(0), beside the verdict", row["case"], held))
    return rows


def present_rows(readers: dict, tab: dict) -> list[dict]:
    rows = []
    for k, i in readers.items():
        for u2 in ("b", "a"):
            case = f"{k}: U2({u2}), U1(a)"
            rows += [up.row("Q4 post hoc, the present", "B(0)", case, b_today(i, u2, tab), "ratio"),
                     up.row("Q4 post hoc, the present", "raw uplift at 0 Ma, eq. 16 with B(0) and 0.709175", case,
                            present(i, u2, tab), "", "COPSE prints U(0) = 1; the normalised sensitivity divides by "
                                                     "this value; 0 Ma is not graded")]
    return rows


def level_rows(readers: dict, tab: dict) -> list[dict]:
    """Q3's anchors and the instantaneous control with each reader's mean residual removed: their shape alone."""
    comps = [c for c in up.q3(tab) if c.role in ("candidate", "reference")] + q3(tab)
    rows = []
    for c in comps:
        rn = up.run(c, readers)
        used = up.summarise(rn)["used"]
        for k, r in rn["base"].items():
            x = r[used]
            rows.append(up.row(Q3, f"RMS with the mean residual removed, {k}", f"{c.period}: {c.case}",
                               up.rms(x - x.mean()) if x.size else float("nan"), "",
                               f"mean {x.mean():.6g} on {x.size} nodes; descriptive" if x.size else "no graded node"))
    return rows


def posthoc(files: dict, tab: dict | None = None) -> list[dict]:
    """Every post hoc row from both readers' files."""
    if tab is None:
        from terra_prisca.carbon_cycle import copse2004 as m
        tab = m.forcing_table()
    readers = {k: up.inputs(up.load(files[k])[0])[0] for k in up.READERS}
    burke = up.burke_support(readers)
    comps = q3(tab) + q4(tab, burke)
    runs = {c.key: up.run(c, readers) for c in comps}
    fulls = {key: up.summarise(r) for key, r in runs.items()}
    rows = present_rows(readers, tab) + level_rows(readers, tab)
    for c in comps:
        rows += up.ev_rows(fulls[c.key])
    return rows + verdict_rows(comps, runs, fulls)


def main(argv: list[str]) -> int:
    if argv:
        print("usage: python -m terra_prisca.carbon_cycle.copse2004_posthoc", file=sys.stderr)
        return 2
    print("wrote", up.write(posthoc(up.sealed_files(up.TRACE_DIR, up.SEALS)), OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
