"""COPSE (Bergman, Lenton & Watson 2004): Tier 1 scores against the paper's figures and printed values.

The rules here were frozen before any score was computed: the commit whose hash is posted on board
thread 201 holds this module, the model, the figure extraction and the cases, and no score was run
before it. The comparison uses the paper alone; no later implementation has been read.

* Figure targets (CP-R8). Each named curve of Figs 3 and 5-9 is compared, at its own observed
  vertices, with the model quantity it plots, interpolated linearly between whole Ma. Residuals are
  model minus figure, in the panel's units. A vertex on the top or bottom edge of the frame is left
  out (the curve may be clipped there), except where land burial sits at zero. Under R7(a) the
  calibrated land-burial curve and its duplicates are masked within 5 Myr of the ramp ends (CP-R7).
  A run that exhausts a reservoir is scored only at ages before it stopped.
* Drawing precision. Where the paper draws the baseline more than once (O2 in Figs 3A-C, d13C in
  Figs 8A-D, total organic burial in Figs 7A-B), the median RMS difference between the copies is the
  precision for every curve of that quantity on those panels; elsewhere it is half a point of the
  panel's axis. A curve whose RMS residual is within twice its precision is
  "within drawing precision"; otherwise the numbers stand alone, with the RMS also given as a fraction of
  the curve's range. No further grade is applied.
* Isotopes (CP-R11). The d13C and d34S scores are conditional on R8's starting values; the RMS after
  removing the mean residual (one offset per curve) is reported beside the absolute RMS.
* Printed values. Each is checked at the precision it is printed to: the model statistic agrees if it
  rounds to the printed value, i.e. lies within half a unit of the last printed digit (for a round
  number such as "~300 Ma", of its last nonzero digit). A printed range a to b requires the model's
  extremes over the window to lie within a - h and b + h, with h half a unit of each bound's last
  digit. A stated inequality is checked as stated. Windows are periods of GTS 2004 (Gradstein et al.
  2004); the Early Paleozoic window starts at the model's 550 Ma. Where the paper also draws the curve,
  the same statistic is taken from its figure and reported beside the model's: where the paper's own
  figure fails its printed value, only the model-against-figure difference is informative.
* Supports. The curves R7(a) was calibrated on are scored twice in every case, on the masked and on
  the full support, so that cases compare like with like; under R7(a) the full support is labelled
  "calibrated on".
* Physical domain. The only domain frozen is that no reservoir is exhausted (below 1e-6 of its present
  size); a run that leaves it stops and is scored only before.
* Temperature anomalies are taken against the run's own value at 0 Ma (CP-R9).

The cases are pinned to the defaults at the freeze (``FROZEN``: R1(a)'s printed product, R4(a)'s held
spin-up Sun, and run 11 under R15(a)), so the frozen scores regenerate unchanged after the reconstruction
defaults moved to R1(b) (CP-R24, CP-R40), R4(b) (CP-R56) and, for run 11, R15(b) (CP-R44). The only
change since the freeze is to the source pages of 13 printed checks (CP-R37). Post-freeze diagnostics
are in ``copse2004_supplement``.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_vector as vec

OUT_DIR = Path("models/carbon_cycle/copse2004_scores")

# GTS 2004 periods, (older, younger) in Ma
EARLY_PALEOZOIC = (550.0, 443.7)  # model start to the end of the Ordovician
PALEOZOIC = (550.0, 251.0)
PERMO_CARBONIFEROUS = (359.2, 251.0)
CRETACEOUS = (145.5, 65.5)
EARLY_PERMIAN = (299.0, 270.6)
ALL = (550.0, 0.0)

SO4_PRESENT, CA_PRESENT = 28.6, 10.0  # mmol/kg, Table 1

QUANTITY = {
    "O2": lambda o: o["O"],
    "CO2": lambda o: o["A"],
    "T": lambda o: o["T"] - 273.15,
    "PO4": lambda o: m.P_CONC0 * o["P"],
    "NO3": lambda o: m.N_CONC0 * o["N"],
    "SO4": lambda o: SO4_PRESENT * o["S"],
    "Ca": lambda o: CA_PRESENT * o["CAL"],
    "S": lambda o: o["S"],
    "CAL": lambda o: o["CAL"],
    "Corg": lambda o: (o["locb"] + o["mocb"]) / 1e12,
    "Corg_marine": lambda o: o["mocb"] / 1e12,
    "Corg_land": lambda o: o["locb"] / 1e12,
    "d13C": lambda o: o["d_mccb"],
    "d34S": lambda o: o["dS"],
}

# (panel, curve, run, quantity), in the order of the figures
FIGURE_TARGETS = (
    ("fig3a", "run 1", "1", "O2"), ("fig3a", "run 2", "2", "O2"), ("fig3a", "run 9", "9", "O2"),
    ("fig3a", "run 3", "3", "O2"),
    ("fig3b", "run 1", "1", "O2"), ("fig3b", "run 4", "4", "O2"), ("fig3b", "run 5", "5", "O2"),
    ("fig3c", "run 1", "1", "O2"), ("fig3c", "run 7", "7", "O2"), ("fig3c", "run 6", "6", "O2"),
    ("fig5", "run 1", "1", "T"), ("fig5", "run 7", "7", "T"), ("fig5", "run 9", "9", "T"),
    ("fig6a", "P run 1", "1", "PO4"), ("fig6a", "P run 2", "2", "PO4"),
    ("fig6a", "N run 1", "1", "NO3"), ("fig6a", "N run 2", "2", "NO3"),
    ("fig6b", "run 1", "1", "SO4"), ("fig6b", "run 2", "2", "SO4"), ("fig6b", "run 8", "8", "SO4"),
    ("fig6c", "run 1", "1", "Ca"), ("fig6c", "run 2", "2", "Ca"), ("fig6c", "run 8", "8", "Ca"),
    ("fig7a", "run 1", "1", "Corg"), ("fig7a", "run 7", "7", "Corg"), ("fig7a", "run 2", "2", "Corg"),
    ("fig7b", "total", "1", "Corg"), ("fig7b", "marine", "1", "Corg_marine"), ("fig7b", "land", "1", "Corg_land"),
    ("fig8a", "run 1", "1", "d13C"), ("fig8a", "run 2", "2", "d13C"), ("fig8a", "run 3", "3", "d13C"),
    ("fig8b", "run 1", "1", "d13C"), ("fig8b", "run 7", "7", "d13C"), ("fig8b", "run 6", "6", "d13C"),
    ("fig8c", "run 1", "1", "d13C"), ("fig8c", "run 9", "9", "d13C"), ("fig8c", "run 8", "8", "d13C"),
    ("fig8d", "run 1", "1", "d13C"), ("fig8d", "run 11", "11", "d13C"), ("fig8d", "run 10", "10", "d13C"),
    ("fig9", "run 1", "1", "d34S"), ("fig9", "run 2", "2", "d34S"), ("fig9", "run 3", "3", "d34S"),
    ("fig9", "run 12", "12", "d34S"), ("fig9", "run 8", "8", "d34S"),
)
# copies of the baseline counted once: the first copy is primary
REPEATS = {"O2": (("fig3a", "run 1"), ("fig3b", "run 1"), ("fig3c", "run 1")),
           "d13C": (("fig8a", "run 1"), ("fig8b", "run 1"), ("fig8c", "run 1"), ("fig8d", "run 1")),
           "Corg": (("fig7b", "total"), ("fig7a", "run 1"))}
CALIBRATED = {("fig7a", "run 1"), ("fig7b", "total"), ("fig7b", "land")}  # R7(a) took its dates from these
R7_MASK = ((360.0, 340.0), (295.0, 275.0))  # within 5 Myr of 355, 345, 290 and 280 Ma
# data units per point of each panel's axis (right-hand axis for NO3 in Fig. 6A), from the tick fits
UNITS_PER_PT = {"fig3a": 0.00948, "fig3b": 0.00948, "fig3c": 0.00972, "fig5": 0.05204, "fig6a": 0.01226,
                "fig6a NO3": 0.19613, "fig6b": 0.19613, "fig6c": 0.17792, "fig7a": 0.03621, "fig7b": 0.04526,
                "fig8a": 0.03957, "fig8b": 0.02474, "fig8c": 0.02448, "fig8d": 0.02448, "fig9": 0.21780}


@dataclass(frozen=True)
class Printed:
    """One printed value: the statistic of a model quantity over a window, and its interval."""

    id: str
    run: str
    quantity: str
    stat: str              # mean, max, min, argmax, argmin, at, range, drop, amplitude, below_present
    window: tuple          # (older, younger) Ma; for "drop" two windows; for "at" the age
    lo: float              # interval [lo, hi); for "range" the bounds on min and max
    hi: float
    quote: str
    page: int

    def window_young(self) -> float:
        """The youngest age the check needs, to tell whether a stopped run reached it."""
        if self.stat == "at":
            return float(self.window)
        if self.stat == "drop":
            return min(self.window[0][1], self.window[1][1])
        return self.window[1]


INF = math.inf
PRINTED = (
    Printed("1.1", "1", "O2", "mean", EARLY_PALEOZOIC, 0.245, 0.255, "Early Paleozoic pO2 ~0.25 PAL", 416),
    Printed("1.2", "1", "O2", "range", (350.0, 0.0), 0.5, 1.55,
            "From ~350 MaBP onwards, oxygen is regulated in the range pO2 ~1 to 1.5 PAL", 417),
    Printed("1.3", "1", "O2", "max", PERMO_CARBONIFEROUS, 1.35, 1.45, "Permo-Carboniferous peak of pO2 ~1.4 PAL", 417),
    Printed("1.4", "1", "O2", "max", CRETACEOUS, 1.545, 1.555, "Cretaceous peak of pO2 ~1.55 PAL", 417),
    Printed("1.5", "1", "O2", "at", 0.0, 1.075, 1.085, "slightly overestimated at 1.08 PAL at present", 417),
    Printed("1.6", "1", "CO2", "range", EARLY_PALEOZOIC, 13.5, 18.5, "pCO2 ~14 to 18 PAL in the Early Paleozoic", 420),
    Printed("1.7", "1", "CO2", "min", PERMO_CARBONIFEROUS, 2.95, 3.05,
            "a Permo-Carboniferous minimum of ~3.0 PAL", 420),
    Printed("1.8", "1", "CO2", "argmin", PERMO_CARBONIFEROUS, 250.0, 350.0, "[minimum] at ~300 Ma", 420),
    Printed("1.9", "1", "CO2", "range", (300.0, 0.0), 0.5, 5.5,
            "From then on pCO2 is regulated in the range 1 to 5 PAL", 420),
    Printed("1.10", "1", "T", "below_present", PERMO_CARBONIFEROUS, -1.45, -1.35,
            "a Permo-Carboniferous trough with a minimum 1.4 C colder than present", 421),
    Printed("1.11", "1", "S", "max", EARLY_PALEOZOIC, -INF, 0.5,
            "sulfate ... less than half of present ocean concentration in the Early Paleozoic", 424),
    Printed("1.12", "1", "CAL", "max", PALEOZOIC, 1.5, 3.55, "a peak of 2 to 3.5 times present concentrations", 424),
    Printed("1.13", "1", "CAL", "argmax", PALEOZOIC, 350.0, 450.0, "[calcium peak] ca. 400 MaBP", 424),
    Printed("1.14", "1", "d34S", "drop", ((550.0, 400.0), (400.0, 200.0)), 15.0, 25.0,
            "a significant drop of ~20 permil with the advent of land plants", 427),
    Printed("1.15", "1", "d34S", "argmin", ALL, EARLY_PERMIAN[1], EARLY_PERMIAN[0],
            "The timing of the predicted minimum of d34S in the Early Permian", 427),
    Printed("2.1", "2", "O2", "range", EARLY_PALEOZOIC, 0.45, 0.65,
            "In the early Paleozoic, pO2 is increased to 0.5 to 0.6 PAL", 417),
    Printed("2.2", "2", "CAL", "max", PALEOZOIC, 1.5, 2.5, "The VCI feedback lowers the [Ca2+] peak to ~2 times present", 424),
    Printed("2+3.1", "2+3", "O2", "range", EARLY_PALEOZOIC, 0.35, 0.55, "early Paleozoic pO2 of 0.4 to 0.5 PAL", 417),
    Printed("2+3.2", "2+3", "O2", "above_baseline", PERMO_CARBONIFEROUS, 0.0, INF,
            "the two peaks somewhat higher than the baseline (Permo-Carboniferous)", 417),
    Printed("2+3.3", "2+3", "O2", "above_baseline", CRETACEOUS, 0.0, INF,
            "the two peaks somewhat higher than the baseline (Cretaceous)", 417),
    Printed("3.1", "3", "O2", "max", EARLY_PALEOZOIC, -INF, 0.05, "extremely low pO2 < 0.05 PAL in the early Paleozoic", 417),
    Printed("4.1", "4", "O2", "max", (145.5, 0.0), 1.5, 2.5,
            "high temperatures in the Cretaceous and Cenozoic ... pO2 levels, up to 2 PAL", 417),
    Printed("6.1", "6", "O2", "max", PERMO_CARBONIFEROUS, 1.165, 1.175, "peaks of 1.17 PAL in the Permo-Carboniferous", 419),
    Printed("6.2", "6", "O2", "max", CRETACEOUS, 1.265, 1.275, "and 1.27 PAL in the Cretaceous", 419),
    Printed("6.3", "6", "O2", "at", 0.0, 0.95, 1.05, "pO2 returns to 1.0 PAL at present", 419),
    Printed("7.1", "7", "O2", "max", PERMO_CARBONIFEROUS, 1.55, 1.65, "rising to ~1.6 PAL in the Permo-Carboniferous", 419),
    Printed("7.2", "7", "O2", "max", CRETACEOUS, 1.845, 1.855, "and ~1.85 PAL in the Cretaceous", 419),
    Printed("7.3", "7", "O2", "at", 0.0, 1.215, 1.225, "only dropping to 1.22 PAL at present", 419),
    Printed("7.4", "7", "CO2", "min", PERMO_CARBONIFEROUS, 2.65, 2.75,
            "lowering the Permo-Carboniferous minimum to pCO2 ~2.7 PAL", 421),
    Printed("7.5", "7", "T", "below_present", PERMO_CARBONIFEROUS, -2.5, -1.5,
            "a lower Permo-Carboniferous minimum 2 C below present", 421),
    Printed("9.1", "9", "O2", "max", EARLY_PALEOZOIC, -INF, 0.1, "Early Paleozoic pO2 < 0.1 PAL", 417),
    Printed("9.2", "9", "O2", "max", PERMO_CARBONIFEROUS, 1.6, INF, "pO2 peaks at > 1.6 PAL in the Permo-Carboniferous", 417),
    Printed("9.3", "9", "O2", "min", (251.0, 0.0), 1.1, INF, "and remains > 1.1 PAL to the present", 417),
    Printed("9.4", "9", "CO2", "min", PERMO_CARBONIFEROUS, 3.95, 4.05,
            "minimum Permo-Carboniferous pCO2 ~4.0 PAL", 421),
    Printed("12.1", "12", "d34S", "amplitude", ALL, 8.5, 9.5, "the smallest amplitude of d34S variation of ~9 permil", 427),
)


# The defaults at the freeze (fe6b273), R1(a)'s printed product. Every frozen case is built on this pinned
# reading, so a case named here means what it meant when scored, whatever the reconstruction default
# (R1(b), the quotient, since CP-R24). "run 1" is the product; "run 1 R1(b)" the quotient.
FROZEN = replace(m.FAITHFUL, anox="printed", spinup_sun="held", isotopes="steady", nfix_units="concentrations",
                 forcing_source="fig2", ocdeg_taper=False, t_amend="atm", **m.R5A)


def cases() -> dict[str, tuple[str, m.Reading]]:
    """Every case scored: name -> (the run whose targets apply, reading)."""
    F = FROZEN
    out = {"run 1": ("1", F)}
    for label, kw in (("R1(b)", {"anox": "quotient"}), ("R3(a)", {"t_amend": "offset"}),
                      ("R3(a')", {"t_amend": "offset_exact"}), ("R3(c)", {"t_amend": "s0"}),
                      ("R3(d)", {"t_amend": "greenhouse"}), ("R4(b)", {"spinup_sun": "evolving"}),
                      ("R5(b)", {"forcing_steps": "linear"}), ("R7(b)", {"cpland_ages": m.R7_STEP}),
                      ("R8(b)", {"isotopes": "sources"}), ("R9(b)", {"nfix": "cutoff"}),
                      ("R10(b)", {"db_cap": True}), ("R12(b)", {"w_plateau": "text"}),
                      ("R13(b)", {"b_today": "rescaled"})):
        out[f"run 1 {label}"] = ("1", replace(F, name=f"run 1 {label}", **kw))
    for name, r in m.controls(F).items():
        out[f"null {name}"] = ("1", r)
    runs = {key: replace(r, anox=F.anox, spinup_sun=F.spinup_sun, isotopes=F.isotopes, nfix_units=F.nfix_units,
                         forcing_source=F.forcing_source, ocdeg_taper=F.ocdeg_taper, t_amend=F.t_amend, **m.R5A)
            for key, r in m.RUNS.items()}
    runs["11"] = replace(runs["11"], j_o2_marine=0.0, j_o2_land=m.J_O2)  # R15(a), the default at the freeze
    for key, r in runs.items():
        if key == "1":
            continue
        out[f"run {key}"] = (key, r)
        out[f"run {key} R1(b)"] = (key, replace(r, name=f"{r.name} R1(b)", anox="quotient"))
    out["run 2 R14(b)"] = ("2", replace(runs["2"], name="run 2 R14(b)", cp_law="printed"))
    out["run 2+3 R14(b)"] = ("2+3", replace(runs["2+3"], name="runs 2+3 R14(b)", cp_law="printed"))
    out["run 11 R15(b)"] = ("11", replace(runs["11"], name="run 11 R15(b)", j_o2_marine=0.0, j_o2_land=0.0))
    for key in ("4", "5"):
        out[f"run {key} R16(b)"] = (key, replace(runs[key], name=f"run {key} R16(b)", o2_ppm="mixing"))
    return out


def _series(rows: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A figure curve as a function of age: duplicate ages averaged, ascending."""
    a, inv = np.unique(np.round(rows[:, 0], 6), return_inverse=True)
    return a, np.bincount(inv, weights=rows[:, 1]) / np.bincount(inv)


