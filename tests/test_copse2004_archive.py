"""COPSE Tier 2: the archive's reader and the frozen rules, checked on a stub before the archive is read.

The frozen rules run on a stub here. Since the archive joined the repository (CP-R103), two tests read the packaged
file itself: its bytes and layout, and its 600-Ma row, the one row seen at the proposal (message 4058).
"""

import numpy as np
import pytest

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_archive as arc
from terra_prisca.carbon_cycle import copse2004_fidelity as fid
from terra_prisca.carbon_cycle import copse2004_vector as vec

HEADER = ["time_My_", "O2", "CO2", "P", "N", "S", "T", "V", "Alk", "d13C", "d34S", "anox", "silw", "oxdw", "carbw",
          "phsw", "mocb", "locb", "mccb", "gypw", "pyrw", "gypb", "pyrb", "A", "C", "G", "PYR", "GYP", "CAL"]
DECIMALS = {"time_My_": 2, "O2": 3, "CO2": 3, "P": 3, "N": 3, "S": 3, "T": 2, "V": 3, "Alk": 2, "d13C": 3,
            "d34S": 2, "anox": 3} | {c: 2 for c in HEADER[12:]}


def stub(out: dict) -> str:
    """A model run written in the archive's layout and to its decimals, with CRLF line ends as the archive."""
    cols = {"time_My_": out["age"], "Alk": np.ones_like(out["age"]), "A": out["A"]}
    cols |= {c: arc.in_archive_units(out, c) for c in arc.COLUMNS}
    lines = ["  ".join(HEADER)] + ["  ".join(f"{cols[c][i]:.{DECIMALS[c]}f}" for c in HEADER)
                                   for i in range(len(out["age"]))]
    return "\r\n".join(lines) + "\r\n"


@pytest.fixture(scope="module")
def baseline():
    return m.run(arc.cases()["run 1"])  # the default at the freeze, R4(a) (CP-R57)


def test_every_column_is_scored_or_named_unscored():
    assert set(arc.COLUMNS) | set(arc.UNSCORED) == set(HEADER) and not set(arc.COLUMNS) & set(arc.UNSCORED)
    assert set(arc.DRAWN) <= set(arc.COLUMNS)


def test_the_packaged_archive_is_the_upstream_file():
    # CP-R103 and R104: PALEOcopse.jl's blob byte for byte, CRLF line ends kept by .gitattributes, read through
    # the hash check: 601 rows of age and 28 outputs, 600 to 0 Ma
    raw = arc.ARCHIVE.read_bytes()
    assert len(raw) == 115_583 and raw.count(b"\r\n") == 602 and m.git_blob(raw) == arc.BLOB
    cols, decimals = arc.read()
    assert list(cols) == HEADER and {len(v) for v in cols.values()} == {601}
    assert all(c["ok"] for c in arc.format_checks(cols, decimals))
    with pytest.raises(ValueError, match="pinned"):
        arc.read(arc.ARCHIVE.with_name("README.md"))


def test_units_from_the_600_Ma_row(baseline):
    # The 600-Ma row only: today's stocks under the 550-Ma forcings, the state both runs
    # start from. In the declared units every flux and stock lands within a factor of two of the
    # reconstruction's; a wrong unit would miss by a factor of ten or more. The rows differ in T
    # (4.76 against 5.67 C, known since message 4059), which moves the weathering fluxes.
    cols, _ = arc.read()
    row = {h: v[:1] for h, v in cols.items()}
    assert row["time_My_"][0] == 600.0
    for c in arc.COLUMNS:
        mine = float(arc.in_archive_units(baseline, c)[0])
        theirs = float(row[c][0])
        if c in ("T", "d13C", "d34S", "anox", "V", "locb"):  # T: 5.67 against 4.76 C, known since message 4059
            assert abs(mine - theirs) < (1.5 if c == "T" else 0.5), c
        else:  # the archive prints two decimals, so a small flux carries its rounding too
            res = 0.5 * 10.0 ** -DECIMALS[c]
            assert theirs / 2 - res <= mine <= 2 * theirs + res, c


