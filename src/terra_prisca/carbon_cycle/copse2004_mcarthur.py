"""COPSE CP-R16, post hoc: the uplift test with McArthur et al.'s own look-up table in place of the traced centre.

Codex's ruling CP-R211 (thread 201, message 4346) asked for the V3:10/99 age-to-ratio table behind McArthur, Howarth
and Bailey (2001), whose paper directs readers to its author for it. If it came, its version and the published lookup
examples were to be checked first, then the fixed constructions scored separately on the same 137 ages and on every
available age from 1 to 509 Ma. Barry asked McArthur for it on 2 December 2026; the author supplied it, and Barry passed
it on on 3 December. The workbook is copyright R.J. Howarth and J.M. McArthur and is not redistributed: it stays at TABLE
(gitignored) as received, pinned by TABLE_SHA256, and only the checks and scores below are committed.

``check`` runs before any residual and stops the run unless the workbook is the one the paper describes: its version
label, the eight ratio-to-age lookups of p. 162 (the Miocene sheet's mean age for each printed ratio) and the
Barremian maximum of p. 163, 0.707476 +- 0.000011 (the largest ratio between 120 and 130 Ma and its 95% half-width).
``check_rows`` also reports, deciding nothing, the four Paleogene values that p. 161 prints in the text, and each
reader's sealed trace of McArthur's centre against the table at every whole Ma the reader reads, by panel, and over
230-241 Ma, where only the appended rows give a ratio (added after the run, at Claude's advisor's request).

``scores`` applies CP-R204's constructions, unchanged in ``copse2004_posthoc.q4``: raw and normalised to the present,
the U2(b) primary with its controls and the level comparison, and the U2(a) and instantaneous besides, in McArthur's
period. Only McArthur's centre changes. The table's mean column, at its own row for each whole Ma (rows are 0.05 Myr
apart, 0.01 Myr below 0.5 Ma), stands in for both readers' trace, with no movement and nothing to swap. P therefore
comes from what stays traced (Fig. 3's f_G, through B), the readers' split and U's three-decimal rounding. The table's
means are fixed tabulated inputs whose numerical resolution is negligible at the scoring scale, so they add no rounding
term (CP-R215): most are single-precision values, about 6e-8 apart near 0.708, and half that spacing moves U by at most
7.2e-6, against U's own rounding floor of 2.9e-4. The table's 95% band stays out, as McArthur's band never entered the
registered floor. Grades, the controls on paired ages and the verdict rule are the
registered ones. Two sets of ages are scored separately:
* the 137 ages the post hoc primary graded with the traces, raw and normalised both, recomputed from the sealed traces;
* every whole Ma from 1 to 509 at which the table gives a ratio.
The main block leaves 230-241.95 Ma blank ("Data too sparse to be of use"), and the paper calls the fit around
230-245 Ma unreliable (p. 161). An appended block, which the workbook labels a dubious fit for 230-248 Ma, removed from
the compilation, fills those rows, and Fig. 1 draws it. The two sets use the main block; both are repeated with the
appended rows as a labelled beside.

Descriptive, beside the grades: the ratio COPSE's U implies through eq. 16 minus the table, the measure of CP-R211, on
each set; and the raw and normalised uplift at 18 Ma from the table's own ratio there (CP-R210).

All of it extends the exploratory post hoc test, with its own table OUT. The registered scores (``upstream.csv``) and
the post hoc table (``upstream_posthoc.csv``) are unchanged.
"""

from __future__ import annotations

import hashlib
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import xlrd

from terra_prisca.carbon_cycle import copse2004_descriptive as cd
from terra_prisca.carbon_cycle import copse2004_posthoc as ph
from terra_prisca.carbon_cycle import copse2004_upstream as up

TABLE = Path("local/sources/copse/upstream/mcarthur2001_lookup_v3_10-99.xls")
TABLE_SHA256 = "80fae8e0ec9032588bc5cc91868c46525600099d350ca0eb6e23c68113b199dd"  # "Look V3 10 99.xls" as supplied
OUT = Path("models/carbon_cycle/copse2004_scores/upstream_mcarthur_table.csv")
ITEM = "CP-R211 McArthur's table"
VERSION = "Version 3:10 / 99"
SHEET, FIRST, APPENDED, BLOCKS = "Age to Ratio", 10, 1014, 11  # 50-Myr blocks; the appended rows sit below block 4's
LOOKUPS_162 = ((0.708805, 13.59), (0.708722, 16.44), (0.708598, 17.98), (0.708542, 18.68), (0.708700, 16.79),
               (0.708593, 18.04), (0.708760, 15.64), (0.708626, 17.66))  # McArthur et al. (2001), p. 162
