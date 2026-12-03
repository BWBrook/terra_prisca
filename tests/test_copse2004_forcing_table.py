"""COPSE Tier 3: the forcing-table rules, run on a synthetic table built from Fig. 2, and the committed table."""

import numpy as np
import pytest

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_archive as arc
from terra_prisca.carbon_cycle import copse2004_forcing_table as ft


@pytest.fixture(scope="module")
def synthetic():
    # Fig. 2's own forcings at whole Ma, laid out as both loaders read the file: age in yr before present, U, D, W, E
    ages = np.arange(0.0, 601.0)
    f = [m.forcings(a, ft.FREEZE) for a in ages]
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


def test_the_table_as_a_reading(run_as_archive):
    t = ft.load()
    assert ft.git_blob(m.TABLE.read_bytes()) == m.TABLE_BLOB
    r = ft.as_reading()
    for a in (550.0, 400.0, 300.0, 120.0):
        i = int(np.where(t["age"] == a)[0][0])
        assert all(m.forcings(a, r)[k] == t[k][i] for k in ft.FORCINGS)
    assert {r["quantity"]: r["value"] for r in ft.plateau(t)}["W's plateau, by the declared rule"] == "0.750"
    out, cols = run_as_archive
    rows = ft.against_archive(cols, {c: 3 for c in arc.COLUMNS}, run=lambda reading: out)
    assert {r["case"] for r in rows} == {"today's default", "today's default R11(c)"}


def test_write_makes_its_directory(tmp_path):
    # CP-R101: the command runs from an empty checkout of the score directory
    path = ft.write([ft.row("x", "y", "z", 1.0)], tmp_path / "absent" / "forcing_table.csv")
    assert path.read_text().splitlines()[1] == "x,y,z,1,,"


def test_review_checks_date_the_forcings_of_a_model_run():
    # CP-R94 to R96 on the reconstruction's own run under the table: it evaluates every rate with the forcings of
    # each row's own age, so every check recovers U, W and E there, where the archive's fluxes carry E one Myr older
    out = m.run(ft.as_reading())
    cols = {"time_My_": out["age"]} | {c: arc.in_archive_units(out, c) for c in arc.COLUMNS}
    t = ft.load()
    rows = {(r["item"], r["quantity"]): r["value"] for r in ft.r94(t, cols) + ft.r95_r96(t, cols)}
    assert rows[("CP-R94", "oxdw from U at the row's age: rows outside rounding")] == 0
    assert rows[("CP-R94", "oxdw from U one Myr older: rows outside rounding")] > 100
    assert rows[("CP-R95", "114-100 Ma, silw: V as printed, W at the row's age, rows outside rounding")] == 0
    burial = ("E inferred from land burial divided by (4.5/4.35) CP_land phsw H, minus the table's E {}: "
              "RMS where E changes")
    assert float(rows[("CP-R96", burial.format("at the row's age"))]) < 1e-9
    assert float(rows[("CP-R96", burial.format("one Myr older"))]) > 1e-3
