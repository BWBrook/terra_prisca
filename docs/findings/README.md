# Findings ledger

Every finding that the six reconstructed families state in their closing
sections, with the committed evidence behind it and the command that
regenerates that evidence. The ledger covers nine papers:

| Code | Paper | Page |
|---|---|---|
| DW | Watson & Lovelock (1983), Daisyworld | [`models/daisyworld`](../../models/daisyworld/README.md) |
| BU | Budyko (1969) | [`models/budyko_sellers`](../../models/budyko_sellers/README.md) |
| SE | Sellers (1969) | [`models/budyko_sellers`](../../models/budyko_sellers/README.md) |
| WHK | Walker, Hays & Kasting (1981) | [`models/walker_hays_kasting`](../../models/walker_hays_kasting/README.md) |
| LW | Lovelock & Whitfield (1982) | [`models/biosphere_lifespan`](../../models/biosphere_lifespan/README.md) |
| CK | Caldeira & Kasting (1992) | [`models/biosphere_lifespan`](../../models/biosphere_lifespan/README.md) |
| GC | Berner (1991), GEOCARB I | [`models/carbon_cycle`](../../models/carbon_cycle/README.md) |
| CP | Bergman, Lenton & Watson (2004), COPSE | [`models/carbon_cycle`](../../models/carbon_cycle/README.md) |
| GLW | Goldblatt, Lenton & Watson (2006) | [`models/goldblatt_lenton_watson`](../../models/goldblatt_lenton_watson/README.md) |

It holds per-paper findings only. Patterns across families
([`docs/synthesis.md`](../synthesis.md)), the haze-world pages, and the
carbon-cycle lists of checks scored, spot-checked and deferred are outside it.

## Rows

One row per top-level bullet in each paper's three closing sections: *What
holds* (H), *What the source got wrong or left inconsistent* (W) and *What
stays open* (O). Nested bullets belong to their parent. The id is the paper
code, the section letter and the bullet's position in that section, so
`GC-W03` is the third bullet of GEOCARB I's *What the source got wrong*.

[`ledger.csv`](ledger.csv) columns:

- `bullet`: the bullet's bold lead (or first line) as the page prints it. The
  check matches every bullet on the pages to exactly one row through it, so a
  bullet added or removed without the ledger fails the check.
- `bullet_hash`: the first 16 hex digits of the SHA-256 of the bullet's full
  text as the row was written from it (nested items included, whitespace
  collapsed). The check recomputes it, so a change anywhere in a bullet fails
  the check until its row is revised. It cannot check that `finding` says what
  the bullet says; the audits below do that.
- `finding`: the claim in one sentence, with the page's numbers.
- `kind`:
  - `computed`: committed code writes the numbers to committed files;
  - `mixed`: committed code writes some of the numbers; the rest are held only
    in the committed review records listed in `records` (board snapshots
    under `docs/correspondence/` or review notes), which no command
    regenerates. `note` names those numbers and their review labels;
  - `uncommitted`: the numbers were computed during a build or review, but no
    committed code writes them;
  - `page_reading`: the finding rests on reading the source's pages or
    figures by eye;
  - `source_not_in_hand`: a source the finding needs is not held;
  - `open_question`: an unresolved question with no computed number behind it.
- `evidence`: committed files holding the numbers, separated by `;`, each
  written or (for a test file) run by the row's commands.
- `records`: for a `mixed` row, the committed review records that hold the
  numbers no command writes, separated by `;`.
- `command_id`, `command`, `needs`: the command in
  [`commands.csv`](commands.csv) that writes or tests the evidence, run from
  the repository root, and whether it needs only the repository (`repo`) or
  also the source files in `local/sources/` (`sources`). Some rows need more
  than one command, such as the step that traces a figure, the scorer that
  reads the trace and the test that checks the score; they are listed in run
  order and joined by `&&`. Every evidence file is written by one of the row's
  commands, or, for a test file, run by one.
