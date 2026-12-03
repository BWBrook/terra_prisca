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


def test_every_sellers_item_has_a_failing_null():
    by_item = defaultdict(dict)
    for r in _rows("sellers1969_fidelity.csv"):
        by_item[(r["figure"], r["curve"])][r["reading"]] = float(r["rmse"])
    nulls = ("no transport", "no change", "fixed albedo")
    for item, scores in by_item.items():
        strongest = max(scores.get(n, 0.0) for n in nulls)
        assert strongest > 2.3 * max(scores["faithful"], 0.01), item
    assert by_item[("fig4", "T")]["observed T offered as the solution"] < by_item[("fig4", "T")]["faithful"]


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
