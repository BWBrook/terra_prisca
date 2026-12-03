"""Check and run the findings ledger in docs/findings/.

    uv run python tools/findings_ledger.py check
    uv run python tools/findings_ledger.py run --sources DIR [--rev REV] [--workdir DIR] [--write]

check   Static checks in this checkout: every top-level bullet in the closing
        sections of the six reconstructed families' pages has exactly one row;
        ids are unique; kinds are known; every evidence file is tracked; every
        anchor text occurs in its file; every computed row names a command.

run     Exports REV (default HEAD) with git archive into an empty working
        directory, copies the source files from DIR into its local/sources/,
        runs `uv sync --locked`, then runs each command in commands.csv once, in
        order. After each command it records which tracked files the command
        wrote and whether any tracked file now differs from the export. Pytest
        commands also record passed, failed and skipped tests; a skip counts as
        a failure, because it means a check did not run.

        A command passes when it exits 0, leaves every tracked file
        byte-identical, and (for pytest) skips and fails nothing. A finding
        passes when its command passed, each evidence file is unchanged and was
        written or, for a test file, run by that command, and each anchor text
        is still in its file. Findings without a command are reported by kind.

        The results go to run_commands.csv and run_findings.csv in the working
        directory. They hold no timestamps, durations or commit hashes, so a
        rerun at the same commit reproduces them byte for byte; the run
        compares them with the committed copies and reports any difference.
        With --write they are also copied into this checkout.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = Path("docs/findings")
PAGES = {
    "daisyworld": "models/daisyworld/README.md",
    "budyko_sellers": "models/budyko_sellers/README.md",
    "walker_hays_kasting": "models/walker_hays_kasting/README.md",
    "biosphere_lifespan": "models/biosphere_lifespan/README.md",
    "carbon_cycle": "models/carbon_cycle/README.md",
    "goldblatt_lenton_watson": "models/goldblatt_lenton_watson/README.md",
}
SECTIONS = {"What holds": "H", "What the source got wrong or left inconsistent": "W", "What stays open": "O"}
PAPER_HEADINGS = [("Budyko", "BU"), ("Sellers", "SE"), ("Lovelock", "LW"), ("Caldeira", "CK"),
                  ("GEOCARB", "GC"), ("COPSE", "CP")]
SINGLE_PAPER = {"daisyworld": "DW", "walker_hays_kasting": "WHK", "goldblatt_lenton_watson": "GLW"}
KINDS = {"computed", "page_reading", "source_not_in_hand", "open_question"}
COVERAGE = {"full", "partial", "none", ""}
IGNORED_NEW = ("local/", ".venv/", ".pytest_cache/", ".ruff_cache/", "docs/findings/run_")


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def page_bullets(root: Path) -> list[dict]:
    """Every top-level bullet in the three closing sections, with its paper and section."""
    out = []
    for family, page in PAGES.items():
        paper, section, level = SINGLE_PAPER.get(family), None, None
        for line in (root / page).read_text().split("\n"):
            m = re.match(r"^(#+) (.*)", line)
            if m:
                depth, title = len(m.group(1)), m.group(2).strip()
                if title in SECTIONS:
                    section, level = SECTIONS[title], depth
                elif section and depth <= level:
                    section = None
                for key, code in PAPER_HEADINGS:
                    if title.startswith(key) or (section and depth > level and key in title):
                        paper = code
                continue
            if section and line.startswith("- "):
                out.append({"family": family, "page": page, "paper": paper, "section": section, "text": line[2:]})
    return out


def check(root: Path) -> list[str]:
    errors = []
    rows = read_csv(root / LEDGER / "ledger.csv")
    commands = {c["id"]: c for c in read_csv(root / LEDGER / "commands.csv")}
    anchors = read_csv(root / LEDGER / "anchors.csv")
    tracked = set(subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True,
                                 check=True).stdout.splitlines())
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        errors.append("duplicate ids: " + ", ".join(sorted({i for i in ids if ids.count(i) > 1})))
    by_id = {r["id"]: r for r in rows}
    claimed = {}
    for b in page_bullets(root):
        hits = [r for r in rows if r["page"] == b["page"] and r["section"] == b["section"]
                and r["paper"] == b["paper"] and b["text"].startswith(r["bullet"])]
        if len(hits) != 1:
            errors.append(f"{b['page']} {b['paper']}-{b['section']}: {len(hits)} rows for bullet {b['text'][:70]!r}")
        for h in hits:
            claimed.setdefault(h["id"], 0)
            claimed[h["id"]] += 1
    for r in rows:
        if claimed.get(r["id"]) != 1:
            errors.append(f"{r['id']}: matches {claimed.get(r['id'], 0)} bullets on its page")
        if r["kind"] not in KINDS:
            errors.append(f"{r['id']}: unknown kind {r['kind']!r}")
        if r["coverage"] not in COVERAGE:
            errors.append(f"{r['id']}: unknown coverage {r['coverage']!r}")
        evidence = [e for e in r["evidence"].split(";") if e]
        for e in evidence:
            if e not in tracked:
                errors.append(f"{r['id']}: evidence {e} is not tracked")
        if r["kind"] == "computed" and not (r["command_id"] and evidence):
            errors.append(f"{r['id']}: computed but no command or evidence")
        if r["command_id"]:
            c = commands.get(r["command_id"])
            if c is None:
                errors.append(f"{r['id']}: unknown command {r['command_id']}")
            elif c["command"] != r["command"]:
                errors.append(f"{r['id']}: command text differs from {r['command_id']}")
    for a in anchors:
        if a["id"] not in by_id:
            errors.append(f"anchor for unknown id {a['id']}")
        elif a["file"] not in by_id[a["id"]]["evidence"].split(";"):
            errors.append(f"{a['id']}: anchor file {a['file']} is not among its evidence")
        elif a["text"] not in (root / a["file"]).read_text(errors="replace"):
            errors.append(f"{a['id']}: anchor {a['text']!r} not in {a['file']}")
    return errors


def tracked_state(root: Path, files: list[str]) -> dict[str, tuple[int, str]]:
    state = {}
    for f in files:
        p = root / f
        if p.is_file() and not p.is_symlink():
            state[f] = (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
    return state


def untracked(root: Path, files: set[str]) -> set[str]:
    out = set()
    for p in root.rglob("*"):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            if rel not in files and not rel.startswith(IGNORED_NEW) and "__pycache__" not in rel:
                out.add(rel)
    return out


def pytest_counts(text: str) -> dict[str, int]:
    counts = {"passed": 0, "failed": 0, "skipped": 0, "errors": 0}
    summary = [ln for ln in text.splitlines() if re.search(r"\b(passed|failed|skipped|error)", ln) and " in " in ln]
    if summary:
        for n, word in re.findall(r"(\d+) (passed|failed|skipped|errors?)", summary[-1]):
            counts["errors" if word.startswith("error") else word] += int(n)
    return counts


def run(rev: str, sources: Path, workdir: Path, write: bool) -> int:
    if workdir.exists() and any(workdir.iterdir()):
        sys.exit(f"{workdir} is not empty")
    workdir.mkdir(parents=True, exist_ok=True)
    archive = subprocess.run(["git", "archive", "--format=tar", rev], cwd=ROOT, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(workdir, filter="data")
    files = sorted(subprocess.run(["git", "ls-tree", "-r", "--name-only", rev], cwd=ROOT, capture_output=True,
                                  text=True, check=True).stdout.splitlines())
    shutil.copytree(sources, workdir / "local" / "sources")
    subprocess.run(["uv", "sync", "--locked", "--quiet"], cwd=workdir, check=True)
    logs = workdir / "local" / "ledger_logs"
    logs.mkdir(parents=True)

    original = tracked_state(workdir, files)
    known = untracked(workdir, set(files))
    commands = read_csv(workdir / LEDGER / "commands.csv")
    rows = read_csv(workdir / LEDGER / "ledger.csv")
    anchors = read_csv(workdir / LEDGER / "anchors.csv")
    results, written_by = [], {}
    for c in commands:
        before = tracked_state(workdir, files)
        proc = subprocess.run(["bash", "-c", c["command"]], cwd=workdir, capture_output=True, text=True)
        (logs / f"{c['id']}.log").write_text(proc.stdout + "\n--- stderr ---\n" + proc.stderr)
        after = tracked_state(workdir, files)
        written = sorted(f for f in after if after[f][0] != before.get(f, (None,))[0])
        changed = sorted(f for f in after if after[f][1] != original[f][1])
        new = sorted(untracked(workdir, set(files)) - known)
        known |= set(new)
        written_by[c["id"]] = set(written)
        counts = pytest_counts(proc.stdout) if "pytest" in c["command"] else {}
        ok = proc.returncode == 0 and not changed and counts.get("failed", 0) == 0 \
            and counts.get("skipped", 0) == 0 and counts.get("errors", 0) == 0
        results.append({"command_id": c["id"], "status": "pass" if ok else "fail", "exit": proc.returncode,
                        "files_written": len(written), "files_changed": " ".join(changed),
                        "new_untracked_files": " ".join(new),
                        "tests_passed": counts.get("passed", ""), "tests_failed": counts.get("failed", ""),
                        "tests_skipped": counts.get("skipped", ""), "tests_errors": counts.get("errors", "")})
        print(f"{c['id']} {results[-1]['status']} exit={proc.returncode} written={len(written)} "
              f"changed={len(changed)} {counts or ''}", flush=True)

    final = tracked_state(workdir, files)
    status = {r["command_id"]: r["status"] for r in results}
    by_cmd = {c["id"]: c for c in commands}
    findings = []
    for r in rows:
        evidence = [e for e in r["evidence"].split(";") if e]
        reasons = []
        if not r["command_id"]:
            findings.append({"id": r["id"], "status": f"no command ({r['kind']})", "reason": ""})
            continue
        if status.get(r["command_id"]) != "pass":
            reasons.append(f"command {r['command_id']} failed")
        is_test = "pytest" in by_cmd[r["command_id"]]["command"]
        for e in evidence:
            if final.get(e, (None, None))[1] != original.get(e, (None, None))[1]:
                reasons.append(f"{e} changed")
            elif e.startswith("tests/"):
                if not (is_test and e in by_cmd[r["command_id"]]["command"]):
                    reasons.append(f"{e} not run by {r['command_id']}")
            elif e not in written_by[r["command_id"]]:
                reasons.append(f"{e} not written by {r['command_id']}")
        for a in anchors:
            if a["id"] == r["id"] and a["text"] not in (workdir / a["file"]).read_text(errors="replace"):
                reasons.append(f"anchor {a['text']!r} missing from {a['file']}")
        findings.append({"id": r["id"], "status": "fail" if reasons else "pass", "reason": "; ".join(reasons)})

    out = workdir / LEDGER
    write_csv(out / "run_commands.csv", results, list(results[0]))
    write_csv(out / "run_findings.csv", findings, ["id", "status", "reason"])
    differs = [n for n in ("run_commands.csv", "run_findings.csv")
               if not (ROOT / LEDGER / n).exists() or (ROOT / LEDGER / n).read_bytes() != (out / n).read_bytes()]
    if write:
        for n in ("run_commands.csv", "run_findings.csv"):
            shutil.copy(out / n, ROOT / LEDGER / n)
    n_pass = sum(f["status"] == "pass" for f in findings)
    n_fail = sum(f["status"] == "fail" for f in findings)
    print(f"commands: {sum(s == 'pass' for s in status.values())} of {len(status)} pass; "
          f"findings: {n_pass} pass, {n_fail} fail, {len(findings) - n_pass - n_fail} without a command")
    print("results identical to the committed copies" if not differs else
          "results differ from the committed copies: " + ", ".join(differs))
    return 0 if n_fail == 0 and all(s == "pass" for s in status.values()) and not differs else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    r = sub.add_parser("run")
    r.add_argument("--rev", default="HEAD")
    r.add_argument("--sources", type=Path, required=True)
    r.add_argument("--workdir", type=Path)
    r.add_argument("--write", action="store_true")
    a = ap.parse_args()
    if a.cmd == "check":
        errors = check(ROOT)
        for e in errors:
            print(e)
        print(f"{len(errors)} problems")
        return 1 if errors else 0
    workdir = a.workdir or Path(tempfile.mkdtemp(prefix="ledger-"))
    print(f"working directory: {workdir}")
    return run(a.rev, a.sources.resolve(), workdir, a.write)


if __name__ == "__main__":
    sys.exit(main())
