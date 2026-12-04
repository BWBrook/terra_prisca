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


def test_fixed_albedo_is_the_closer_null_on_every_coupled_perturbation():
    # Added after review #4440 (board thread 203): today's albedo held while the perturbation
    # acts. It is closer than no change on each of Fig. 7 b-i, Table 3 and Fig. 6's K points,
    # and closest on Fig. 7 b, the smallest perturbation, which it still misses by 2.1 times.
    by_item = _sellers()
    items = [("fig7", c) for c in "bcdefghi"] + [("table3", "dT1"), ("table3", "dT2"), ("fig6", "K x2"),
                                                 ("fig6", "K x0.5")]
    ratio = {i: by_item[i]["fixed albedo"] / by_item[i]["faithful"] for i in items}
    assert all(by_item[i]["fixed albedo"] < by_item[i]["no change"] for i in items)
    assert min(ratio, key=ratio.get) == ("fig7", "b") and 2.0 < ratio[("fig7", "b")] < 2.2


def test_the_ice_free_planet_needs_its_planetary_warming():
    # Holding the edge at 72 deg is no change for Fig. 6's T_q. Removing the ice locally with
    # T_p held at today's value (review #4438) misses T_q by more than twice the model.
    scores = {r["reading"]: float(r["rmse"]) for r in _rows("budyko1969_fidelity.csv")
              if (r["figure"], r["curve"]) == ("fig6", "Tq")}
    assert scores["null: no feedback"] == scores["null: no change"]
    assert scores["null: ice removed locally, T_p held"] > 2 * scores["faithful"]