def test_the_frozen_rules_run_end_to_end_on_a_stub(baseline):
    cols, decimals = arc.parse(stub(baseline))
    assert decimals == DECIMALS
    assert all(c["ok"] for c in arc.format_checks(cols, decimals))
    figs = vec.read_figures()
    curves, printed = arc.identity(arc.as_output(cols), figs)
    labelled = [c for c in curves if c["case"] == "archive"]
    n_targets = sum(run == "1" for _, _, run, _ in fid.FIGURE_TARGETS) + len(fid.CALIBRATED)  # 17 + 3 masked
    assert len([c for c in labelled if c["panel"] not in ("fig4", "verdict")]) == n_targets == 20
    assert [c["support"] for c in labelled if c["panel"] == "fig4"] == ["primary", "steep"]
    assert len([c for c in curves if "report only" in c["case"]]) == 6  # three curves, ages moved either way
    # the reconstruction itself is not the published run: its d13C misses Fig. 8A in shape (Tier 1)
    verdicts = {c["quantity"]: c["status"] for c in curves if c["panel"] == "verdict"}
    assert verdicts["shape: O2, d13C and d34S centred"] == "inconsistent with the published run 1"
    assert len(printed) == 15 + 4 and all(r["case"].startswith("archive") for r in printed)
    rows = arc.agreement(cols, decimals, figs, {"run 1": arc.cases()["run 1"]}, run=lambda r: baseline)
    assert {r["column"] for r in rows} == set(arc.COLUMNS) and len(rows) == 2 * len(arc.COLUMNS)
    for r in rows:  # a run against itself written to the archive's decimals differs only by rounding
        assert r["max_abs"] <= r["resolution"] * 1.0001 + 1e-12, (r["column"], r["window"])
        if "drawings" in r:
            assert r["drawings"] == "indistinguishable"


def test_shape_and_level_are_graded_apart():
    def rows(o2, d13, d13c, d34, d34c):
        return [{"panel": "fig3a", "curve": "run 1", "rms": o2, "precision": 1.0},
                {"panel": "fig8a", "curve": "run 1", "rms": d13, "rms_offset_removed": d13c, "precision": 1.0},
                {"panel": "fig9", "curve": "run 1", "rms": d34, "rms_offset_removed": d34c, "precision": 1.0}]

    def grades(*a):
        return [v["status"] for v in arc.verdict(rows(*a)).values()]
    ok, bad = "consistent with the published run 1", "inconsistent with the published run 1"
    assert grades(1, 1, 1, 1, 1) == [ok, ok]
    assert grades(1, 50, 1, 1, 1) == [ok, bad]          # a shifted d13C: right shape, wrong level
    assert grades(3, 1, 1, 1, 1) == ["unresolved", ok]
    assert grades(1, 1, 1, 9, 4.5) == [bad, bad]


def test_diagnostics_run_on_a_stub(baseline):
    # after the scores: a run against itself has no d13C offset beyond the archive's rounding
    cols, _ = arc.parse(stub(baseline))
    rows = arc.diagnostics(cols, run=lambda r: baseline)
    offsets = [r["value"] for r in rows if r["item"] == "d13C offset"]
    assert len(offsets) == 2 * len(arc.D13C_WINDOWS) and max(abs(v) for v in offsets) <= 0.0005
    assert {r["item"] for r in rows} == {"d13C offset", "check 1.15", "check 1.7", "Tier 3 seeds", "CP-R65", "CP-R63",
                                         "Tier 3 R3", "CP-R73"}
    states = {(r["item"], r["quantity"], r["case"]): r["value"] for r in rows}
    assert states[("CP-R65", "rows within rounding of the archive's anox", "quotient")] == 601  # the stub's law