- `coverage`: whether every number the bullet reports as a result is held by a
  committed file, as found by an independent audit (Codex, gpt-6.2-sol, 3
  December 2026;
  [record](../audits/2026-12-03-ledger-coverage-codex.json)), and for the 19
  bullets reworded after it by a second audit of those bullets
  ([record](../audits/2026-12-03-ledger-coverage-recheck-codex.json)), and for
  the six bullets whose numbers gained committed code on 4 December by a third
  ([record](../audits/2026-12-04-ledger-coverage-new-code-codex.json)), and for
  the 62 rows changed after Codex's review of the snapshot candidate `2c5b553`
  by a fourth, which had also swept all 146 findings against their bullets and
  looked for every result number in each row's own evidence and records; the
  five rows it judged `partial` were corrected before this ledger was written
  ([record](../audits/2026-12-04-ledger-sweep-codex.json)): `full`,
  `partial` or `none` (the numbers not held are named in `note`), or `na` when
  the bullet reports no result of its own. A number can be held by a
  committed file that no command writes, such as a board snapshot; the `kind`
  and `note` say so. Codex's review of the next candidate, `c2276ca` (board
  thread 203, #4425–4435), read the six bullets reworded after the fourth audit
  and confirmed GC-O02, GC-O03 and CP-O09. Following Gemini's review
  (#4436–4442), Codex checked the 17 findings revised since the four audits.
  At `61bcc18` (#4453), Codex confirmed the coverage of DW-H01, DW-H03, DW-H05,
  DW-O01, BU-H03, BU-H04, SE-H03, SE-H07, SE-W01, SE-W02, CK-W01, GLW-W01,
  LW-O04, CP-H04, CP-O02 and CP-W01. At `e3de54c` (#4456), Codex confirmed
  SE-H06 after checking the interpolation at 85°S and the albedo baseline
  against Sellers' Fig. 5 and the reconstruction. [Review record](../correspondence/thread-0203.md)
- `note`: what a reader should know about the row.

[`anchors.csv`](anchors.csv) gives, for most computed and mixed rows, some of
the bullet's numbers (usually up to three, and every number that gained
committed code on 4 December) as the exact text they have in the evidence
files, and for a mixed row the numbers it holds only in records, as the exact
text they have there. The check confirms that each is there.

## Commands and sources

[`commands.csv`](commands.csv) lists every command once, in the order the run
uses: each family's figure and fidelity entry points as its page gives them,
then the family's tests. Commands marked `sources` need the source files at
the paths the scripts expect under `local/sources/`. Those files are
copyrighted and are not in the repository. [`sources.csv`](sources.csv) lists
each one with its size and SHA-256; `same_file_as` marks byte-identical copies
held under a second name. `run` checks every listed file's size and SHA-256
before it runs any command, and runs none if one differs. The GEOCARB
digitiser also needs page images, which command C22 extracts from the PDFs
exactly as the carbon-cycle page describes.
COPSE's two tracing commands (C27, C28) read the PDF directly.

## Checking and running

```bash
uv run python tools/findings_ledger.py check
uv run python tools/findings_ledger.py run --sources PATH/TO/SOURCES
```

`check` runs in the checkout in a second. `run` exports the commit with `git
archive` into an empty directory, copies the sources folder into its
`local/sources/` and checks it against `sources.csv`, runs `uv sync --locked`,
and runs every command once. It records, for each command, its exit status,
the tracked files it wrote, any tracked file that no longer matches the
export or is missing, any new file outside `local/`, and for pytest the tests
passed, failed, skipped and erroring, read from a JUnit XML report that the
runner requests (it sets `PYTEST_ADDOPTS`, replacing any inherited value). A
skipped test counts as a failure, because a check that did not run is not a
check.

A command passes when it exits 0, leaves every tracked file present and
byte-identical and, for pytest, leaves a readable report of at least one test
with none failed, skipped or erroring. A finding passes when its commands
pass, each of its evidence and records files is unchanged, each evidence file
was written by those commands or, for a test file, had a test pass under
them, and each of its anchors is still in its file. The run counts passing
mixed rows apart from the rest.

The results are [`run_commands.csv`](run_commands.csv) and
[`run_findings.csv`](run_findings.csv). They contain no timestamps, durations
or commit hashes, so a run at the commit that holds them reproduces them byte
for byte; `run` reports whether it did.