BARREMIAN_163 = (0.707476, 0.000011)  # p. 163: the Barremian maximum and its uncertainty "from V3:10/99"
PALEOGENE_161 = ((65.0, 0.70783, 5), (55.0, 0.70772, 5), (46.0, 0.70778, 5), (40.0, 0.707730, 6))  # p. 161, printed
PERIOD = "McArthur period"


@dataclass(frozen=True)
class Workbook:
    """The parts of the workbook the checks and scores read. Ages are keyed in hundredths of a Myr."""

    version: str
    main: dict
    lower: dict
    upper: dict
    appended: dict
    miocene: dict  # ratio in units of 1e-6 -> the Miocene sheet's mean age


def _block(sh, k: int, rows: range) -> tuple[dict, dict, dict]:
    """One 50-Myr block's mean, lower and upper columns at the rows whose four cells are all numbers."""
    c, mean, lower, upper = 1 + 6 * k, {}, {}, {}
    for r in rows:
        cells = [sh.cell(r, c + j) for j in (0, 2, 3, 4)]
        if not all(x.ctype == xlrd.XL_CELL_NUMBER for x in cells):
            continue
        age = cells[0].value
        key = round(age * 100.0)
        if abs(age * 100.0 - key) > 1e-6 or key in mean:
            raise ValueError(f"{SHEET!r}: row {r} gives {age!r} Ma, off the 0.01-Myr grid or repeated")
        lower[key], mean[key], upper[key] = (x.value for x in cells[1:])
    return mean, lower, upper


def read(path: Path = TABLE) -> Workbook:
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != TABLE_SHA256:
        raise ValueError(f"{path} is not the workbook its authors supplied (SHA-256 {TABLE_SHA256})")
    book = xlrd.open_workbook(file_contents=data, on_demand=True)
    guide = book.sheet_by_name("Guide")
    labels = [" ".join(str(v).split()) for r in range(guide.nrows) for v in guide.row_values(r)
              if "LOOK-UP TABLE" in str(v)]
    sh = book.sheet_by_name(SHEET)
    main, lower, upper = {}, {}, {}
    for k in range(BLOCKS):
        m, lo, hi = _block(sh, k, range(FIRST, APPENDED if k == 4 else sh.nrows))
        if set(m) & set(main):
            raise ValueError(f"{SHEET!r}: block {k} repeats an age")
        main |= m
        lower |= lo
        upper |= hi
    appended = _block(sh, 4, range(APPENDED, sh.nrows))[0]
    mio = book.sheet_by_name("Miocene")
    miocene = {round(mio.cell_value(r, 1) * 1e6): mio.cell_value(r, 6) for r in range(mio.nrows)
               if mio.cell_type(r, 1) == xlrd.XL_CELL_NUMBER and mio.cell_type(r, 6) == xlrd.XL_CELL_NUMBER}
    return Workbook(labels[0] if labels else "", main, lower, upper, appended, miocene)


@dataclass(frozen=True)
class Centre:
    """McArthur's centre from the table, standing in for a reader's trace: the mean at the table's own row for each
    age, unsupported between rows and where the table is blank. No movement changes it (CP-R211)."""

    rows: dict

    def at(self, t) -> np.ndarray:
        t = np.atleast_1d(np.asarray(t, float))
        key = np.round(t * 100.0)
        on = np.abs(t * 100.0 - key) < 1e-6
        return np.array([self.rows.get(int(j), np.nan) if o else np.nan for j, o in zip(key, on, strict=True)])

    def moved(self, mode: str) -> Centre:
        if mode not in up.MODES:
            raise ValueError(f"no movement {mode!r}")
        return self


def barremian(wb: Workbook) -> tuple[float, float, float]:
    """The largest ratio between 120 and 130 Ma, its age and its 95% half-width."""
    key = max((k for k in wb.main if 12000 <= k <= 13000), key=wb.main.get)
    return wb.main[key], key / 100.0, (wb.upper[key] - wb.lower[key]) / 2.0