def drawing_precision(figs: dict) -> dict[str, float]:
    """RMS difference between the copies of each repeated baseline, on whole Ma both copies cover."""
    out = {}
    for q, keys in REPEATS.items():
        rms = []
        for i, k1 in enumerate(keys):
            for k2 in keys[i + 1:]:
                (a1, v1), (a2, v2) = _series(figs[k1]), _series(figs[k2])
                g = np.arange(math.ceil(max(a1[0], a2[0])), math.floor(min(a1[-1], a2[-1])) + 1)
                rms.append(float(np.sqrt(np.mean((np.interp(g, a1, v1) - np.interp(g, a2, v2)) ** 2))))
        out[q] = float(np.median(rms))
    return out


def model_at(out: dict, quantity: str, ages: np.ndarray) -> np.ndarray:
    return np.interp(ages, out["age"][::-1], QUANTITY[quantity](out)[::-1])


def figure_score(out: dict, reading: m.Reading, panel: str, curve: str, quantity: str, rows: np.ndarray,
                 precision: float, masked: bool = False) -> dict:
    keep = (rows[:, 2] == 0) | (quantity == "Corg_land")
    if masked:
        for old, young in R7_MASK:
            keep &= ~((rows[:, 0] <= old) & (rows[:, 0] >= young))
    if out["depleted"] is not None:
        keep &= rows[:, 0] > out["depleted"]["age"]
    ages, fig = rows[keep, 0], rows[keep, 1]
    row = {"n": int(keep.sum()), "precision": precision, "range": float(np.ptp(rows[:, 1]))}
    if not len(ages):
        return row | {"status": "missing: the run stopped before every observed point"}
    r = model_at(out, quantity, ages) - fig
    i = int(np.argmax(np.abs(r)))
    rms = float(np.sqrt(np.mean(r ** 2)))
    row |= {"rms": rms, "mean": float(r.mean()), "max_abs": float(abs(r[i])), "age_at_max": float(ages[i]),
            "rms_offset_removed": float(np.sqrt(np.mean((r - r.mean()) ** 2))), "rms_of_range": rms / row["range"],
            "status": "within drawing precision" if rms <= 2 * precision else "beyond drawing precision"}
    if out["depleted"] is not None:
        row["status"] += f"; scored only before {out['depleted']['age']:.2f} Ma"
    if (panel, curve) in CALIBRATED and not masked and reading.cpland_ages == m.FAITHFUL.cpland_ages:
        row["status"] = "calibrated on (R7(a))"
    return row


