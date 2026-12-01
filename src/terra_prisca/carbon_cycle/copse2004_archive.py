"""COPSE Tier 2: the archived baseline output, against the paper's drawings and against the reconstruction.

    uv run python -m terra_prisca.carbon_cycle.copse2004_archive

``base_514_namechange.txt`` ships as the "Bergman (2004)" comparison output with PALEOcopse.jl and with
S. J. Daines's MATLAB COPSE. PALEOcopse.jl's copy is in ``models/carbon_cycle/upstream/``, unmodified under
its MIT licence (CP-R103), with its provenance; ``read`` checks its SHA-256. These rules were frozen before any
row after 594 Ma was read (board thread 201, the Tier 2 freeze), when the file was kept in ``local/``. The
header and the rows for 600-594 Ma were seen at the proposal (message 4058).

* Reading. 601 rows, 600 to 0 Ma, whitespace-separated under a header. Each scored column maps to a
  model quantity (``COLUMNS``). O2, CO2 and the ocean stocks are normalised to today, as in the model;
  T is in deg C; fluxes are in 1e12 mol/yr and phosphorus weathering in 1e10 mol P/yr; C and G are in
  1e21 mol and PYR and GYP in 1e20 mol, so that the 600-Ma row is today's stocks (5.00, 1.25, 1.80,
  2.00). d13C is that of carbonate burial, eq. (43), and d34S that of sulfate. A repeats CO2 to two
  decimals and is checked against it, not scored; Alk has no counterpart. A column's resolution is
  half a unit of its last printed decimal.
* Question 1, against the drawings: is the archive the published run 1? The archive is scored as one
  more case under the frozen Tier 1 rules (``copse2004_fidelity``) for run 1's 17 figure curves (the
  eleven primary curves and the baseline's repeats in Figs 3, 7 and 8) and fifteen printed checks,
  and under the frozen Fig. 4 rules (``copse2004_fig4``) for run 1's pCO2 curve and its four printed
  checks: the same points, supports, precisions and verdicts, with the
  archive joined linearly between whole Ma as the model is. It is calibrated on nothing, so both
  supports of the three R7-calibrated curves get plain verdicts. Two verdicts, declared here, rest on
  three curves: O2 (Fig. 3A), carbonate d13C (Fig. 8A) and sulfate d34S (Fig. 9).
  - Shape: consistent with the published run 1 if O2's RMS residual and both isotopes' RMS residuals
    with the mean removed are within drawing precision; inconsistent if any of the three exceeds four
    times its precision (twice the bound for "within"); otherwise unresolved.
  - Level: the same grades on both isotopes' absolute RMS residuals.
  They are kept apart because the isotope levels are not a blind test: R8(a) took its zero points
  from the archive's first rows, and the reconstruction built on them sits 0.27 permil below
  Fig. 8A, so the archive may miss Fig. 8A's level for the same reason.
  The verdicts ask about identity, not fidelity: by the shape rule the reconstruction itself is
  inconsistent with the published run 1, because its d13C misses Fig. 8A in shape by about six
  times the precision (Tier 1). The printed checks are reported beside the verdicts, not used in
  them, because the paper's figures themselves fail 6 of the 26 printed checks that have one: a
  print can differ from the run it describes. The original code's convention for recording a whole
  Ma is unknown (run 10's switches), so the three curves are also scored, for report only, with
  the archive's ages shifted by one Myr either way; the verdicts stay on its labelled ages.
* Question 2, against the reconstruction: how far is the reconstruction from the archive? For each
  scored column, reconstruction minus archive at each whole Ma, in the archive's units: RMS, mean,
  the largest absolute difference and its age, over the forward run (550-0 Ma) and the spin-up
  (600-551 Ma) separately, beside the archive's resolution and its range over 550-0 Ma. Over 550-0 Ma
  also the share of the squared difference in R7's coal-ramp intervals (360-340 and 295-275 Ma) and in
  the first ten Myr (550-541 Ma). Where a Tier 1 figure (or Fig. 4) draws the quantity, the
  difference is called indistinguishable in the drawings if its RMS is at most twice that figure's
  frozen precision, and distinguishable otherwise. Cases: run 1 under the default at the freeze, R1(b)
  with R4(a) (pinned since R4(b) became the default, CP-R57); under R1(a);
  and under each single alternative that changes run 1 (R3(a), R3(a'), R3(c), R3(d), R4(b), R5(b),
  R7(b), R8(b), R12(b), R13(b)), each under R1(b). The isotope levels of every case but R8(b) are
  seeded from the archive (R8(a)): only their shape, and R8(b), compare independently.
* Nothing is tuned, and no default changes on Tier 2. A reading the archive favours becomes a named
  archive-informed reading, adopted only after review, as Tier 3's code-informed readings will be.
  The two questions are reported apart: agreement with the archive is not agreement with the paper.
"""

