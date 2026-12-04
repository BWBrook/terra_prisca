"""Check and run the findings ledger in docs/findings/.

    uv run python tools/findings_ledger.py check
    uv run python tools/findings_ledger.py run --sources DIR [--rev REV] [--workdir DIR] [--write]

check   Static checks in this checkout: every top-level bullet in the closing
        sections of the six reconstructed families' pages has exactly one row,
        and its full text (nested items included, whitespace collapsed) still
        hashes to the row's bullet_hash, so a bullet changed anywhere fails until
        its row is revised; ids are unique; kinds and coverage values are known;
        every evidence and records file is tracked; every computed or mixed row
        names a command and evidence; records are given for exactly the mixed
        (and optionally the uncommitted) rows; every anchor text occurs in a file
        among its row's evidence or records.

run     Exports REV (default HEAD) with git archive into an empty working
        directory and copies the source files from DIR into its local/sources/.
        Before anything runs, every file in sources.csv must be there with its
        stated size and SHA-256; otherwise no command is run. It then runs
        `uv sync --locked` and each command in commands.csv once, in order.
        After each command it records which tracked files the command wrote,
        which tracked files now differ from the export and which are missing.
        Pytest commands write a JUnit XML report (the runner sets
        PYTEST_ADDOPTS, replacing any inherited value), from which it counts
        passed, failed, skipped and erroring tests and the passed tests in each
        test file.

        A command passes when it exits 0, leaves every tracked file present and
        byte-identical, and, for pytest, leaves a readable report of at least
        one test with none failed, skipped or erroring: a skipped test is a
        check that did not run. A finding passes when its commands passed (a row
        may need more than one, such as a scorer and the test that checks it),
        each evidence and records file is unchanged, each evidence file was
        written by one of them or, for a test file, had a test pass under them,
        and each anchor text is still in its file. Findings without a command
        are reported by kind, and passing mixed rows are counted apart.

        The run first applies `check` to the export. The results go to
        local/ledger_results/run_commands.csv and run_findings.csv in the
        working directory. They hold no timestamps, durations or commit
        hashes, so a rerun at the same commit reproduces them byte for byte;
        the run compares them with the copies committed at REV and reports any
        difference. With --write they are also copied into this checkout.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import xml.etree.ElementTree as ET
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
KINDS = {"computed", "mixed", "uncommitted", "page_reading", "source_not_in_hand", "open_question"}
COVERAGE = {"full", "partial", "none", "na"}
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
    """Every top-level bullet in the three closing sections, with its paper and section.
    `text` is the bullet's first line; `full` is the whole bullet, with its nested items
    and indented continuations (across blank lines), whitespace collapsed."""
    out = []
    for family, page in PAGES.items():
        paper, section, level = SINGLE_PAPER.get(family), None, None
        lines = (root / page).read_text().split("\n")
        current = None
        for i, line in enumerate(lines):
            if current is not None:
                if line.strip() and line.startswith(" "):
                    current["full"].append(line.strip())
                    continue
                if not line.strip() and next((ln for ln in lines[i + 1:] if ln.strip()), "").startswith(" "):
                    continue
                current = None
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
                current = {"family": family, "page": page, "paper": paper, "section": section, "text": line[2:],
                           "full": [line[2:]]}
                out.append(current)
    for b in out:
        b["full"] = " ".join(" ".join(b["full"]).split())
    return out


def bullet_hash(full: str) -> str:
    return hashlib.sha256(full.encode()).hexdigest()[:16]


def check(root: Path, tracked: set[str] | None = None) -> list[str]:
    errors = []
    rows = read_csv(root / LEDGER / "ledger.csv")
    commands = {c["id"]: c for c in read_csv(root / LEDGER / "commands.csv")}
    anchors = read_csv(root / LEDGER / "anchors.csv")
    if tracked is None:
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
            if h["bullet_hash"] != bullet_hash(b["full"]):
                errors.append(f"{h['id']}: the bullet on the page is not the text the row was written from "
                              f"(hash {bullet_hash(b['full'])}, ledger {h['bullet_hash']})")
    for r in rows:
        if claimed.get(r["id"]) != 1:
            errors.append(f"{r['id']}: matches {claimed.get(r['id'], 0)} bullets on its page")
        if r["kind"] not in KINDS:
            errors.append(f"{r['id']}: unknown kind {r['kind']!r}")
        if r["coverage"] not in COVERAGE:
            errors.append(f"{r['id']}: unknown coverage {r['coverage']!r}")
        evidence = [e for e in r["evidence"].split(";") if e]
        records = [e for e in r["records"].split(";") if e]
        for e in evidence + records:
            if e not in tracked:
                errors.append(f"{r['id']}: {e} is not tracked")
        if r["kind"] in ("computed", "mixed") and not (r["command_id"] and evidence):
            errors.append(f"{r['id']}: {r['kind']} but no command or evidence")
        if (r["kind"] == "mixed") != bool(records) and r["kind"] != "uncommitted":
            errors.append(f"{r['id']}: records must be given for a mixed row and only for a mixed or uncommitted one")
        ids_ = r["command_id"].split()
        unknown = [i for i in ids_ if i not in commands]
        if unknown:
            errors.append(f"{r['id']}: unknown command {' '.join(unknown)}")
        elif " && ".join(commands[i]["command"] for i in ids_) != r["command"]:
            errors.append(f"{r['id']}: command text differs from {r['command_id']}")
    for a in anchors:
        if a["id"] not in by_id:
            errors.append(f"anchor for unknown id {a['id']}")
        elif a["file"] not in (by_id[a["id"]]["evidence"] + ";" + by_id[a["id"]]["records"]).split(";"):
            errors.append(f"{a['id']}: anchor file {a['file']} is not among its evidence or records")
        elif a["text"] not in (root / a["file"]).read_text(errors="replace"):
            errors.append(f"{a['id']}: anchor {a['text']!r} not in {a['file']}")
    return errors


def tracked_state(root: Path, files: list[str]) -> dict[str, tuple[int, str]]:
    """(mtime, content hash) of every tracked path present; a missing path is absent."""
    state = {}
    for f in files:
        p = root / f
        if p.is_symlink():
            state[f] = (p.lstat().st_mtime_ns, "link:" + os.readlink(p))
        elif p.is_file():
            state[f] = (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
    return state


def verify_sources(workdir: Path) -> list[str]:
    """Every file in sources.csv is present in the copied tree with its stated size and SHA-256."""
    bad = []
    for s in read_csv(workdir / LEDGER / "sources.csv"):
        p = workdir / s["path"]
        if not p.is_file():
            bad.append(f"{s['path']}: missing")
        elif p.stat().st_size != int(s["bytes"]):
            bad.append(f"{s['path']}: {p.stat().st_size} bytes, not {s['bytes']}")
        elif hashlib.sha256(p.read_bytes()).hexdigest() != s["sha256"]:
            bad.append(f"{s['path']}: SHA-256 differs from sources.csv")
    return bad


def untracked(root: Path, files: set[str]) -> set[str]:
    out = set()
    for p in root.rglob("*"):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            if rel not in files and not rel.startswith(IGNORED_NEW) and "__pycache__" not in rel:
                out.add(rel)
    return out


def pytest_report(path: Path) -> dict | None:
    """Outcome counts, and passed tests per test file, from pytest's JUnit XML report;
    None when there is no readable report."""
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError):
        return None
    counts, passed_in = {"passed": 0, "failed": 0, "skipped": 0, "errors": 0}, {}
    for case in root.iter("testcase"):
        tags = {child.tag for child in case}
        outcome = ("failed" if "failure" in tags else "errors" if "error" in tags
                   else "skipped" if "skipped" in tags else "passed")
        counts[outcome] += 1
        if outcome == "passed":
            passed_in[case.get("file", "")] = passed_in.get(case.get("file", ""), 0) + 1
    return {"counts": counts, "passed_in": passed_in}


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
    bad = verify_sources(workdir)
    for b in bad:
        print("sources:", b)
    if bad:
        print(f"sources: {len(bad)} files differ from {LEDGER / 'sources.csv'}; no command run")
        return 1
    subprocess.run(["uv", "sync", "--locked", "--quiet"], cwd=workdir, check=True)
    logs = workdir / "local" / "ledger_logs"
    logs.mkdir(parents=True)

    problems = check(workdir, set(files))
    for p in problems:
        print("check:", p)
    original = tracked_state(workdir, files)
    known = untracked(workdir, set(files))
    commands = read_csv(workdir / LEDGER / "commands.csv")
    rows = read_csv(workdir / LEDGER / "ledger.csv")
    anchors = read_csv(workdir / LEDGER / "anchors.csv")
    results, written_by, reports = [], {}, {}
    for c in commands:
        is_pytest = "pytest" in c["command"]
        report = logs / f"{c['id']}.xml"
        env = {**os.environ, "PYTEST_ADDOPTS": f"--junitxml={shlex.quote(str(report))} -o junit_family=xunit1"}
        before = tracked_state(workdir, files)
        proc = subprocess.run(["bash", "-c", c["command"]], cwd=workdir, capture_output=True, text=True,
                              check=False, env=env)
        (logs / f"{c['id']}.log").write_text(proc.stdout + "\n--- stderr ---\n" + proc.stderr)
        after = tracked_state(workdir, files)
        written = sorted(f for f in after if after[f][0] != before.get(f, (None,))[0])
        changed = sorted(f for f in after if after[f][1] != original[f][1])
        missing = sorted(set(original) - set(after))
        new = sorted(untracked(workdir, set(files)) - known)
        known |= set(new)
        written_by[c["id"]] = set(written)
        rep = pytest_report(report) if is_pytest else None
        reports[c["id"]] = rep
        counts = rep["counts"] if rep else {}
        tests_ok = not is_pytest or (rep is not None and sum(counts.values()) > 0 and counts["failed"] == 0
                                     and counts["skipped"] == 0 and counts["errors"] == 0)
        ok = proc.returncode == 0 and not changed and not missing and tests_ok
        no_report = "no report" if is_pytest and rep is None else ""
        results.append({"command_id": c["id"], "status": "pass" if ok else "fail", "exit": proc.returncode,
                        "files_written": len(written), "files_changed": " ".join(changed),
                        "files_missing": " ".join(missing), "new_untracked_files": " ".join(new),
                        "tests_passed": counts.get("passed", no_report), "tests_failed": counts.get("failed", no_report),
                        "tests_skipped": counts.get("skipped", no_report), "tests_errors": counts.get("errors", no_report)})
        print(f"{c['id']} {results[-1]['status']} exit={proc.returncode} written={len(written)} "
              f"changed={len(changed)} missing={len(missing)} {counts or no_report}", flush=True)

    final = tracked_state(workdir, files)
    status = {r["command_id"]: r["status"] for r in results}
    findings = []
    for r in rows:
        evidence = [e for e in r["evidence"].split(";") if e]
        records = [e for e in r.get("records", "").split(";") if e]
        reasons = []
        if not r["command_id"]:
            findings.append({"id": r["id"], "kind": r["kind"], "status": "no command", "reason": ""})
            continue
        ids_ = r["command_id"].split()
        for i in ids_:
            if status.get(i) != "pass":
                reasons.append(f"command {i} failed")
        passed_in = {}
        for i in ids_:
            for f, n in (reports[i] or {}).get("passed_in", {}).items():
                passed_in[f] = passed_in.get(f, 0) + n
        written = set().union(*(written_by[i] for i in ids_))
        for e in evidence + records:
            if final.get(e, (None, None))[1] != original.get(e, (None, None))[1]:
                reasons.append(f"{e} changed or missing")
            elif e in records:
                continue
            elif e.startswith("tests/"):
                if not passed_in.get(e):
                    reasons.append(f"no test in {e} passed under {r['command_id']}")
            elif e not in written:
                reasons.append(f"{e} not written by {r['command_id']}")
        for a in anchors:
            if a["id"] != r["id"]:
                continue
            path = workdir / a["file"]
            if not path.is_file():
                reasons.append(f"anchor file {a['file']} missing")
            elif a["text"] not in path.read_text(errors="replace"):
                reasons.append(f"anchor {a['text']!r} missing from {a['file']}")
        findings.append({"id": r["id"], "kind": r["kind"], "status": "fail" if reasons else "pass",
                         "reason": "; ".join(reasons)})

    out = workdir / "local" / "ledger_results"
    out.mkdir()
    write_csv(out / "run_commands.csv", results, list(results[0]))
    write_csv(out / "run_findings.csv", findings, ["id", "kind", "status", "reason"])
    names = ("run_commands.csv", "run_findings.csv")
    committed = {n: original.get((LEDGER / n).as_posix(), (None, None))[1] for n in names}
    differs = [n for n in names if committed[n] != hashlib.sha256((out / n).read_bytes()).hexdigest()]
    if write:
        for n in names:
            shutil.copy(out / n, ROOT / LEDGER / n)
    n_pass = sum(f["status"] == "pass" for f in findings)
    n_mixed = sum(f["status"] == "pass" and f["kind"] == "mixed" for f in findings)
    n_fail = sum(f["status"] == "fail" for f in findings)
    print(f"commands: {sum(s == 'pass' for s in status.values())} of {len(status)} pass; "
          f"findings: {n_pass} pass ({n_mixed} of them mixed: some numbers only in records), {n_fail} fail, "
          f"{len(findings) - n_pass - n_fail} without a command")
    print(f"ledger check: {len(problems)} problems")
    print(f"results identical to the copies committed at {rev}" if not differs else
          f"results differ from the copies committed at {rev}: " + ", ".join(differs))
    return 0 if not problems and n_fail == 0 and all(s == "pass" for s in status.values()) and not differs else 1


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