def _window(out: dict, quantity: str, window: tuple) -> tuple[np.ndarray, np.ndarray]:
    old, young = window
    sel = (out["age"] <= old) & (out["age"] >= young)
    return out["age"][sel], QUANTITY[quantity](out)[sel]


def printed_statistic(out: dict, p: Printed, baseline: dict | None = None) -> float | tuple[float, float]:
    if p.stat == "at":
        return float(model_at(out, p.quantity, np.array([p.window]))[0])
    if p.stat == "drop":
        _, a = _window(out, p.quantity, p.window[0])
        _, b = _window(out, p.quantity, p.window[1])
        return float(a.max() - b.min())
    ages, v = _window(out, p.quantity, p.window)
    if p.stat == "mean":
        return float(v.mean())
    if p.stat in ("max", "min"):
        return float(v.max() if p.stat == "max" else v.min())
    if p.stat in ("argmax", "argmin"):
        return float(ages[np.argmax(v) if p.stat == "argmax" else np.argmin(v)])
    if p.stat == "range":
        return float(v.min()), float(v.max())
    if p.stat == "amplitude":
        return float(v.max() - v.min())
    if p.stat == "below_present":
        return float(v.min() - model_at(out, p.quantity, np.array([0.0]))[0])
    if p.stat == "above_baseline":
        return float(v.max() - _window(baseline, p.quantity, p.window)[1].max())
    raise ValueError(p.stat)


