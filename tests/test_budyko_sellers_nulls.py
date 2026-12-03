"""Every item scored for Budyko (1969) and Sellers (1969) has a null that fails.

Reads the committed scores, so it runs without the scans.
"""

import csv
from collections import defaultdict
from pathlib import Path

FID = Path("models/budyko_sellers/fidelity")


def _rows(name):
    with (FID / name).open() as fh:
        return list(csv.DictReader(fh))


def _sellers():
    by_item = defaultdict(dict)
    for r in _rows("sellers1969_fidelity.csv"):
        by_item[(r["figure"], r["curve"])][r["reading"]] = float(r["rmse"])
    return by_item


def test_every_sellers_item_has_a_failing_null():
    # At least one null fails on every item; that says nothing of the others.
    nulls = ("no transport", "no change", "fixed albedo")
    for item, scores in _sellers().items():
        worst = max(scores.get(n, 0.0) for n in nulls)
        assert worst > 2.3 * max(scores["faithful"], 0.01), item


def test_the_two_sellers_ties_stand():
    # The page reports two nulls that score as well as the model (review BSP-1).
    by_item = _sellers()
    assert by_item[("fig4", "T")]["observed T offered as the solution"] < by_item[("fig4", "T")]["faithful"]
    curve1 = by_item[("fig5", "1")]
    assert abs(curve1["fixed albedo"] / curve1["faithful"] - 1) < 0.05


def test_every_budyko_curve_has_a_failing_null():
    by_item = defaultdict(dict)
    for r in _rows("budyko1969_fidelity.csv"):
        if r["reading"] == "faithful" or r["reading"].startswith("null"):
            by_item[(r["figure"], r["curve"])][r["reading"]] = float(r["rmse"])
    for item, scores in by_item.items():
        if "faithful" not in scores:
            continue
        nulls = [v for k, v in scores.items() if k.startswith("null") and "observed" not in k]
        assert nulls and max(nulls) > 2.9 * scores["faithful"], item
