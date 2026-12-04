"""The ledger runner's receipts after a real failure (review #4434, board thread 203).

A command that deletes a finding's anchored evidence must fail the command and the
finding, and the run must still write both receipts and exit 1."""

from __future__ import annotations

import csv
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

RUNNER = Path(__file__).resolve().parents[1] / "tools" / "findings_ledger.py"
FAMILIES = ("daisyworld", "budyko_sellers", "walker_hays_kasting", "biosphere_lifespan", "carbon_cycle",
            "goldblatt_lenton_watson")
BULLET = "**Thing.** The value is 42."


def _fixture(repo: Path) -> None:
    (repo / "tools").mkdir(parents=True)
    shutil.copy(RUNNER, repo / "tools" / "findings_ledger.py")
    (repo / "pyproject.toml").write_text('[project]\nname = "fx"\nversion = "0"\nrequires-python = ">=3.11"\n'
                                         "dependencies = []\n")
    for f in FAMILIES:
        (repo / "models" / f).mkdir(parents=True)
        (repo / "models" / f / "README.md").write_text("# x\n")
    (repo / "models" / "daisyworld" / "README.md").write_text(f"# DW\n\n## What holds\n\n- {BULLET}\n")
    (repo / "data").mkdir()
    (repo / "data" / "table.csv").write_text("x,v\na,42\n")
    ledger = repo / "docs" / "findings"
    ledger.mkdir(parents=True)
    h = hashlib.sha256(BULLET.encode()).hexdigest()[:16]
    rows = {
        "ledger.csv": [["id", "family", "paper", "section", "page", "bullet", "bullet_hash", "finding", "kind",
                        "evidence", "records", "command_id", "command", "needs", "coverage", "note"],
                       ["DW-H01", "daisyworld", "DW", "H", "models/daisyworld/README.md", "**Thing.**", h,
                        "The value is 42.", "computed", "data/table.csv", "", "C01", "rm data/table.csv", "repo",
                        "full", ""]],
        "anchors.csv": [["id", "file", "text", "page_value"], ["DW-H01", "data/table.csv", "a,42", "42"]],
        "commands.csv": [["id", "family", "command", "needs", "purpose"],
                         ["C01", "daisyworld", "rm data/table.csv", "repo", "deletes cited evidence"]],
        "sources.csv": [["path", "family", "bytes", "sha256", "same_file_as"]],
    }
    for name, data in rows.items():
        with (ledger / name).open("w", newline="") as fh:
            csv.writer(fh, lineterminator="\n").writerows(data)
    subprocess.run(["uv", "lock", "--offline", "--quiet"], cwd=repo, check=True)
    git = ["git", "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid"]
    subprocess.run(["git", "init", "--quiet"], cwd=repo, check=True)
    subprocess.run([*git, "add", "-A"], cwd=repo, check=True)
    subprocess.run([*git, "commit", "--quiet", "-m", "fixture"], cwd=repo, check=True)


def test_deleted_anchored_evidence_fails_and_keeps_both_receipts(tmp_path):
    repo, sources, work = tmp_path / "repo", tmp_path / "sources", tmp_path / "work"
    sources.mkdir()
    _fixture(repo)
    proc = subprocess.run([sys.executable, "tools/findings_ledger.py", "run", "--sources", str(sources),
                           "--workdir", str(work)], cwd=repo, capture_output=True, text=True, check=False)
    assert proc.returncode == 1, proc.stdout + proc.stderr
    results = work / "local" / "ledger_results"
    with (results / "run_commands.csv").open() as fh:
        command = next(csv.DictReader(fh))
    with (results / "run_findings.csv").open() as fh:
        finding = next(csv.DictReader(fh))
    assert (command["status"], command["files_missing"]) == ("fail", "data/table.csv")
    assert finding["status"] == "fail"
    assert "anchor file data/table.csv missing" in finding["reason"]
