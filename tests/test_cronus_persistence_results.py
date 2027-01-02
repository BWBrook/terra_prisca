"""Verify the public survival records without any local arrays or external data."""

import hashlib
import json
import runpy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import binom

from terra_prisca.cronus.persistence.design import (
    BASE,
    CASES,
    CHUNK,
    COLUMNS,
    GRID,
    PAIRS,
    SPLITS,
)
from terra_prisca.cronus.persistence.experiment import sources
from terra_prisca.cronus.persistence.mixing import identity

PAGE = Path("models/cronus/persistence")
OUT = PAGE / "results"


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def test_raw_receipts_and_immutable_sources():
    raw = json.loads((OUT / "receipt.json").read_text())
    supplementary = json.loads((OUT / "timing.json").read_text())
    assert raw["source"] == sources() and supplementary["source"] == identity()
    assert (PAGE / "SEAL.sha256").read_text().splitlines() == [
        raw["generation"] + "  generation.json",
        raw["predictions"] + "  predictions.json",
    ]
    assert (PAGE / "MIXING.sha256").read_text().strip() == supplementary[
        "anonymous"
    ] + "  anonymous.json"
    assert raw["base"] == BASE
    assert sum(g["paths"] for g in raw["design"].values()) == 1_376_256
    assert supplementary["paths"] == 393_216
    for name in OUT.glob("*.csv"):
        if name.name in ("cases.csv", "calls.csv", "zero.csv", "effects.csv"):
            continue
        assert digest(name) == (raw["tables"] | supplementary["tables"])[name.name]


@pytest.fixture(scope="module")
def matrices():
    cases = pd.read_csv(OUT / "cases.csv", keep_default_na=False)
    calls = pd.read_csv(OUT / "calls.csv")
    assert len(cases) == len(CASES) == 1225
    for i, r in enumerate(cases.itertuples()):
        assert r.id == i
        for name, value in vars(CASES[i]).items():
            assert getattr(r, name) == value
    assert not calls.duplicated(["series", "pairs", "id"]).any()
    return calls.merge(cases, on="id", validate="many_to_one")


def test_all_main_decisions_and_rectangles(matrices):
    d = matrices
    expected = {
        (f"{s}-{k}", n, j): parts * CHUNK // (n * (1 + (c.layout == "independent")))
        for s, k, parts in SPLITS
        for n in PAIRS
        for j, c in enumerate(CASES)
        if n != 32 or c.layout != "independent"
    }
    assert d.set_index(["series", "pairs", "id"]).studies.to_dict() == expected
    stops = d[[f"calls_{x}" for x in COLUMNS[1:]]].max(axis=1)
    n = d.studies
    # Recompute acceptance from exact binomial tail probabilities.
    prob = np.maximum(binom.sf(d.calls_release - 1, n, 0.8), binom.cdf(stops, n, 0.1))
    np.testing.assert_array_equal(d.joint, prob <= 0.05 / 102900)
    grid = d[(d.family == "precision") & (d.depth.isin(GRID))]
    assert len(grid) == 60 * 169
    for _, g in grid.groupby(["series", "pairs", "depth"]):
        raw = g.pivot(index="a", columns="e", values="joint").to_numpy()
        ok = g.pivot(index="a", columns="e", values="rectangle").to_numpy()
        np.testing.assert_array_equal(ok, np.minimum.accumulate(np.minimum.accumulate(raw, 0), 1))


def test_zero_margin_and_effects(matrices):
    zero = pd.read_csv(OUT / "zero.csv")
    key = ["series", "id", "pairs"]
    df = zero.merge(matrices, on=key, validate="one_to_one")
    assert len(df) == len(matrices) == len(zero)
    for name in COLUMNS:
        x, y = df["zero_" + name], df["calls_" + name]
        ok = (x >= y) & (x <= df.studies) & (y >= 0)
        if name == "common":
            ok |= (df.layout == "independent") & x.isna() & y.isna()
        assert ok.all()
    z = pd.read_csv(OUT / "effects.csv")
    assert len(z) == 4 * 1225 and not z.duplicated(["series", "id"]).any()
    z = z.merge(pd.read_csv(OUT / "cases.csv"), on="id")
    assert z.loc[z.family == "truth", "mean_common"].eq(0).all()
    assert z.loc[z.family == "independent", "mean_common"].isna().all()
    r = z.query("series=='main-3840' and family=='truth' and a==0").iloc[0]
    s = pd.read_csv(OUT / "main-3840-surveys.csv")
    s = s.query("survey=='survival' and mechanism=='release'").set_index("arm")
    assert r.mean_release == pytest.approx(s.loc["heavy", "seen"] - s.loc["light", "seen"])


def test_summary_case_and_mixing(matrices):
    main = matrices.query(
        "series=='main-3840' and pairs==8 and family=='precision' and depth==8 and a==.2 and e==.05"
    ).iloc[0]
    assert (main.calls_release, main.calls_count, main.calls_quality) == (3914, 5, 52)
    follow = pd.read_csv(OUT / "timing.csv")
    assert len(follow) == 144 and not follow.duplicated(["fraction", "a", "e", "bias"]).any()
    false = follow[[f"calls_{x}" for x in (*COLUMNS[1:], "concordant")]].max(axis=1)
    prob = np.maximum(
        binom.sf(follow.calls_release - 1, follow.studies, 0.8),
        binom.cdf(false, follow.studies, 0.1),
    )
    np.testing.assert_array_equal(follow.joint, prob <= 0.05 / 1152)
    for _, g in follow.groupby(["a", "e", "bias"]):
        assert g.fraction.is_monotonic_increasing
        np.testing.assert_array_equal(g.through, g.joint.cummin())
    z = follow.query("a==.2 and e==.05 and bias==0 and through==1")
    assert z.fraction.max() == 0.075
    y = pd.read_csv(OUT / "earlier_finds.csv")
    for _, g in y.groupby("arm"):
        assert g.detected_but_dead.iloc[0] == 0 and g.detected_but_dead.is_monotonic_increasing


def test_offline_reader_replays_every_grid_cell(matrices):
    program = runpy.run_path(str(PAGE / "viewer.py"))
    html = (PAGE / "index.html").read_text()
    assert program["viewer"]() == html
    data = json.loads(html.split("const D=", 1)[1].split(";\n", 1)[0])
    cells = 0
    for key, g in matrices[matrices.rectangle.notna()].groupby(["series", "pairs", "depth"]):
        series, n, m = key
        panel = data["settings"][f"{series}/{n}/{m:g}"]
        z = np.asarray(panel["z"])
        q = g.sort_values(["a", "e"])
        np.testing.assert_array_equal(z[:, :7], q[[f"calls_{c}" for c in COLUMNS]].values)
        np.testing.assert_array_equal(z[:, 7], q.rectangle)
        assert panel["n"] == q.studies.iloc[0]
        cells += len(q)
    assert cells == 10140
    assert len(data["timing"]) == 12 and all(len(g) == 12 for g in data["timing"].values())
