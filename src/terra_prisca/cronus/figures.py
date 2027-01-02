"""Draw the summary figure from the committed tables in models/cronus/results/.

    uv run python -m terra_prisca.cronus.figures
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RES, FIG = Path("models/cronus/results"), Path("models/cronus/figures")
BLUE, RED, GREY = "#1f6f8b", "#c8321e", "#6B6B6B"
STYLE = {"font.size": 10, "axes.titlesize": 11, "axes.labelsize": 11, "xtick.labelsize": 9, "ytick.labelsize": 9,
         "legend.fontsize": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left"}


def draw():
    fig, ax = plt.subplots(2, 2, figsize=(6.6, 6.3), layout="constrained")
    a, b, c, d = ax.flat

    # Biosphere fullness against feedback, without external shocks
    r = pd.read_csv(RES / "regimes.csv")
    r = r[~r.external_shocks].groupby("g").mean_fullness.agg(["mean", "min", "max"])
    g = np.linspace(-3.1, 3.1, 400)
    a.plot(g, np.where(g < -1, 1 / np.maximum(-g, 1), 1), color=GREY, lw=1.5, zorder=1)
    a.errorbar(r.index, r["mean"], [r["mean"] - r["min"], r["max"] - r["mean"]], fmt="o", ms=4.5, color=BLUE, lw=1)
    a.text(-1.55, 0.44, "1/|g|", color=GREY)
    a.set(ylim=(0, 1.15), xlim=(-3.3, 3.3), ylabel="Relative populations",
          xlabel="Biotic feedback, g", xticks=range(-3, 4), title="Pilot without external shocks")
    for x, t in ((-2, "Medea"), (0, "Cronus"), (2, "Gaia")):
        a.text(x, 0.06, t, ha="center")

    # The real record against worlds that resemble it
    n = pd.read_csv(RES / "genus_curve.csv")
    b.fill_between(n.boundary_ma, n.q025, n.q975, color=BLUE, alpha=0.18, lw=0)
    b.fill_between(n.boundary_ma, n.q25, n.q75, color=BLUE, alpha=0.35, lw=0)
    b.plot(n.boundary_ma, n.genera, color=RED, lw=1.8)
    b.set_yscale("log")
    b.set(xlim=(485, 0), ylim=(25, 9000), yticks=[100, 300, 1000, 3000], yticklabels=["100", "300", "1k", "3k"],
          xticks=[400, 300, 200, 100, 0], xlabel="Million years ago", ylabel="Marine genera",
          title="Real record against model")
    b.minorticks_off()
    b.text(470, 5600, "Sepkoski's genera", color=RED)
    b.text(470, 32, "similar worlds (50%, 95%)", color=BLUE)

    # What the real record says about feedback
    h = pd.read_csv(RES / "feedback_density.csv")
    bins = np.append(h.g_low, h.g_high.iloc[-1])
    c.stairs(h.posterior, bins, fill=True, color=RED, alpha=0.35)
    c.stairs(h.prior, bins, color=GREY, lw=1.8, ls="--")
    c.set(ylim=(0, 0.36), xlabel="Biotic feedback, g", ylabel="Probability density", xticks=range(-3, 4),
          title="Pilot weights for feedback")
    c.text(-2.9, 0.325, "after matching fossil ranges", color="#a32413")
    c.text(-2.9, 0.295, "retained draws (dashed)", color=GREY)

    # Which evidence would settle it
    e = pd.read_csv(RES / "evidence.csv")
    names = ["Fossil ranges", "Perfect\nfossil ranges", "Fossil ranges +\nstress proxy"]
    for p, col, mk, off, lab in (("g", RED, "o", 0.14, "feedback, g"), ("c", BLUE, "s", -0.14, "coupling, c")):
        v = e[e.parameter == p]
        d.errorbar(v.r2, np.arange(3)[::-1] + off, xerr=[v.r2 - v.low, v.high - v.r2], fmt=mk, color=col,
                   ms=6, lw=1.4, label=lab)
    d.set(yticks=[2, 1, 0], yticklabels=names, xlim=(0, 1), ylim=(-0.6, 2.9),
          xlabel="Variance recovered (R²)", title="Prediction in simulations")
    d.grid(axis="x", color="#e2e2e2", lw=0.7)
    d.set_axisbelow(True)
    d.legend(loc="upper right", frameon=False, handletextpad=0.3)
    for x, letter in zip(ax.flat, "abcd"):
        x.text(-0.2, 1.02, letter, transform=x.transAxes, fontweight="bold", fontsize=12)
    return fig


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(STYLE):
        draw().savefig(FIG / "cronus_summary.png", dpi=200, metadata={"Software": None})