def check(wb: Workbook) -> None:
    """Stop unless the workbook is McArthur et al.'s V3:10/99 table as their paper prints it (CP-R211)."""
    problems = [] if VERSION in wb.version else [f"version label {wb.version!r}"]
    for ratio, age in LOOKUPS_162:
        got = wb.miocene.get(round(ratio * 1e6))
        if got is None or round(got, 2) != age:
            problems.append(f"{ratio:.6f} gives {got!r} Ma, printed {age:.2f}")
    top, age, half = barremian(wb)
    if not (round(top, 6) == BARREMIAN_163[0] and round(half, 6) == BARREMIAN_163[1] and 120.0 < age < 130.0):
        problems.append(f"Barremian maximum {top:.7f} +- {half:.7f} at {age:g} Ma")
    if problems:
        raise ValueError("the workbook does not match McArthur et al. (2001): " + "; ".join(problems))


def check_rows(wb: Workbook, readers: dict, graded: np.ndarray) -> list[dict]:
    """The checks, and the Paleogene values and the traces against the table, reported."""
    rows = [up.row(ITEM, "version label", "the Guide sheet", wb.version, "", f"the paper cites {VERSION!r}")]
    for ratio, age in LOOKUPS_162:
        rows.append(up.row(ITEM, f"mean age for {ratio:.6f}", "the Miocene sheet", wb.miocene[round(ratio * 1e6)],
                           "Ma", f"p. 162 prints {age:.2f}"))
    top, age, half = barremian(wb)
    rows += [up.row(ITEM, "largest ratio 120-130 Ma", "the main block", top, "ratio",
                    f"at {age:g} Ma; p. 163 prints the Barremian maximum as 0.707476"),
             up.row(ITEM, "its 95% half-width", "the main block", half, "ratio", "p. 163 prints 0.000011")]
    for a, printed, dec in PALEOGENE_161:
        v = wb.main[round(a * 100.0)]
        rows.append(up.row(ITEM, f"ratio at {a:g} Ma", "the main block", v, "ratio",
                           f"p. 161 prints {printed:.{dec}f}; the table rounds to {round(v, dec):.{dec}f}"))
    t = up.whole(1, 509)
    drawn = Centre(wb.main | wb.appended).at(t)
    for k, i in readers.items():
        d = i["mc"].at(t) - drawn
        read_ = np.isfinite(d)
        sets = [("every whole Ma the reader reads", read_), ("the 137 graded ages", read_ & np.isin(t, graded))]
        sets += [(f"panel {p}, {max(a0, 1)}-{a1} Ma", read_ & (t >= a0) & (t <= a1))
                 for p, (a0, a1) in up.MCARTHUR_PANELS.items()]
        sets.append(("230-241 Ma, where only the appended rows give a ratio", read_ & (t >= 230) & (t <= 241)))
        for name, s in sets:
            if s.any():
                rows.append(up.row(ITEM, f"trace minus table, mean, {name}", k, float(np.mean(d[s])), "ratio",
                                   f"RMS {up.rms(d[s]):.3g} on {int(s.sum())} ages; against the rows Fig. 1 draws, "
                                   "the appended ones included; descriptive"))
    return rows


def relabel(c: up.Comp, label: str) -> up.Comp:
    return replace(c, question=c.question.replace("Q4 post hoc", "Q4 post hoc, McArthur's table"),
                   period=f"{c.period}, {label}", group=f"{c.group}, {label}" if c.group else "")


def scored(readers: dict, tab: dict, burke: dict, keep: np.ndarray | None, label: str,
           period: str = PERIOD) -> list[dict]:
    """CP-R204's comparisons in one period, each on the ages in ``keep`` (a mask on the period's ages; all by default),
    and the registered verdict on each group. Without a label they are the post hoc table's own comparisons."""
    comps = [relabel(c, label) if label else c for c in ph.q4(tab, burke) if c.period == period]
    runs = {c.key: up.run(c, readers) for c in comps}
    fulls = {key: up.summarise(r, keep) for key, r in runs.items()}
    return [r for c in comps for r in up.ev_rows(fulls[c.key])] + ph.verdict_rows(comps, runs, fulls)