# the figure curve behind each printed quantity, with the map from its axis to the model's units
FIGURE_FOR_PRINTED = {
    ("1", "O2"): ("fig3a", "run 1", "O", 1.0, 0.0), ("2", "O2"): ("fig3a", "run 2", "O", 1.0, 0.0),
    ("3", "O2"): ("fig3a", "run 3", "O", 1.0, 0.0), ("4", "O2"): ("fig3b", "run 4", "O", 1.0, 0.0),
    ("6", "O2"): ("fig3c", "run 6", "O", 1.0, 0.0), ("7", "O2"): ("fig3c", "run 7", "O", 1.0, 0.0),
    ("9", "O2"): ("fig3a", "run 9", "O", 1.0, 0.0),
    ("1", "T"): ("fig5", "run 1", "T", 1.0, 273.15), ("7", "T"): ("fig5", "run 7", "T", 1.0, 273.15),
    ("1", "S"): ("fig6b", "run 1", "S", 1.0 / SO4_PRESENT, 0.0),
    ("1", "CAL"): ("fig6c", "run 1", "CAL", 1.0 / CA_PRESENT, 0.0),
    ("2", "CAL"): ("fig6c", "run 2", "CAL", 1.0 / CA_PRESENT, 0.0),
    ("1", "d34S"): ("fig9", "run 1", "dS", 1.0, 0.0), ("12", "d34S"): ("fig9", "run 12", "dS", 1.0, 0.0),
}
MODEL_FIELDS = ("O", "A", "T", "P", "N", "S", "CAL", "locb", "mocb", "d_mccb", "dS")


