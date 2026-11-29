"""The main GEOCARB I runs against Berner's (1991) Figs 20 and 18.

    uv run python -m terra_prisca.carbon_cycle.figures_geocarb1991 [outdir]

Writes geocarb1991_summary.png and geocarb1991_summary.csv: RCO2 and organic
burial F_bg at 1-Myr steps on my forcing traces, for the exact shot under the
primary readings, the identity start, rocks frozen at Table 1, frozen rocks
with delta_o held at 1.0 permil (Fig. 15's setting) and, for RCO2 only, the
forcing-ratio control. All 58 digitised Fig. 20 markers and all 58 Fig. 18
standard-curve markers are drawn as points at their measured ages, including
the three endpoints just outside the 0-570 Ma domain the scores use (GC-R112);
nothing is interpolated between them.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import geocarb1991 as g
from . import geocarb1991_checks as ck
from . import geocarb1991_fidelity as fid

# Fixed categorical order (validated: dataviz palette, light surface).
STYLE = {
    "exact shot, primary readings": ("#2a78d6", "-"),
    "identity start": ("#eb6834", "-"),
    "rocks frozen at Table 1": ("#1baf7a", "-"),
    "forcing ratio (control)": ("#eda100", "--"),
    "frozen rocks, delta_o held at 1.0": ("#e87ba4", ":"),
}
INK, GRID = "#222222", "#dddddd"


def series(source: str = "claude") -> tuple[np.ndarray, dict]:
    F = fid.forcings(source=source)
    R = g.Readings()
    runs = {"exact shot, primary readings": g.run(F, R, g.shoot(F, R).start),
            "identity start": g.run(F, R, g.IDENTITY_START),
            "rocks frozen at Table 1": g.table1_control(F, R),
            "frozen rocks, delta_o held at 1.0": g.table1_control(ck.held_delta_o(F, g.DELTA_O0), R)}
    ages = runs["identity start"].ages
    out = {lab: (r.rco2, r.series("F_bg")) for lab, r in runs.items()}
    fo = fid.forcing_only(F, R)(ages)
    out["forcing ratio (control)"] = (np.array([g.rco2(a, fb, R.mix, R.fert) for a, fb in zip(ages, fo)]), None)
    return ages, {lab: out[lab] for lab in STYLE}


def markers(name: str) -> tuple[np.ndarray, np.ndarray]:
    rows = fid.read_trace(name, "claude")
    return np.array([float(r["age_Ma"]) for r in rows]), np.array([float(r["value"]) for r in rows])


def main(outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    ages, curves = series()
    a20, v20 = markers("fig20_rco2")
    a18, v18 = markers("fig18_F_bg_standard")

    fig, (top, bot) = plt.subplots(2, 1, figsize=(7.4, 8.2), sharex=True)
    for lab, (rco2, fbg) in curves.items():
        colour, dash = STYLE[lab]
        shown = lab.replace("delta_o held at 1.0", "$\\delta_o$ held at 1.0‰")
        top.plot(ages, rco2, color=colour, ls=dash, lw=1.6, label=shown)
        if fbg is not None:
            bot.plot(ages, fbg, color=colour, ls=dash, lw=1.6, label=shown)
    for ax, x, y in ((top, a20, v20), (bot, a18, v18)):
        ax.plot(x, y, "o", ms=4.5, mfc="white", mec=INK, mew=1.0, label="Berner (1991), digitised", zorder=5)
        ax.grid(color=GRID, lw=0.6)
        ax.tick_params(labelsize=8, colors=INK)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    top.set_yscale("log")
    top.set_yticks([0.5, 1, 2, 5, 10, 20], ["0.5", "1", "2", "5", "10", "20"])
    top.set_ylim(0.4, 30)
    top.set_ylabel("RCO$_2$ (CO$_2$ relative to today)", fontsize=9, color=INK)
    top.set_title("a. RCO$_2$; circles are Fig. 20", fontsize=9, loc="left", color=INK)
    top.legend(fontsize=7.5, frameon=False, loc="upper right")
    bot.set_ylabel("Organic-carbon burial F$_{bg}$ (10$^{18}$ mol Myr$^{-1}$)", fontsize=9, color=INK)
    bot.set_title("b. Organic burial, same runs; circles are Fig. 18's standard curve", fontsize=9,
                  loc="left", color=INK)
    bot.set_xlim(575, -5)
    bot.set_xlabel("Age (Ma)", fontsize=9, color=INK)
    fig.suptitle("GEOCARB I (Berner 1991), reconstructed on the digitised forcings", fontsize=10, color=INK)
    fig.tight_layout()
    fig.savefig(outdir / "geocarb1991_summary.png", dpi=120, metadata={"Software": None})
    plt.close(fig)

    with (outdir / "geocarb1991_summary.csv").open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        labs = list(curves)
        w.writerow(["age_Ma", *(f"RCO2: {lab}" for lab in labs),
                    *(f"F_bg: {lab}" for lab in labs if curves[lab][1] is not None)])
        for i, a in enumerate(ages):
            w.writerow([f"{a:g}", *(f"{curves[lab][0][i]:.5g}" for lab in labs),
                        *(f"{curves[lab][1][i]:.5g}" for lab in labs if curves[lab][1] is not None)])


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("models/carbon_cycle/figures"))
