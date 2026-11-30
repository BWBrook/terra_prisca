"""COPSE Tier 3: the forcing-table rules, run on a synthetic table before the real one is fetched."""

import numpy as np
import pytest

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_archive as arc
from terra_prisca.carbon_cycle import copse2004_forcing_table as ft


@pytest.fixture(scope="module")
def synthetic():
    # Fig. 2's own forcings at whole Ma, laid out as both loaders read the file: age in yr before present, U, D, W, E
    ages = np.arange(0.0, 601.0)
    f = [m.forcings(a) for a in ages]
    return ft.columns(np.column_stack([ages * 1e6] + [[x[k] for x in f] for k in ft.FORCINGS]))


@pytest.fixture(scope="module")
def run_as_archive():
    out = m.run(arc.cases()["run 1"])
    cols = {"time_My_": out["age"]} | {c: arc.in_archive_units(out, c) for c in arc.COLUMNS}
    return out, cols


def test_blob_hash_and_layout(synthetic):
    assert ft.git_blob(b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"  # git's empty blob
    assert synthetic["age"][0] == 600.0 and synthetic["age"][-1] == 0.0
    rows = {r["quantity"]: r["value"] for r in ft.layout(synthetic)}
    assert rows["rows"] == 601 and rows["first and last ages"] == "600 to 0"


def test_fig2_against_itself_and_its_plateau(synthetic):
    q1 = {r["quantity"]: float(r["value"]) for r in ft.against_fig2(synthetic) if "RMS" in r["quantity"]}
    for k in ft.FORCINGS:
        assert q1[f"{k}: table minus Fig. 2, RMS"] < 1e-12
    for k in ("E", "W"):
        shifted = {s: q1[f"{k}: table minus Fig. 2 read {s:+d} Myr older, RMS"] for s in ft.SHIFTS}
        assert min(shifted, key=shifted.get) == 0
    verdict = {r["quantity"]: r["value"] for r in ft.plateau(synthetic)}["W's plateau, by the declared rule"]
    assert verdict == "0.744"  # Fig. 2 draws 0.744 (R12)


def test_timing_rules_on_a_run_written_as_the_archive(synthetic, run_as_archive):
    # on a model run's own states the eq. (12)-(16) prediction is exact with the forcings the run used
    _, cols = run_as_archive
    rows, scores = ft.timing(synthetic, cols)
    control = {r["quantity"]: float(r["value"]) for r in rows if r["quantity"].startswith("(0)")}
    assert control["(0) silicate from carbonate weathering, temperature at the same row, RMS"] < 1e-9
    assert scores["(i)"] < 1e-9 and scores["(ii)"] > scores["(i)"]
    assert ft.verdict(scores) == "neither delay identified"
    assert ft.verdict({"(i)": 1.0, "(ii)": 0.5, "(iii)": 1.0, "(iv)": 0.5}) == "an E delay in weathering is supported"


def test_the_table_as_a_reading(synthetic, run_as_archive):
    r = ft.as_reading(synthetic)
    for a in (550.0, 400.0, 300.0, 120.0):
        f, g = m.forcings(a, r), m.forcings(a)
        assert all(f[k] == pytest.approx(g[k], abs=1e-12) for k in ft.FORCINGS)
    out, cols = run_as_archive
    rows = ft.against_archive(synthetic, cols, {c: 3 for c in arc.COLUMNS}, run=lambda reading: out)
    assert {r["case"] for r in rows} == {"today's default", "today's default R11(c)"}
