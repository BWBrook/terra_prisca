"""COPSE run 1 against the paper's own drawing of it, quantity by quantity.

    uv run python -m terra_prisca.carbon_cycle.figures_copse2004 [outdir]

Writes copse2004_summary.png and copse2004_summary.csv: the baseline (run 1) under R1(b), the
quotient anoxia law and the reconstruction default since CP-R24, and under R1(a), Table 5's printed
product, at each whole Ma, beside the curve the paper draws for it (Figs 3A, 5, 6A-C, 7B, 8A and 9, as
extracted). The other readings are the defaults. Grey bands mark the R7(a) calibration mask on the
burial panels.
"""

from __future__ import annotations

import csv
import sys
from dataclasses import replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from . import copse2004 as m
from . import copse2004_fidelity as fid
from . import copse2004_vector as vec

# Fixed categorical order (validated: dataviz palette, light surface), as in the GEOCARB I summary.
MODEL = {"run 1, R1(a) printed product": "#2a78d6", "run 1, R1(b) quotient (default)": "#eb6834"}
INK, GRID, BAND = "#222222", "#dddddd", "#eeeeee"
PANELS = (
    ("fig3a", "run 1", "O2", "a. O$_2$ (PAL), Fig. 3A"),
    ("fig5", "run 1", "T", "b. temperature (°C), Fig. 5"),
    ("fig6a", "P run 1", "PO4", "c. phosphate (µmol/kg), Fig. 6A"),
    ("fig6a", "N run 1", "NO3", "d. nitrate (µmol/kg), Fig. 6A"),
    ("fig6b", "run 1", "SO4", "e. sulfate (mmol/kg), Fig. 6B"),
    ("fig6c", "run 1", "Ca", "f. calcium (mmol/kg), Fig. 6C"),
    ("fig7b", "total", "Corg", "g. organic C burial (10$^{12}$ mol/yr), Fig. 7B"),
    ("fig7b", "land", "Corg_land", "h. land organic C burial (10$^{12}$ mol/yr), Fig. 7B"),
    ("fig8a", "run 1", "d13C", "i. δ$^{13}$C of new carbonate (‰), Fig. 8A"),
    ("fig9", "run 1", "d34S", "j. δ$^{34}$S of sulfate (‰), Fig. 9"),
)


def runs() -> dict[str, dict]:
    held = replace(m.FAITHFUL, spinup_sun="held", isotopes="steady", nfix_units="concentrations",
                   forcing_source="fig2", ocdeg_taper=False, t_amend="atm", **m.R5A)  # Tier 1's
    return {"run 1, R1(a) printed product": m.run(replace(held, anox="printed")),
            "run 1, R1(b) quotient (default)": m.run(replace(held, anox="quotient"))}


def main(outdir: Path = Path("models/carbon_cycle/figures")) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    figs = vec.read_figures()
    outs = runs()
    fig, axes = plt.subplots(5, 2, figsize=(9.0, 12.0), sharex=True)
    for ax, (panel, curve, q, title) in zip(axes.ravel(), PANELS):
        if q in ("Corg", "Corg_land"):
            for old, young in fid.R7_MASK:
                ax.axvspan(young, old, color=BAND, lw=0)
        a, v = fid._series(figs[(panel, curve)])
        ax.plot(a, v, color=INK, lw=2.2, label="as the paper draws it")
        for label, colour in MODEL.items():
            o = outs[label]
            shown = o["age"] <= m.SPINUP_END  # the spin-up is not drawn in the paper
            ax.plot(o["age"][shown], fid.QUANTITY[q](o)[shown], color=colour, lw=1.3, label=label)
        ax.set_title(title, fontsize=9, loc="left", color=INK)
        ax.grid(color=GRID, lw=0.6)
        ax.tick_params(labelsize=8, colors=INK)
        ax.set_xlim(550, 0)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    for ax in axes[-1]:
        ax.set_xlabel("age (Ma)", fontsize=9, color=INK)
    axes[0, 0].legend(fontsize=7.5, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(outdir / "copse2004_summary.png", dpi=120, metadata={"Software": None})
    with open(outdir / "copse2004_summary.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        quantities = [q for _, _, q, _ in PANELS]
        w.writerow(["case", "age_Ma", *quantities])
        for label, o in outs.items():
            cols = [fid.QUANTITY[q](o) for q in quantities]
            for i, age in enumerate(o["age"]):
                w.writerow([label, f"{age:g}", *(f"{c[i]:.5g}" for c in cols)])


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("models/carbon_cycle/figures"))
