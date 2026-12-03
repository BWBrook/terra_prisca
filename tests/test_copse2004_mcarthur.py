"""COPSE CP-R211: McArthur et al.'s V3:10/99 look-up table in place of the traced centre.

The workbook is not redistributed, so the tests that read it skip without it in ``local/``. The rest run everywhere:
the stand-in for the trace, the checks on a synthetic workbook, the path the table takes (with the traces it must give
the post hoc table's own rows, and Burke's period must not see the table) and a synthetic table that COPSE's U implies.
"""

import csv
from dataclasses import replace

import numpy as np
import pytest

from terra_prisca.carbon_cycle import copse2004 as cm
from terra_prisca.carbon_cycle import copse2004_mcarthur as mt
from terra_prisca.carbon_cycle import copse2004_posthoc as ph
from terra_prisca.carbon_cycle import copse2004_upstream as up

NO_TABLE = pytest.mark.skipif(not mt.TABLE.exists(), reason="the V3:10/99 workbook is not redistributed")


@pytest.fixture(scope="module")
def sealed():
    files = up.sealed_files(up.TRACE_DIR, up.SEALS)
    readers = {k: up.inputs(up.load(files[k])[0])[0] for k in up.READERS}
    return readers, cm.forcing_table(), up.burke_support(readers)


def written(rows):
    return sorted(tuple(str(v) for v in r.values()) for r in rows)


def committed(period):
    with open(ph.OUT, newline="") as fh:
        return sorted(tuple(r.values()) for r in csv.DictReader(fh)
                      if r["item"] in (ph.RAW, ph.NORM) and r["case"].startswith(period))


def synthetic():
    top = {12000: 0.7074, 12540: 0.7074764, 13000: 0.7074}
    return mt.Workbook("SIS LOOK-UP TABLE: Version 3:10 / 99", top, {k: v - 0.0000112 for k, v in top.items()},
                       {k: v + 0.0000112 for k, v in top.items()}, {},
                       {round(r * 1e6): a for r, a in mt.LOOKUPS_162})


def test_the_centre_reads_its_own_rows_and_never_moves():
    c = mt.Centre({100: 0.7081, 105: 0.7082, 200: 0.7083})
    got = c.at([1.0, 1.05, 1.02, 2.0, 3.0])
    assert got[0] == 0.7081 and got[1] == 0.7082 and got[3] == 0.7083
    assert np.isnan(got[2]) and np.isnan(got[4])
    assert all(c.moved(m) is c for m in up.MODES)
    with pytest.raises(ValueError):
        c.moved("down")


def test_the_check_stops_a_workbook_unlike_the_paper():
    wb = synthetic()
    mt.check(wb)
    for bad, why in ((replace(wb, version="SIS LOOK-UP TABLE: Version 4:08 / 02"), "version"),
                     (replace(wb, miocene=wb.miocene | {708598: 17.99}), "0.708598"),
                     (replace(wb, main=wb.main | {12540: 0.7074774}), "Barremian"),
                     (replace(wb, upper=wb.upper | {12540: 0.7074764 + 0.0000132}), "Barremian")):
        with pytest.raises(ValueError, match=why):
            mt.check(bad)


def test_a_workbook_with_other_bytes_is_refused(tmp_path):
    (tmp_path / "other.xls").write_bytes(b"not the table")
    with pytest.raises(ValueError, match="SHA-256"):
        mt.read(tmp_path / "other.xls")


def test_the_traces_through_the_same_path_give_the_post_hoc_table(sealed):
    readers, tab, burke = sealed
    for period in ("McArthur period", "Burke period"):
        assert written(mt.scored(readers, tab, burke, None, "", period)) == committed(period)


def test_burkes_period_does_not_see_the_table(sealed):
    readers, tab, burke = sealed
    centre = mt.Centre({100 * a: 0.7085 for a in range(510)})
    swapped = {k: i | {"mc": centre} for k, i in readers.items()}
    assert written(mt.scored(swapped, tab, burke, None, "", "Burke period")) == committed("Burke period")


def test_a_table_that_copse_implies_leaves_no_residual_and_adds_nothing_to_p(sealed):
    readers, tab, burke = sealed
    t = up.whole(1, 509)
    implied = up.implied_seawater(ph.baseline(readers["claude"], "b", tab)(t), up.table_fn(tab, "U")(t))
    centre = mt.Centre({round(a * 100): v for a, v in zip(t, implied, strict=True)})
    swapped = {k: i | {"mc": centre} for k, i in readers.items()}
    comp = next(c for c in ph.q4(tab, burke) if c.period == mt.PERIOD and c.question == ph.RAW
                and c.role == "primary" and "U2(b)" in c.case)
    rn = up.run(comp, swapped)
    assert np.max(np.abs(rn["base"]["claude"])) < 1e-12
    ev = up.summarise(rn)
    assert ev["n"] == 509 and ev["stats"]["claude"]["rms"] < 1e-12
    assert ev["F_parts"]["claude"]["mc"] == 0.0 and ev["F_parts"]["claude"]["fG"] > 0.0
    assert ev["S_parts"]["mc"]["ab"] == 0.0 and ev["S_parts"]["mc"]["ba"] == 0.0


@NO_TABLE
def test_the_workbook_is_v3_10_99_as_the_paper_prints_it():
    wb = mt.read()
    mt.check(wb)
    assert wb.version == "SIS LOOK-UP TABLE: Version 3:10 / 99"
    gap = list(range(23000, 24200, 5))
    assert sorted(wb.appended) == gap and not set(gap) & set(wb.main)
    assert np.isfinite(mt.Centre(wb.main).at(up.whole(1, 509))).sum() == 497
    printed = [round(wb.main[round(a * 100)], d) == p for a, p, d in mt.PALEOGENE_161]
    assert printed == [True, False, True, False]  # 55 and 40 Ma differ from the text in its last printed digit


@NO_TABLE
def test_the_committed_table_scores_regenerate(tmp_path):  # CP-R211: from the sealed sets and the workbook
    rows = mt.mcarthur(up.sealed_files(up.TRACE_DIR, up.SEALS), mt.read())
    assert up.write(rows, tmp_path / "upstream_mcarthur_table.csv").read_bytes() == mt.OUT.read_bytes()
    assert mt.main(["extra"]) == 2