def figure_as_output(figs: dict, p: Printed) -> tuple[dict, bool] | None:
    """The figure curve behind a printed value, sampled at whole Ma like a model run, and whether it
    covers the check's window (to 1 Myr)."""
    src = FIGURE_FOR_PRINTED.get((p.run, p.quantity))
    if src is None:
        return None
    panel, curve, field, scale, shift = src
    a, v = _series(figs[(panel, curve)])
    out = {k: np.zeros(551) for k in MODEL_FIELDS} | {"age": np.arange(550.0, -1.0, -1.0), "depleted": None}
    out[field] = np.interp(out["age"], a, v) * scale + shift
    w = p.window
    old, young = ((w, w) if p.stat == "at" else (w[0][0], w[1][1]) if p.stat == "drop" else w)
    return out, bool(a[0] <= young + 1.0 and a[-1] >= old - 1.0)


def printed_score(out: dict, p: Printed, baseline: dict | None = None) -> dict:
    if out["depleted"] is not None and out["depleted"]["age"] >= p.window_young():
        return {"model": None, "status": f"missing: the run stopped at {out['depleted']['age']:.2f} Ma"}
    v = printed_statistic(out, p, baseline)
    if isinstance(v, tuple):
        ok = v[0] >= p.lo and v[1] < p.hi
        dist = max(p.lo - v[0], v[1] - p.hi, 0.0)
        return {"model": f"{v[0]:.4g} to {v[1]:.4g}", "status": "agrees" if ok else "differs", "distance": dist}
    ok = p.lo <= v < p.hi
    dist = 0.0 if ok else (p.lo - v if v < p.lo else v - p.hi)
    return {"model": f"{v:.4g}", "status": "agrees" if ok else "differs", "distance": dist}