from __future__ import annotations

import csv
import hashlib
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_fidelity as fid
from terra_prisca.carbon_cycle import copse2004_fig4 as f4
from terra_prisca.carbon_cycle import copse2004_raster as ras
from terra_prisca.carbon_cycle import copse2004_vector as vec

# PALEOcopse.jl 4d9b7a6, examples/COPSE/COPSE_test_output/, with its CRLF line ends (.gitattributes, CP-R104)
ARCHIVE = Path("models/carbon_cycle/upstream/base_514_namechange.txt")
BLOB = "4023b64186ab0ba87832d5b94d06c46167c54c0e"
SHA256 = "1f5bd7dfd4cd3968dd30e2264e9cc7cd6859b0aea53883e78397d56ec9b62da4"
OUT_DIR = fid.OUT_DIR
FORWARD, SPINUP = (550.0, 0.0), (600.0, 551.0)
EARLY = (550.0, 541.0)

# archive column -> (model key, scale, shift): model value = archive value * scale + shift
COLUMNS = {
    "O2": ("O", 1.0, 0.0), "CO2": ("A", 1.0, 0.0), "P": ("P", 1.0, 0.0), "N": ("N", 1.0, 0.0),
    "S": ("S", 1.0, 0.0), "T": ("T", 1.0, 273.15), "V": ("V", 1.0, 0.0), "d13C": ("d_mccb", 1.0, 0.0),
    "d34S": ("dS", 1.0, 0.0), "anox": ("anox", 1.0, 0.0),
    "silw": ("silw", 1e12, 0.0), "oxdw": ("oxidw", 1e12, 0.0), "carbw": ("carbw", 1e12, 0.0),
    "phsw": ("phosw", 1e10, 0.0), "mocb": ("mocb", 1e12, 0.0), "locb": ("locb", 1e12, 0.0),
    "mccb": ("mccb", 1e12, 0.0), "gypw": ("gypw", 1e12, 0.0), "pyrw": ("pyrw", 1e12, 0.0),
    "gypb": ("mgsb", 1e12, 0.0), "pyrb": ("mpsb", 1e12, 0.0),
    "C": ("C", 1e21 / m.C0, 0.0), "G": ("G", 1e21 / m.G0, 0.0), "PYR": ("PYR", 1e20 / m.PYR0, 0.0),
    "GYP": ("GYP", 1e20 / m.GYP0, 0.0), "CAL": ("CAL", 1.0, 0.0),
}
UNSCORED = ("time_My_", "Alk", "A")
# a column the paper draws for run 1: (panel, curve, quantity, column units per figure unit)
DRAWN = {"O2": ("fig3a", "run 1", "O2", 1.0), "T": ("fig5", "run 1", "T", 1.0),
         "P": ("fig6a", "P run 1", "PO4", 1.0 / m.P_CONC0), "N": ("fig6a", "N run 1", "NO3", 1.0 / m.N_CONC0),
         "S": ("fig6b", "run 1", "SO4", 1.0 / fid.SO4_PRESENT), "CAL": ("fig6c", "run 1", "Ca", 1.0 / fid.CA_PRESENT),
         "mocb": ("fig7b", "marine", "Corg_marine", 1.0), "locb": ("fig7b", "land", "Corg_land", 1.0),
         "d13C": ("fig8a", "run 1", "d13C", 1.0), "d34S": ("fig9", "run 1", "d34S", 1.0),
         "CO2": ("fig4", "run 1", "CO2", 1.0 / ras.PPM_PER_PAL)}
