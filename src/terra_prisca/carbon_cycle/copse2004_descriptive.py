"""COPSE CP-R16: descriptive numbers computed after the scores, which the results page cites. They grade nothing.

Codex's review of the exchanged traces (CP-R201 to R210, thread 201) gave these numbers, and both sides reproduced them
before the page cited them. This module computes each one from the sealed traces, so that every number on the page has a
committed command:
* the integrated present B of U1(a) and U1(b) (CP-R201);
* the triangle's offsets from the anchored baselines at 570, 560 and 0 Ma, and the 0-Ma triangle above the circle
  (CP-R201, R208);
* the McArthur ages each reader reads, and the diagnostic's jointly readable nodes (CP-R203);
* in the post hoc test, the RMS with one history or both held at their present values (CP-R207);
* where COPSE's U lies against the raw and the normalised uplift, and the best constant rescaling (CP-R205, R209);
* McArthur et al.'s printed 18-Ma lookup and the four rounded values of their p. 161 (CP-R210).

All of it is post hoc and descriptive. The registered scores are in ``upstream.csv`` and the post hoc test in
``upstream_posthoc.csv``; this table changes neither.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from terra_prisca.carbon_cycle import copse2004_posthoc as ph
from terra_prisca.carbon_cycle import copse2004_upstream as up

OUT = Path("models/carbon_cycle/copse2004_scores/upstream_descriptive.csv")
ITEM = "CP-R16 descriptive"
LOOKUP_18 = (0.7085925, 0.7085985)  # McArthur et al. (2001), p. 162: 0.708598 at 17.98 Ma, 0.708593 at 18.04 Ma, +-half
PRINTED_161 = ((65.0, 0.70783), (55.0, 0.70772), (46.0, 0.70778), (40.0, 0.707730))  # their p. 161, rounded
PRIMARY = "table U minus f_R, U2(b), U1(a)"


def row(quantity: str, case: str, value, unit: str = "", note: str = "") -> dict:
    return up.row(ITEM, quantity, case, value, unit, note)


def anchors(readers: dict, tab: dict) -> list[dict]:
    """CP-R201 and R208: the endpoints, and the triangle against the anchored baselines at the start and the present."""
    rows = [row("equilibrium at f = 1, the printed constants", "U1(a)", float(up.equilibrium(1.0)), "ratio", "CP-R201")]
    for k, i in readers.items():
        for rd, label in (("a", "the printed constants unanchored"), ("b", "equilibrium at f = 1 set to 0.70907")):
            b0 = float(up.b_curve(i, "b", rd, up.BURKE_MODERN, tab)[0](0.0)[0])
            rows.append(row("integrated B(0), U2(b)", f"{k}: U1({rd}), {label}", b0, "ratio", "CP-R201"))
        tri, sw = i["tri"], i["sw"]
        for age in (570.0, 560.0, 0.0):
            t = float(tri.at(age)[0])
            for rd in "bcd":
                b = float(up.b_curve(i, "b", rd, up.BURKE_MODERN, tab)[0](age)[0])
                rows.append(row(f"triangle minus anchored B at {age:g} Ma", f"{k}: U2(b), U1({rd})", t - b, "ratio",
                                "CP-R208; 570 and 560 Ma lie in the start window and 0 Ma is excluded, so none is graded"))
        at0 = tri.age == 0.0
        rows.append(row("0-Ma triangle above the 0-Ma circle", k,
                        abs(float(np.mean(tri.y[at0])) - float(np.mean(sw.y[sw.age == 0.0]))), "px",
                        f"CP-R201; ordinate allowance {float(np.max(tri.allow[at0])):g} px on each marker"))
    return rows


def coverage(readers: dict, tab: dict, burke: dict) -> list[dict]:
    """CP-R203: McArthur's centre as each reader reads it, and the registered diagnostic's readable nodes."""
    t = up.whole(1, 509)
    reads = {k: np.isfinite(i["mc"].at(t)) for k, i in readers.items()}
    rows = [row("McArthur's centre: whole Ma read", k, int(r.sum()), "", "of 509; CP-R203") for k, r in reads.items()]
    rows.append(row("McArthur's centre: whole Ma both readers read", "both",
                    int(np.logical_and.reduce(list(reads.values())).sum()), "", "of 509; CP-R203"))
    for c in up.q4(tab, burke, [], None, True):
        if c.role == "diagnostic":
            rn = up.run(c, readers)
            both = np.logical_and.reduce([np.isfinite(r) for r in rn["base"].values()])
            used = up.summarise(rn)["used"]
            rows += [row("nodes both readers read, before movements", c.case, int(both.sum()), "",
                         f"{up.span(c.ages[both])}; CP-R203"),
                     row("nodes graded, after movements", c.case, int(used.sum()), "",
                         f"{up.span(c.ages[used])}; CP-R203")]
    return rows


def primaries(readers: dict, tab: dict, burke: dict) -> dict:
    """The post hoc primary's graded ages in each period, on which every descriptive comparison below is made."""
    comps = {(c.question, c.period, c.case): c for c in ph.q4(tab, burke)}
    out = {}
    for per in ("McArthur period", "Burke period"):
        raw, norm = comps[(ph.RAW, per, PRIMARY)], comps[(ph.NORM, per, PRIMARY)]
        used = up.summarise(up.run(raw, readers))["used"] & up.summarise(up.run(norm, readers))["used"]
        out[per] = raw.ages[used]
    return out