def implied_rows(readers: dict, tab: dict, centre: Centre, ages: np.ndarray, label: str) -> list[dict]:
    """The ratio COPSE's U implies through eq. 16 with each reader's U1(a) baseline, minus the table (CP-R211)."""
    U = up.table_fn(tab, "U")
    rows = []
    for k, i in readers.items():
        b, m, p0 = ph.baseline(i, "b", tab)(ages), centre.at(ages), ph.present(i, "b", tab)
        for name, u in (("raw", U(ages)), ("normalised to the present", U(ages) * p0)):
            d = up.implied_seawater(b, u) - m
            rows.append(up.row(ITEM, f"ratio COPSE's U implies minus the table, mean, {name}", f"{label}: {k}",
                               float(np.mean(d)), "ratio", f"RMS {up.rms(d):.3g} on {ages.size} ages; U2(b), U1(a), "
                                                           "unmoved; descriptive"))
    return rows


def at18_rows(readers: dict, tab: dict, centre: Centre) -> list[dict]:
    """CP-R210's 18-Ma check with the table's own ratio at 18 Ma."""
    m18 = float(centre.at(18.0)[0])
    rows = [up.row(ITEM, "ratio at 18 Ma", "the main block", m18, "ratio",
                   "CP-R210 bracketed it with p. 162's 0.708598 at 17.98 Ma and 0.708593 at 18.04 Ma"),
            up.row(ITEM, "COPSE's U at 18 Ma", "the forcing table", float(up.table_fn(tab, "U")(np.array([18.0]))[0]))]
    for k, i in readers.items():
        raw = float(up.uplift(ph.baseline(i, "b", tab)(18.0)[0], m18))
        rows += [up.row(ITEM, "raw uplift at 18 Ma, U2(b), U1(a)", k, raw),
                 up.row(ITEM, "normalised uplift at 18 Ma, U2(b), U1(a)", k, raw / ph.present(i, "b", tab))]
    return rows


def scores(readers: dict, tab: dict, burke: dict, wb: Workbook, graded: np.ndarray) -> list[dict]:
    """Both sets of ages with the main block, then both again with the appended rows, beside."""
    t = up.whole(1, 509)
    rows = []
    for name, table in (("the main block", wb.main), ("beside: with the appended 230-241.95 Ma rows",
                                                      wb.main | wb.appended)):
        centre = Centre(table)
        swapped = {k: i | {"mc": centre} for k, i in readers.items()}
        have = np.isfinite(centre.at(t))
        for label, keep in ((f"the 137 graded ages, {name}", have & np.isin(t, graded)),
                            (f"every age the table gives, {name}", have)):
            blank = t[~have & (np.isin(t, graded) if label.startswith("the 137") else True)]
            rows += [up.row(ITEM, "ages scored", f"{PERIOD}, {label}", int(keep.sum()), "", up.span(t[keep])),
                     up.row(ITEM, "ages the table leaves blank", f"{PERIOD}, {label}", blank.size, "",
                            up.span(blank) if blank.size else "")]
            rows += scored(swapped, tab, burke, keep, label)
            rows += implied_rows(readers, tab, centre, t[keep], f"{PERIOD}, {label}")
    return rows + at18_rows(readers, tab, Centre(wb.main))


def mcarthur(files: dict, wb: Workbook, tab: dict | None = None) -> list[dict]:
    """Every row of OUT from both readers' sealed files and the workbook, after ``check``."""
    check(wb)
    if tab is None:
        from terra_prisca.carbon_cycle import copse2004 as m
        tab = m.forcing_table()
    readers = {k: up.inputs(up.load(files[k])[0])[0] for k in up.READERS}
    burke = up.burke_support(readers)
    graded = cd.primaries(readers, tab, burke)[PERIOD]
    return check_rows(wb, readers, graded) + scores(readers, tab, burke, wb, graded)


def main(argv: list[str]) -> int:
    if argv:
        print("usage: python -m terra_prisca.carbon_cycle.copse2004_mcarthur", file=sys.stderr)
        return 2
    if not TABLE.exists():
        print(f"{TABLE} is missing: the V3:10/99 table is available from its authors (McArthur et al. 2001)",
              file=sys.stderr)
        return 1
    print("wrote", up.write(mcarthur(up.sealed_files(up.TRACE_DIR, up.SEALS), read(TABLE)), OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