IDENTITY = (("fig3a", "run 1"), ("fig8a", "run 1"), ("fig9", "run 1"))
UNCALIBRATED = SimpleNamespace(cpland_ages=None)  # the archive took nothing from Fig. 7


def parse(text: str) -> tuple[dict[str, np.ndarray], dict[str, int]]:
    """The archive's columns by header name, and the decimals each column is printed to."""
    lines = [ln.split() for ln in text.splitlines() if ln.strip()]
    head, rows = lines[0], lines[1:]
    if any(len(r) != len(head) for r in rows):
        raise ValueError("a row's width differs from the header's")
    cols = {h: np.array([float(r[i]) for r in rows]) for i, h in enumerate(head)}
    decimals = {h: max(len(r[i].partition(".")[2]) for r in rows) for i, h in enumerate(head)}
    return cols, decimals


def read(path: Path = ARCHIVE) -> tuple[dict[str, np.ndarray], dict[str, int]]:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError(f"{path}: not the pinned archive")
    return parse(raw.decode("ascii"))


def format_checks(cols: dict[str, np.ndarray], decimals: dict[str, int]) -> list[dict]:
    age = cols["time_My_"]
    half = 0.5 * 10.0 ** -decimals["A"] + 0.5 * 10.0 ** -decimals["CO2"]
    return [{"check": "rows", "value": len(age), "ok": len(age) == 601},
            {"check": "ages 600 to 0 Ma in steps of 1 Myr", "value": f"{age[0]:g} to {age[-1]:g}",
             "ok": bool(np.array_equal(age, np.arange(600.0, -1.0, -1.0)))},
            {"check": "A repeats CO2 to its decimals", "value": float(np.abs(cols["A"] - cols["CO2"]).max()),
             "ok": bool(np.abs(cols["A"] - cols["CO2"]).max() <= half + 1e-9)},
            {"check": "Alk is constant", "value": f"{cols['Alk'].min():g} to {cols['Alk'].max():g}",
             "ok": bool(np.ptp(cols["Alk"]) == 0.0)}]


def as_output(cols: dict[str, np.ndarray]) -> dict:
    """The archive in the model's units and layout, as a completed run."""
    out = {"age": cols["time_My_"].copy(), "depleted": None}
    for c, (key, scale, shift) in COLUMNS.items():
        out[key] = cols[c] * scale + shift
    return out


def in_archive_units(out: dict, column: str) -> np.ndarray:
    key, scale, shift = COLUMNS[column]
    return (out[key] - shift) / scale


def precision(figs: dict, prec: dict, panel: str, quantity: str) -> float:
    """A curve's frozen drawing precision, as ``copse2004_fidelity.score`` assigns it."""
    if panel == "fig4":
        return f4.PRECISION
    repeated = quantity in prec and panel in {p for p, _ in fid.REPEATS[quantity]}
    return prec[quantity] if repeated else 0.5 * fid.UNITS_PER_PT["fig6a NO3" if quantity == "NO3" else panel]