def score(selected: dict[str, tuple[str, m.Reading]] | None = None) -> tuple[list[dict], list[dict], dict]:
    """Run every case and score it. Returns figure rows, printed rows and the run-1 residuals."""
    figs = vec.read_figures()
    prec = drawing_precision(figs)
    selected = cases() if selected is None else selected
    fig_rows, printed_rows, residuals = [], [], {}
    baselines: dict[str, dict] = {}  # run 1 under each anoxia reading, for "above the baseline"
    for name, (run, reading) in selected.items():
        out = m.run(reading)
        if run == "1" and reading == replace(FROZEN, name=reading.name, anox=reading.anox):
            baselines.setdefault(reading.anox, out)
        for panel, curve, target_run, q in FIGURE_TARGETS:
            if target_run != run:
                continue
            rows = figs[(panel, curve)]
            repeated = q in prec and panel in {p for p, _ in REPEATS[q]}
            precision = prec[q] if repeated else 0.5 * UNITS_PER_PT["fig6a NO3" if q == "NO3" else panel]
            supports = (("masked", True), ("full", False)) if (panel, curve) in CALIBRATED else (("all", False),)
            for support, masked in supports:
                row = figure_score(out, reading, panel, curve, q, rows, precision, masked)
                fig_rows.append({"case": name, "run": run, "panel": panel, "curve": curve, "quantity": q,
                                 "support": support} | row)
            if name == "run 1":
                residuals[(panel, curve)] = (rows, model_at(out, q, rows[:, 0]))
        for p in PRINTED:
            if p.run != run:
                continue
            row = {"case": name, "check": p.id, "quantity": p.quantity, "statistic": p.stat,
                   "interval": f"[{p.lo:g}, {p.hi:g})", "quote": p.quote, "page": p.page}
            row |= printed_score(out, p, baselines.get(reading.anox))
            fig = figure_as_output(figs, p)
            if fig is not None:
                f = printed_score(fig[0], p)
                row |= {"figure": f["model"], "figure_status": f["status"], "figure_covers_window": fig[1]}
                if isinstance(printed_statistic(fig[0], p), float) and row.get("model") is not None \
                        and not isinstance(printed_statistic(out, p, baselines.get(reading.anox)), tuple):
                    row["model_minus_figure"] = (printed_statistic(out, p, baselines.get(reading.anox))
                                                 - printed_statistic(fig[0], p))
            printed_rows.append(row)
    return fig_rows, printed_rows, residuals


def write(fig_rows: list[dict], printed_rows: list[dict], residuals: dict, out_dir: Path = OUT_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in (("figure_scores.csv", fig_rows), ("printed_scores.csv", printed_rows)):
        keys = list(dict.fromkeys(k for r in rows for k in r))
        with open(out_dir / name, "w", newline="") as f:
            w = csv.DictWriter(f, keys, lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    with open(out_dir / "run1_residuals.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["panel", "curve", "age_Ma", "figure", "model", "residual", "on_edge"])
        for (panel, curve), (rows, model) in residuals.items():
            for (a, v, e), mv in zip(rows, model):
                w.writerow([panel, curve, f"{a:.4f}", f"{v:.5f}", f"{mv:.5f}", f"{mv - v:.5f}", int(e)])


if __name__ == "__main__":
    write(*score())
    print(OUT_DIR)
