"""Make the reader's figure from published decision totals and measured proxy errors."""

from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle

PAGE = Path(__file__).resolve().parent
OUT = PAGE / "results"
INK, MUTED, LINE = "#142f38", "#47636c", "#d9e3df"
BLUE, RUST, PLUM = "#006c72", "#ad431b", "#654690"


def text(fig, x, y, label, size=10, color=INK, weight="normal"):
    fig.text(x, y, label, ha="left", va="top", weight=weight, color=color, fontsize=size)


def lines(ax, x, y, c, marker, label):
    ax.plot(x, y, label=label, lw=2.0, color=c, marker=marker, ms=5.5, clip_on=False, zorder=3)


def prepare(ax):
    ax.spines[:].set_visible(False)
    ax.set_yticks([0, 20, 40, 60, 80, 100], ["0%", "20", "40", "60", "80", "100%"])
    ax.set_ylim(0, 100)
    ax.tick_params(length=0, pad=6, labelsize=9, colors=MUTED)
    ax.grid(axis="y", color=LINE, lw=0.7)
    ax.axhline(80, color=MUTED, lw=1, ls=(0, (4, 4)), zorder=2)


def legend(ax):
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(-0.04, 1.04),
        frameon=False,
        fontsize=8.8,
        borderaxespad=0,
        labelcolor=INK,
        handlelength=1.6,
    )


def figure(path):
    x = pd.read_csv(OUT / "calls.csv").merge(pd.read_csv(OUT / "cases.csv"), on="id")
    x = x[(x.pairs == 8) & (x.family == "precision")]
    x["power"] = 100 * x.calls_release / x.studies
    sub = x[(x.series == "main-3840") & (x.depth == 8) & (x.a <= 0.5) & (x.e <= 0.2)]
    ins = pd.read_csv(OUT / "main-3840-instruments.csv")
    ins = ins[ins.kind == "sd"].set_index(["instrument", "level"])["error_rms"]
    z = sub.pivot(index="a", columns="e", values="power")
    ok = sub.pivot(index="a", columns="e", values="rectangle")
    timing = pd.read_csv(OUT / "timing.csv")
    fig = plt.figure(figsize=(9.0, 9.4), facecolor="white")
    text(fig, 0.04, 0.97, "How precise must the fossil record be?", 20, weight="bold")
    text(
        fig,
        0.04,
        0.927,
        "Eight matched pairs of synthetic crises   /   Survival after two million years",
        11,
        MUTED,
    )
    text(fig, 0.04, 0.873, "A    Percentage of release cases identified", 13, weight="bold")
    text(
        fig,
        0.04,
        0.843,
        "3,840 species per community, 768 focal survivors at the shock, survey depth 8.",
        10,
        MUTED,
    )
    ax = fig.add_axes((0.174, 0.494, 0.77, 0.322))
    cmap = LinearSegmentedColormap.from_list(
        "surface", ["#f8ead5", "#eee6cf", "#c5e5dc", "#61b7af", "#126b74", "#004b52"]
    )
    norm = Normalize(25, 100)
    ax.imshow(z, cmap=cmap, norm=norm, origin="lower", aspect="auto")
    for i, a in enumerate(z.index):
        for j, e in enumerate(z.columns):
            v = z.loc[a, e]
            ax.text(
                j,
                i,
                f"{v:.1f}",
                ha="center",
                va="center",
                fontsize=9.4,
                color="white" if v >= 80 else INK,
                weight="bold" if ok.loc[a, e] else "normal",
            )
    ax.set_xticks(range(len(z.columns)), [f"{100 * ins['effort', e]:.1f}" for e in z.columns])
    ax.set_yticks(range(len(z.index)), [f"{100 * ins['abundance', a]:.1f}" for a in z.index])
    ax.set_xticks(np.arange(0.5, len(z.columns) - 0.5), minor=True)
    ax.set_yticks(np.arange(0.5, len(z.index) - 0.5), minor=True)
    ax.grid(which="minor", color="white", alpha=0.7, lw=0.7)
    ax.tick_params(which="both", length=0, pad=6, colors=MUTED, labelsize=9.3)
    ax.spines[:].set_visible(False)
    edge = np.r_[-0.5, ok.to_numpy().sum(axis=1) - 0.5]
    for i in range(len(z.index)):
        ax.plot([edge[i + 1], edge[i + 1]], [i - 0.5, i + 0.5], color=INK, lw=2.25, clip_on=False)
        if i:
            ax.plot([edge[i], edge[i + 1]], [i - 0.5, i - 0.5], color=INK, lw=2.25)
    ax.add_patch(
        Rectangle(
            (z.columns.get_loc(0.05) - 0.45, z.index.get_loc(0.2) - 0.425),
            0.90,
            0.85,
            fill=False,
            edgecolor="#ffcf64",
            lw=2,
        )
    )
    ax.set_xlabel("Relative error in sampling effort (%)", labelpad=8, color=INK, fontsize=10)
    ax.set_ylabel(
        "Error in the fraction released\n(percentage points)", labelpad=10, color=INK, fontsize=10
    )
    text(
        fig,
        0.04,
        0.422,
        "Bold cells passed every test, including tighter error limits. Errors are root mean square.",
        9.5,
        MUTED,
    )
    text(
        fig,
        0.04,
        0.398,
        "The gold box marks the approximately 4-point and 5% errors used below.",
        9.5,
        MUTED,
    )
    text(fig, 0.04, 0.348, "B    Scaling the study", 12.8, weight="bold")
    text(fig, 0.53, 0.348, "C    Mixing in older finds", 12.8, weight="bold")
    left = fig.add_axes((0.101, 0.105, 0.333, 0.153))
    right = fig.add_axes((0.596, 0.105, 0.348, 0.153))
    for a in (left, right):
        prepare(a)

    def powers(ds):
        return [
            x[
                (x.series == f"main-{k}") & (x.depth == m) & (x.a == 0.2) & (x.e == 0.05)
            ].power.item()
            for k, m in zip((240, 960, 3840), ds, strict=True)
        ]

    lines(left, [0, 1, 2], powers((8, 8, 8)), BLUE, "o", "Fixed depth per species")
    lines(left, [0, 1, 2], powers((8, 2, 0.5)), RUST, "s", "Fixed collection budget")
    left.set_xticks([0, 1, 2], ["240", "960", "3,840"])
    left.set_xlabel("Starting species", labelpad=7, color=INK, fontsize=10)
    for b, c, marker, label in [
        (0, BLUE, "o", "No systematic bias"),
        (0.05, PLUM, "s", "Effort ratio 5% too high"),
    ]:
        sel = timing[(timing.a == 0.2) & (timing.bias == b) & (timing.fraction <= 0.3)]
        lines(right, 100 * sel.fraction, 100 * sel.calls_release / sel.studies, c, marker, label)
    right.set_xticks([0, 5, 10, 15, 20, 25, 30])
    right.set_xlabel("Earlier sampling opportunity (%)", labelpad=7, color=INK, fontsize=10)
    legend(left)
    legend(right)
    text(
        fig,
        0.04,
        0.031,
        "B and C show sensitivity. Dashed lines mark 80%. C uses a fresh set of 4,096 studies.",
        9.5,
        MUTED,
    )
    fig.savefig(path, dpi=195, metadata={"Software": "Terra Prisca"})
    plt.close(fig)


if __name__ == "__main__":
    figure(PAGE / "precision.png")