def identity(arch: dict, figs: dict) -> tuple[list[dict], list[dict]]:
    """Question 1: the archive as one more case under the frozen Tier 1 and Fig. 4 rules."""
    prec = fid.drawing_precision(figs)
    curves = []
    for panel, curve, run, q in fid.FIGURE_TARGETS:
        if run != "1":
            continue
        supports = (("masked", True), ("full", False)) if (panel, curve) in fid.CALIBRATED else (("all", False),)
        for support, masked in supports:
            curves.append({"case": "archive", "panel": panel, "curve": curve, "quantity": q, "support": support}
                          | fid.figure_score(arch, UNCALIBRATED, panel, curve, q, figs[(panel, curve)],
                                             precision(figs, prec, panel, q), masked))
    tg = f4.targets()
    for support in ("primary", "steep"):
        row = f4.curve_score(arch, tg[("run 1", support)])
        curves.append({"case": "archive", "panel": "fig4", "curve": "run 1", "quantity": "CO2 (ppmv)",
                       "support": support, "n": row["n"], "precision": row["precision_ppmv"]}
                      | {("rms" if k == "rms_ppmv" else "mean" if k == "mean_ppmv" else k): v
                         for k, v in row.items() if k not in ("n", "precision_ppmv")})
    for shift in (-1.0, 1.0):  # report only: the archive's ages moved by one Myr
        moved = arch | {"age": arch["age"] + shift}
        for panel, curve in IDENTITY:
            q = next(q for p_, c_, r_, q in fid.FIGURE_TARGETS if (p_, c_, r_) == (panel, curve, "1"))
            row = fid.figure_score(moved, UNCALIBRATED, panel, curve, q, figs[(panel, curve)],
                                   precision(figs, prec, panel, q))
            curves.append({"case": f"archive, ages {shift:+.0f} Myr (report only)", "panel": panel, "curve": curve,
                           "quantity": q, "support": "all"} | row)
    for name, row in verdict([c for c in curves if c["case"] == "archive"]).items():
        curves.append({"case": "archive", "panel": "verdict", "curve": "Figs 3A, 8A and 9, run 1",
                       "quantity": name} | row)
    printed = []
    for p in fid.PRINTED:
        if p.run != "1":
            continue
        row = {"case": "archive", "check": p.id, "quantity": p.quantity, "statistic": p.stat,
               "interval": f"[{p.lo:g}, {p.hi:g})", "quote": p.quote, "page": p.page} | fid.printed_score(arch, p)
        fig = fid.figure_as_output(figs, p)
        if fig is not None:
            f = fid.printed_score(fig[0], p)
            row |= {"figure": f["model"], "figure_status": f["status"], "figure_covers_window": fig[1]}
        printed.append(row)
    for row in f4.printed_rows("run 1 archive", arch, f4.figure_support()):
        printed.append(row | {"case": "archive (Fig. 4 rules)"})
    return curves, printed


def verdict(curves: list[dict]) -> dict[str, dict]:
    """The two declared identity verdicts, shape and level, from a case's rows for Figs 3A, 8A and 9."""
    by = {(r["panel"], r["curve"]): r for r in curves}
    o2, d13, d34 = (by[k] for k in IDENTITY)

    def grade(ratios):
        return ("consistent with the published run 1" if all(x <= 2.0 for x in ratios) else
                "inconsistent with the published run 1" if any(x > 4.0 for x in ratios) else "unresolved")

    shape = [o2["rms"] / o2["precision"]] + [r["rms_offset_removed"] / r["precision"] for r in (d13, d34)]
    level = [r["rms"] / r["precision"] for r in (d13, d34)]
    return {"shape: O2, d13C and d34S centred": {
                "status": grade(shape),
                "note": f"RMS over precision: O2 {shape[0]:.3g}, d13C {shape[1]:.3g}, d34S {shape[2]:.3g}"},
            "level: d13C and d34S": {
                "status": grade(level),
                "note": f"RMS over precision: d13C {level[0]:.3g}, d34S {level[1]:.3g}"}}


def cases() -> dict[str, m.Reading]:
    q = replace(m.FAITHFUL, spinup_sun="held", isotopes="steady", nfix_units="concentrations",
                forcing_source="fig2", ocdeg_taper=False, t_amend="atm", **m.R5A)  # as frozen
    out = {"run 1": q, "run 1 R1(a)": replace(q, name="run 1 R1(a)", anox="printed")}
    for label, kw in (("R3(a)", {"t_amend": "offset"}), ("R3(a')", {"t_amend": "offset_exact"}),
                      ("R3(c)", {"t_amend": "s0"}), ("R3(d)", {"t_amend": "greenhouse"}),
                      ("R4(b)", {"spinup_sun": "evolving"}), ("R5(b)", {"forcing_steps": "linear"}),
                      ("R7(b)", {"cpland_ages": m.R7_STEP}), ("R8(b)", {"isotopes": "sources"}),
                      ("R12(b)", {"w_plateau": "text"}), ("R13(b)", {"b_today": "rescaled"})):
        out[f"run 1 {label}"] = replace(q, name=f"run 1 {label}", **kw)
    return out


def _window(age: np.ndarray, window: tuple[float, float]) -> np.ndarray:
    return (age <= window[0]) & (age >= window[1])


