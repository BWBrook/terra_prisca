"""Check the public evidence and the interface without regenerating the raw panels."""

import csv
import hashlib
import json
from pathlib import Path

import pytest

from terra_prisca.cronus.release.experiment import SIZES, sources
from terra_prisca.cronus.release.figures import viewer
from terra_prisca.cronus.release.observation import TIERS
from terra_prisca.cronus.release.panel import LAYOUTS
from terra_prisca.cronus.release.process import MODELS
from terra_prisca.cronus.release.score import METHODS, REPLICATES

PAGE = Path("models/cronus/release")
RESULTS = PAGE / "results"


def read(file):
    with file.open() as f:
        return list(csv.DictReader(f))


def test_frozen_receipts():
    receipt = json.loads((RESULTS / "receipt.json").read_text())
    sealed = {
        file: digest
        for digest, file in (
            line.split() for line in (PAGE / "SEAL.sha256").read_text().splitlines()
        )
    }
    assert receipt["generation"]["source"] == sources()
    assert receipt["generation"]["sizes"] == SIZES
    assert receipt["predictions"]["input"] == sealed["generation.json"]
    assert receipt["prediction_receipt_sha256"] == sealed["predictions.json"]
    for stage in ("generation", "predictions"):
        raw = json.dumps(receipt[stage], indent=2, sort_keys=True, allow_nan=False) + "\n"
        assert hashlib.sha256(raw.encode()).hexdigest() == sealed[stage + ".json"]


def test_joint_decisions_and_false_calls():
    def key(row):
        return tuple(row[name] for name in ("tier", "layout", "method", "units"))

    decisions = {key(r): r for r in read(PAGE / "followup" / "decisions.csv")}
    assert len(decisions) == len(TIERS) * len(LAYOUTS) * len(METHODS) * len(REPLICATES)
    dedicated = {(*key(r), r["rival"]): r for r in read(RESULTS / "test" / "pairwise.csv")}
    assert len(dedicated) == len(decisions) * (len(MODELS) - 1)
    visited = set()
    for r in read(RESULTS / "test" / "specificity.csv"):
        design = key(r)
        other = dedicated[(*design, r["rival"])]
        if r["rule"] == "count_only":
            if r["rival"] == "count":
                assert r["sensitivity"] == other["sensitivity"]
                assert r["false_positive"] == other["false_positive"]
            continue
        visited.add((*design, r["rival"]))
        partition = decisions[design]
        n = int(r["n"])
        assert n * int(r["units"]) == SIZES["test"]
        assert sum(int(partition[k]) for k in ("positive", "self_only", "rival_only", "both")) == n
        assert int(partition["positive"]) / n == pytest.approx(float(r["sensitivity"]))
        for field in ("sensitivity", "false_positive"):
            assert float(r[field]) <= float(other[field])
    assert visited == dedicated.keys()


def test_richness_replay_and_equal_case():
    for row in read(RESULTS / "test" / "pairwise.csv"):
        if row["tier"] == "richness" and row["rival"] == "replay":
            assert float(row["auc"]) == 0.5 and float(row["ambiguous"]) == 1.0
    for row in read(RESULTS / "equal" / "pairwise.csv"):
        assert float(row["auc"]) == 0.5
        assert row["sensitivity"] == row["false_positive"]
        assert row["passed"] == "0"


def test_standalone_viewer_uses_published_tables(tmp_path):
    target = tmp_path / "index.html"
    viewer(target)
    assert target.read_bytes() == (PAGE / "index.html").read_bytes()


def test_pilot_outputs_cover_only_the_whole_record():
    pilot = PAGE.parent / "results"
    for file in ("probabilities", "posterior"):
        assert {row["record"] for row in read(pilot / f"{file}.csv")} == {"whole record"}
    check = json.loads((pilot / "pilot_checks.json").read_text())
    assert all(x["ledger_errors"] == 0 for x in check["fixed_step"])
    (whole,) = [r for r in read(pilot / "probabilities.csv") if r["statement"] == "c > 0.1"]
    assert check["coupling"]["fossil_weight"] == pytest.approx(float(whole["posterior"]), abs=5e-5)