def held(readers: dict, tab: dict, graded: dict) -> list[dict]:
    """CP-R207: the raw uplift's RMS with B, the seawater record or both held at their present values."""
    U = up.table_fn(tab, "U")
    rows = []
    for per, t in graded.items():
        for k, i in readers.items():
            B, b0, m = ph.baseline(i, "b", tab)(t), ph.b_today(i, "b", tab), up.m_curve(i, t)
            for name, r in (("both histories", U(t) - up.uplift(B, m)),
                            ("seawater held at 0.709175", U(t) - up.uplift(B, ph.M0)),
                            ("both held at their present values", U(t) - up.uplift(b0, ph.M0)),
                            ("B held at its own B(0)", U(t) - up.uplift(b0, m))):
                rows.append(row(f"raw uplift RMS, {name}", f"{per}: {k}", up.rms(r), "",
                                f"mean removed {up.rms(r - r.mean()):.4g}; on the primary's {t.size} graded ages, "
                                "no movement; CP-R207"))
    return rows


def bracketing(readers: dict, tab: dict, graded: dict) -> list[dict]:
    """CP-R205, R209: where COPSE's U lies against the raw and the normalised uplift, and the best constant scale."""
    U = up.table_fn(tab, "U")
    rows = []
    for per, t in graded.items():
        for k, i in readers.items():
            u, v, p0 = U(t), up.uplift(ph.baseline(i, "b", tab)(t), up.m_curve(i, t)), ph.present(i, "b", tab)
            lo, hi = np.minimum(v, v / p0), np.maximum(v, v / p0)
            where = np.where(u < lo, "below both", np.where(u > hi, "above both", "between"))
            for place in ("below both", "between", "above both"):
                sel = where == place
                rows.append(row(f"COPSE's U {place} the raw and the normalised uplift", f"{per}: {k}",
                                int(sel.sum()), "", f"{up.span(t[sel])}; of {t.size} graded ages; CP-R205, R209"))
            g = float(np.sum(u * v) / np.sum(v * v))
            rows.append(row("best constant scale of the raw uplift", f"{per}: {k}", g, "",
                            f"RMS {up.rms(u - g * v):.5g}; implied U(0) {g * p0:.4f}; fitted to the same ages after "
                            "scoring, an optimistic bound; CP-R209"))
    return rows


def lookup(readers: dict, tab: dict) -> list[dict]:
    """CP-R210: McArthur et al.'s printed lookup at 18 Ma and their p. 161 values, apart from the traces."""
    U = up.table_fn(tab, "U")
    rows = [row("COPSE's U at 18 Ma", "the forcing table", float(U(np.array([18.0]))[0]), "", "CP-R210")]
    ages, ratios = np.array([a for a, _ in PRINTED_161]), np.array([r for _, r in PRINTED_161])
    for k, i in readers.items():
        p0 = ph.present(i, "b", tab)
        raw = [float(up.uplift(ph.baseline(i, "b", tab)(18.0)[0], s)) for s in LOOKUP_18]
        moved = []
        for mode in up.MODES:
            j = i | {"fG": i["fG"].moved(mode)}
            b, pj = float(ph.baseline(j, "b", tab)(18.0)[0]), ph.present(j, "b", tab)
            moved += [(float(up.uplift(b, s)), float(up.uplift(b, s)) / pj) for s in LOOKUP_18]
        note = "McArthur et al.'s ratio at 18 Ma, 0.7085925-0.7085985 (p. 162); CP-R210"
        v = up.uplift(ph.baseline(i, "b", tab)(ages), ratios)
        rows += [row("raw uplift at 18 Ma, lowest", k, min(raw), "", note),
                 row("raw uplift at 18 Ma, highest", k, max(raw), "", note),
                 row("normalised uplift at 18 Ma, lowest", k, min(raw) / p0, "", note),
                 row("normalised uplift at 18 Ma, highest", k, max(raw) / p0, "", note),
                 row("raw uplift at 18 Ma, highest under any f_G movement", k, max(r for r, _ in moved), "", note),
                 row("normalised uplift at 18 Ma, lowest under any f_G movement", k, min(n for _, n in moved), "",
                     note),
                 row("RMS at p. 161's four values, raw", k, up.rms(U(ages) - v), "", "65, 55, 46 and 40 Ma; CP-R210"),
                 row("RMS at p. 161's four values, normalised", k, up.rms(U(ages) - v / p0), "",
                     "65, 55, 46 and 40 Ma; CP-R210")]
    return rows


def descriptive(files: dict, tab: dict | None = None) -> list[dict]:
    """Every descriptive row from both readers' files."""
    if tab is None:
        from terra_prisca.carbon_cycle import copse2004 as m
        tab = m.forcing_table()
    readers = {k: up.inputs(up.load(files[k])[0])[0] for k in up.READERS}
    burke = up.burke_support(readers)
    graded = primaries(readers, tab, burke)
    return (anchors(readers, tab) + coverage(readers, tab, burke) + held(readers, tab, graded)
            + bracketing(readers, tab, graded) + lookup(readers, tab))


def main(argv: list[str]) -> int:
    if argv:
        print("usage: python -m terra_prisca.carbon_cycle.copse2004_descriptive", file=sys.stderr)
        return 2
    print("wrote", up.write(descriptive(up.sealed_files(up.TRACE_DIR, up.SEALS)), OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