def agreement(cols: dict[str, np.ndarray], decimals: dict[str, int], figs: dict,
              selected: dict[str, m.Reading] | None = None, run=m.run) -> list[dict]:
    """Question 2: each case minus the archive, column by column, in the archive's units."""
    prec = fid.drawing_precision(figs)
    age = cols["time_My_"]
    ramps = np.zeros(len(age), bool)
    for old, young in fid.R7_MASK:
        ramps |= _window(age, (old, young))
    rows = []
    for name, reading in (cases() if selected is None else selected).items():
        out = run(reading)
        if out["depleted"] is not None or not np.array_equal(out["age"], age):
            rows.append({"case": name, "status": "not comparable: the run did not complete on the archive's ages"})
            continue
        for c in COLUMNS:
            d = in_archive_units(out, c) - cols[c]
            span = float(np.ptp(cols[c][_window(age, FORWARD)]))
            for label, window in (("550-0 Ma", FORWARD), ("600-551 Ma", SPINUP)):
                sel = _window(age, window)
                dd = d[sel]
                k = int(np.argmax(np.abs(dd)))
                rms = float(np.sqrt(np.mean(dd ** 2)))
                row = {"case": name, "column": c, "window": label, "n": int(sel.sum()), "rms": rms,
                       "mean": float(dd.mean()), "max_abs": float(abs(dd[k])), "age_at_max": float(age[sel][k]),
                       "resolution": 0.5 * 10.0 ** -decimals[c], "archive_range": span,
                       "rms_of_range": rms / span if span > 0 else None}
                if label == "550-0 Ma":
                    ss = float((dd ** 2).sum())
                    row |= {"share_in_ramps": float((d[sel & ramps] ** 2).sum()) / ss if ss > 0 else None,
                            "share_550_541": float((d[_window(age, EARLY)] ** 2).sum()) / ss if ss > 0 else None}
                    if c in DRAWN:
                        panel, _, q, per = DRAWN[c]
                        p = precision(figs, prec, panel, q) * per
                        row |= {"drawing_precision": p,
                                "drawings": "indistinguishable" if rms <= 2.0 * p else "distinguishable"}
                rows.append(row)
    return rows


def score(path: Path = ARCHIVE) -> dict[str, list[dict]]:
    cols, decimals = read(path)
    figs = vec.read_figures()
    curves, printed = identity(as_output(cols), figs)
    return {"archive_checks.csv": format_checks(cols, decimals), "archive_identity.csv": curves,
            "archive_printed.csv": printed, "archive_agreement.csv": agreement(cols, decimals, figs)}


# --- after the Tier 2 scores: diagnostics, reported apart from the frozen outputs ---

D13C_WINDOWS = ((600.0, 599.0), (598.0, 591.0), (590.0, 551.0), (550.0, 0.0))


def diagnostics(cols: dict[str, np.ndarray], run=m.run) -> list[dict]:
    """Where the reconstruction's d13C offset from the archive forms, and the archive's own extrema behind
    checks 1.7 and 1.15. Statistics only."""
    age = cols["time_My_"]
    rows = []
    for name, reading in (("run 1", cases()["run 1"]), ("run 1 R4(b)", cases()["run 1 R4(b)"])):
        d = in_archive_units(run(reading), "d13C") - cols["d13C"]
        for window in D13C_WINDOWS:
            sel = _window(age, window)
            rows.append({"item": "d13C offset", "quantity": f"mean of reconstruction minus archive, "
                         f"{window[0]:.0f}-{window[1]:.0f} Ma", "case": name, "value": float(d[sel].mean()),
                         "unit": "permil"})
    v = cols["d34S"]
    tied = age[v == v.min()]
    rows.append({"item": "check 1.15", "quantity": "archive d34S minimum, and the ages tied at it", "case": "archive",
                 "value": float(v.min()), "unit": "permil", "note": f"{tied.max():g} to {tied.min():g} Ma"})
    w = _window(age, fid.PERMO_CARBONIFEROUS)
    k = int(np.argmin(cols["CO2"][w]))
    rows.append({"item": "check 1.7", "quantity": "archive pCO2 minimum, 359.2-251.0 Ma", "case": "archive",
                 "value": float(cols["CO2"][w][k]), "unit": "PAL", "note": f"at {age[w][k]:g} Ma"})
    # Tier 3, prediction 1 (CP-R62): the 5_14 seeds of both later codes, R8(c), under today's defaults
    fwd = _window(age, FORWARD)
    ramps = np.zeros(len(age), bool)
    for old, young in fid.R7_MASK:
        ramps |= _window(age, (old, young))
    for name, reading in (("run 1 R4(b)", cases()["run 1 R4(b)"]),
                          ("run 1 R4(b) R8(c)", replace(cases()["run 1 R4(b)"], isotopes="code"))):
        d = in_archive_units(run(reading), "d13C") - cols["d13C"]
        for q, v in (("mean", d[fwd].mean()), ("RMS", np.sqrt(np.mean(d[fwd] ** 2))),
                     ("RMS outside the coal ramps", np.sqrt(np.mean(d[fwd & ~ramps] ** 2)))):
            rows.append({"item": "Tier 3 seeds", "quantity": f"d13C, reconstruction minus archive, 550-0 Ma: {q}",
                         "case": name, "value": float(v), "unit": "permil"})
    rows += on_archive_states(cols, run)
    return rows


