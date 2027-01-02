"""Rebuild the one-realm figure and self-contained comparison viewer from public tables."""

import csv
import json
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DIR = Path("models/cronus/release")
BLUE, RUST, INK, GREY = "#006c72", "#bb481f", "#182f36", "#4b636b"
DATA = DIR / "results"


def read(file, run="test"):
    with (DATA / run / f"{file}.csv").open() as f:
        return list(csv.DictReader(f))


def decorate(ax):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, labelsize=10, pad=6)
    ax.grid(axis="x", color="#d5dfdc", lw=0.65)
    ax.set_axisbelow(True)


def dots(ax, x, y, lo, hi, c, marker):
    ax.errorbar(
        x,
        y,
        xerr=[[x - lo], [hi - x]],
        color=c,
        marker=marker,
        markersize=5,
        capsize=2.5,
        lw=1.4,
        zorder=3,
    )


def summary(path):
    """Keep biological contrasts separate from identification performance."""
    fig = plt.figure(figsize=(8.25, 8.15))
    fig.text(
        0.03, 0.966, "Who survives, and what gets preserved?", fontsize=18, weight="bold", va="top"
    )
    fig.text(
        0.03,
        0.915,
        "A    Dominant removals compared with rare removals",
        weight="bold",
        fontsize=12,
        va="top",
    )
    fig.text(0.03, 0.88, "Change in percentage points across 9,600 matched communities", color=GREY)
    history = read("histories")
    ax = fig.add_axes((0.32, 0.615, 0.645, 0.202))
    decorate(ax)
    ax.set_xlim(-6.7, 5.75)
    ax.set_xticks(np.arange(-6, 6, 2))
    ax.axvline(0, color=GREY, lw=1.2)
    ax.set_yticks(
        [2, 1, 0],
        [
            "Focal deaths\nby 2 Myr",
            "Sparse sightings\nby 2 Myr",
            "Half the loss regained\nby 16 Myr",
        ],
    )
    ax.set_ylim(-0.48, 2.48)
    for model, offset, marker, color in [("release", 0.14, "o", BLUE), ("count", -0.14, "s", RUST)]:
        for i, metric in enumerate(["focal_dead", "focal_seen", "recovered"]):
            (row,) = [
                r
                for r in history
                if r["model"] == model and r["arm"] == "dominant-rare" and r["metric"] == metric
            ]
            x, lo, hi = [100 * float(row[k]) for k in ("mean", "low", "high")]
            y = 2 - i + offset
            dots(ax, x, y, lo, hi, color, marker)
            ax.text(
                hi + 0.17, y, f"{x:+.2f}".replace("-", "−"), va="center", fontsize=9, color=color
            )
    fig.text(0.32, 0.84, "●  Resource release", color=BLUE, weight="bold")
    fig.text(0.633, 0.84, "■  Count response", color=RUST, weight="bold")
    fig.text(
        0.03,
        0.532,
        "B    Detecting release against simple diversity dependence",
        weight="bold",
        fontsize=12,
    )
    fig.text(
        0.03,
        0.498,
        "Percentage of release cases correctly identified with the fixed rule",
        color=GREY,
    )
    ax = fig.add_axes((0.32, 0.157, 0.645, 0.267))
    decorate(ax)
    ax.set_ylim(-0.48, 4.48)
    ax.set_xlim(0, 108)
    ax.set_yticks(
        range(4, -1, -1),
        [
            "Sparse ranges · 4 Myr",
            "Sparse ranges · 1 Myr",
            "Sparse + repeats",
            "Dense + repeats",
            "Complete ranges · 4 Myr",
        ],
    )
    ax.set_xticks(range(0, 101, 20))
    pairs = read("pairwise")
    first, second = "#36559d", "#88467c"
    for layout, size, off, color, mk in [
        ("single", "1", 0.14, first, "o"),
        ("both", "8", -0.14, second, "s"),
    ]:
        for i, tier in enumerate(["sparse4", "sparse1", "sparse_repeat", "dense_repeat", "full4"]):
            (row,) = [
                r
                for r in pairs
                if r["tier"] == tier
                and r["layout"] == layout
                and r["method"] == "linear"
                and r["rival"] == "count"
                and r["units"] == size
            ]
            x, lo, hi = [100 * float(row[k]) for k in ("sensitivity", "sens_low", "sens_high")]
            dots(ax, x, 4 - i + off, lo, hi, color, mk)
            ax.text(hi + 1.45, 4 - i + off, f"{x:.1f}", va="center", fontsize=9, color=color)
    fig.text(0.32, 0.454, "●  One random loss", color=first, weight="bold")
    fig.text(0.633, 0.454, "■  Eight selective pairs", color=second, weight="bold")
    fig.text(
        0.03,
        0.077,
        "B changes both replication and treatment. False release calls range from 0 to 5.5%.",
        color=GREY,
        fontsize=9.5,
    )
    fig.text(
        0.03,
        0.049,
        "Whiskers show 95% Monte Carlo intervals. The two panels use separate legends.",
        color=GREY,
        fontsize=9.5,
    )
    fig.savefig(path, dpi=190, metadata={"Software": None})
    plt.close(fig)


def viewer(path):
    """All base designs and preservation challenges with both decision rules."""
    data = {}
    for run in ("test", "dip", "weak", "tails", "equal"):
        for row in read("specificity", run):
            key = "|".join(
                [run, row["layout"], row["units"], row["method"], row["tier"], row["rule"]]
            )
            if key not in data:
                data[key] = {
                    "n": int(row["n"]),
                    "hit": [float(row[k]) for k in ("sensitivity", "sens_low", "sens_high")],
                }
            data[key][row["rival"]] = [
                float(row[k]) for k in ("false_positive", "fp_low", "fp_high")
            ]
    template = (DIR / "viewer.html.in").read_text()
    encoded = json.dumps(data, separators=(",", ":")).replace("]},", "]},\n")
    path.write_text(template.replace("/*MEASUREMENTS*/", encoded))


if __name__ == "__main__":
    with plt.rc_context(
        {
            "font.size": 10,
            "text.color": INK,
            "xtick.color": GREY,
            "ytick.color": INK,
            "font.family": "DejaVu Sans",
        }
    ):
        summary(DIR / "finding.png")
    viewer(DIR / "index.html")