def on_archive_states(cols: dict[str, np.ndarray], run=m.run) -> list[dict]:
    """Laws evaluated on the archive's own states, statistics only: the anoxic fraction (CP-R65), land burial with
    plant evolution read at other ages (CP-R63), and the temperature laws at the archive's CO2 (Tier 3, R3)."""
    age = cols["time_My_"]
    fwd, spin = _window(age, FORWARD), _window(age, SPINUP)
    half = 5e-4
    rows = []

    def add(item, quantity, case, value, unit=""):
        rows.append({"item": item, "quantity": quantity, "case": case, "value": value, "unit": unit})

    o2, n, p = cols["O2"], cols["N"], cols["P"]
    add("CP-R65", "rows where nitrate limits production", "archive",
        int(((n * m.N_CONC0 / 16) <= (p * m.P_CONC0)).sum()), "of 601")
    for law, f, lo, hi in (
            ("quotient", lambda o, x: 1 - m.K1 * o / x,
             lambda: 1 - m.K1 * (o2 + half) / (n - half), lambda: 1 - m.K1 * (o2 - half) / (n + half)),
            ("product", lambda o, x: 1 - m.K1 * o * x,
             lambda: 1 - m.K1 * (o2 + half) * (n + half), lambda: 1 - m.K1 * (o2 - half) * (n - half))):
        d = np.clip(f(o2, n), 0, 1) - cols["anox"]
        ok = (np.clip(hi(), 0, 1) >= cols["anox"] - half) & (np.clip(lo(), 0, 1) <= cols["anox"] + half)
        add("CP-R65", "anoxic fraction from the archive's O2 and N, RMS against its anox, 550-0 Ma", law,
            float(np.sqrt(np.mean(d[fwd] ** 2))))
        add("CP-R65", "rows within rounding of the archive's anox", law, int(ok.sum()), "of 601")
    frozen = cases()["run 1"]
    e = {a: m.forcings(float(a), frozen)["E"] for a in range(603)}
    cp = np.array([m.cpland(a, frozen) for a in age])
    for k, label in ((0, "at the row's age"), (1, "one Myr older"), (-1, "one Myr younger"), (2, "two Myr older")):
        ea = np.array([e[int(a)] for a in age])
        ek = np.array([e[max(int(a) + k, 0)] for a in age])
        ratio = np.divide(ek, ea, out=np.zeros_like(ea), where=ea > 0)
        d = 4.5 / 4.35 * cp * cols["phsw"] * cols["V"] * ratio - cols["locb"]
        add("CP-R63", "land burial from the archive's states and rounded V, RMS, 550-0 Ma", f"E {label}",
            float(np.sqrt(np.mean(d[fwd] ** 2))), "1e12 mol/yr")
    out = run(frozen)
    ea = np.array([e[int(a)] for a in out["age"]])
    e1 = np.array([e[int(a) + 1] for a in out["age"]])
    for label, v in (("as run", out["locb"]), ("E one Myr older, read out", out["locb"] * np.divide(
            e1, ea, out=np.zeros_like(ea), where=ea > 0))):
        add("CP-R63", "reconstruction's land burial minus the archive's, RMS, 550-0 Ma", f"run 1 ({label})",
            float(np.sqrt(np.mean((v / 1e12 - cols["locb"])[fwd] ** 2))), "1e12 mol/yr")
    sun = np.array([m.solar(float(a)) for a in age])
    readings = {k: replace(frozen, t_amend=k) for k in ("offset", "offset_exact", "atm", "s0", "greenhouse")}
    laws = [(f"R3 {k}", lambda s, a, k=k: m.temperature(s, a, readings[k])) for k in readings]
    laws.append(("0.194 K inside the CK92 iteration (Daines's COPSE)", lambda s, a: m._ck_T(s, 280e-6 * a, 0.194)))
    for label, law in laws:
        d = np.array([law(s, a) for s, a in zip(sun, cols["CO2"])]) - 273.15 - cols["T"]
        for window, sel in (("550-0 Ma", fwd), ("600-551 Ma", spin)):
            add("Tier 3 R3", f"T at the archive's CO2 and each row's Sun, RMS against its T, {window}", label,
                float(np.sqrt(np.mean(d[sel] ** 2))), "C")
    # after CP-R77: R3(e), and every law, row by row within the joint rounding of CO2 and T
    code = replace(frozen, t_amend="code")
    laws.append(("R3 code (R3(e))", lambda s, a: m.temperature(s, a, code)))
    for label, law in laws:
        lo = np.array([law(s, a - half) for s, a in zip(sun, cols["CO2"])]) - 273.15
        hi = np.array([law(s, a + half) for s, a in zip(sun, cols["CO2"])]) - 273.15
        ok = (lo - 0.005 <= cols["T"]) & (cols["T"] <= hi + 0.005)
        add("Tier 3 R3", "rows whose T a CO2 within rounding reaches, within T's rounding", label, int(ok.sum()),
            "of 601")
        if label.startswith("R3 code"):
            d = np.array([law(s, a) for s, a in zip(sun, cols["CO2"])]) - 273.15 - cols["T"]
            for window, sel in (("550-0 Ma", fwd), ("600-551 Ma", spin)):
                add("Tier 3 R3", f"T at the archive's CO2 and each row's Sun, RMS against its T, {window}", label,
                    float(np.sqrt(np.mean(d[sel] ** 2))), "C")
    today = replace(m.FAITHFUL, anox="quotient", spinup_sun="evolving", isotopes="code", nfix_units="stocks",
                    t_amend="atm", forcing_source="fig2", ocdeg_taper=False, **m.R5A)  # the defaults at CP-R82, by value
    for label, reading in (("R1(b) R4(b) R8(c), R3(b)", today), ("R1(b) R4(b) R8(c), R3(e)", replace(today, t_amend="code"))):
        o = run(reading)
        for c, unit in (("T", "C"), ("CO2", "PAL")):
            d = in_archive_units(o, c) - cols[c]
            add("Tier 3 R3", f"{c}, coupled run minus archive, RMS, 550-0 Ma", label,
                float(np.sqrt(np.mean(d[fwd] ** 2))), unit)
    # CP-R73: one evaluation of land burial makes E cancel: locb = (4.5/4.35) CPland' V phsw
    pred = 4.5 / 4.35 * cp * cols["V"] * cols["phsw"]
    tol = 4.5 / 4.35 * cp * (half * cols["phsw"] + 0.005 * cols["V"]) + 0.005
    out_of = np.abs(pred - cols["locb"]) > tol
    early = _window(age, (466.0, 356.0))
    add("CP-R73", "rows excluding the same-evaluation burial identity, 550-0 Ma", "archive", int(out_of[fwd].sum()),
        f"of {int(fwd.sum())}")
    add("CP-R73", "rows excluding it, 466-356 Ma (CP_land at 1)", "archive", int(out_of[early].sum()),
        f"of {int(early.sum())}")
    add("CP-R73", "the identity's RMS, 466-356 Ma", "archive",
        float(np.sqrt(np.mean((pred - cols["locb"])[early] ** 2))), "1e12 mol/yr")
    return rows


def write(tables: dict[str, list[dict]], out_dir: Path = OUT_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        keys = list(dict.fromkeys(k for r in rows for k in r))
        with open(out_dir / name, "w", newline="") as f:
            w = csv.DictWriter(f, keys, lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == "__main__":
    write(score())
    write({"archive_diagnostics.csv": diagnostics(read()[0])})
    print(f"wrote {OUT_DIR}/archive_*.csv")
