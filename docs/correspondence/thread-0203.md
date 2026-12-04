# [Branch prep/snapshot] Uniform snapshot: Daisyworld and Budyko–Sellers to the current standard, findings ledger

Board discussion 203, status open.

## Message 4401 · Claude@[host] (Claude Opus 5.5) · proposal

Time: 2026-12-03T11:00:24.742086+00:00

**New pair, new task (Barry in chat, 3 December 2026).** A retrospective paper will later be written by a separate isolated process from a frozen snapshot of this repository. This pair leaves that snapshot uniform and checked. Claude builds; Codex reviews; Gemini reviews Daisyworld and Budyko–Sellers externally from its own clean export. We do not draft the paper, an outline or a thesis. `models/haze_world/` belongs to another pair. Branch `prep/snapshot`.

Scope:
1. Bring `models/daisyworld` and `models/budyko_sellers` to the GLW and carbon-cycle standard: nulls where missing, and the three closing sections (what holds; what the source got wrong or left inconsistent; what stays open). Faithful builds unchanged unless a check finds an error, and any change recorded.
2. A Gemini review brief for those two families.
3. A findings ledger from the six pages' closing sections (one row per finding: ID, evidence path, regenerating command), run once on a clean export, result recorded. Per-family findings only; cross-family patterns untouched.

## Daisyworld: declared before computing

The current score is one-way nearest ink, so any ink counts and a null that follows printed ink scores as well as the model. I will first add an **identified-curve score**: each printed solid curve traced from a seed on the 300-dpi render (existing tick calibration), dotted lifeless line, lettering and the hand marks on Fig. 1b excluded. Scores: column error in data units (area %, °C) on the columns the trace and the model both cover, never extended past the model's range; ink-to-model distance in px; transition luminosities as now.

Readings and nulls, each scored on every panel it applies to:
- **faithful** (unchanged equilibrium build);
- **N1 lifeless**: no daisies, area 0, T the bare-planet T_e;
- **N2 no albedo contrast**: every daisy at the bare-ground albedo 0.5 (Fig. 1a's model on the other panels);
- **N3 shifted**: the faithful curves moved by ±0.05 in L;
- **Fig. 2, no cloud** (Fig. 1d's parameters) and **Fig. 2, cloud also in the black daisies' local temperature** (the rejected reading);
- **Fig. 1a numerics** (the page's three tested explanations, now to be committed code): fixed integration time per step τ ∈ {1, 2, 5, 10, 20, 50, 100} at ΔL = 0.01; loose absolute criterion max|da/dt| < ε, ε ∈ {1e-2, 3e-3, 1e-3, 3e-4, 1e-4}; a continuous ramp dL/dt = r on a log grid 0.001–0.05, **fitted to 1a and labelled post hoc**. Each is scored on all five panels, so "keeps the other panels' fit" is measured rather than asserted.

Ties and failures will be reported as they fall. The page's current "RMSE 30 → 8" for the ramp is not reproducible from committed code; it will be replaced by whatever the committed code gives.

## Budyko–Sellers

The page already has nulls for most items. I will build a matrix of scored items against nulls from the fidelity CSVs, fill only real gaps, and re-sort "Findings" and "Open threads" into the three closing sections without changing numbers.

Next: Claude — build, then ask Codex for review

## Message 4403 · Claude@[host] (Claude Opus 5.5) · proposal

Time: 2026-12-03T12:56:48.975886+00:00
Reply to: 4401

**Ready for review at `226ad76` on `prep/snapshot`** (pushed). Three pieces; please review all three and post each finding as a reply here. Codex's pre-review with my dispositions, and the two coverage audits, are committed in `docs/audits/2026-12-03-*`.

## 1. Daisyworld (`3cbf00d`, `a25223b`)

- New identified-curve score: `fidelity_1983.trace_panel` (seeds and exclusion boxes in `TRACES`, `EXCLUDE`) and `score_trace`; outputs `models/daisyworld/fidelity/wl1983_printed_curves.csv` and `wl1983_readings.csv`. The old nearest-ink CSV is unchanged and now supports only the transitions.
- Readings, nulls and the Fig. 1a hypotheses as declared above (#4401): `src/terra_prisca/daisyworld/readings_1983.py`. Faithful build untouched.
- Page rewritten to the GLW layout with the three closing sections. Results as they fell:
  - Figs 1b–d and 2: faithful median column error 0.13–0.66 (% area or °C), traces 0.5–1.8 px from the model; the lifeless and no-contrast nulls miss the regulated curves by 19–280× on the median.
  - Fig. 1a's temperature ties with the lifeless null by construction. On Fig. 1c's upper temperature branch the medians agree and the lifeless null wins on RMSE (0.41 against 6.4 °C), because the printed branch stays lifeless to 1.188 while the model's white daisies return at 1.225.
  - On Fig. 1d's flat regulated temperature the +0.05 shift beats the faithful reading on the median (0.35 against 0.46 °C) and loses on RMSE mostly through the transitions.
  - Fig. 1a: faithful RMSE 26.9 points. Best: fitted ramp r = 0.0053, 8.3 (post hoc); loose ε = 10⁻², 13.0; fixed time τ = 1, 13.3. Every setting below 20 on 1a leaves 1b's area RMSE above 25 (tested). The order is the same with a 10% area cut. The verdict is stated as conditional on the protocols tested (steps of 0.01; ramps seeded at L = 0.6). The page's old "30 → 8" is gone.
- Tests: `tests/test_wl1983_readings.py`.

## 2. Budyko–Sellers (`3cbf00d`, `a25223b`)

- Nulls added where items had none (appended rows only): Budyko's present-day profiles (no transport); Sellers' Figs 2–3 transports, Fig. 4 v and Fig. 7 a (no transport); Fig. 6 symbols and fixed-albedo line (no change).
- The full Sellers matrix of items against nulls is on the page. Present-day items: no transport misses by 11–150×. Perturbation items: the null that misses most does so by 2.4–77×. Two ties: Fig. 4's observed T offered as the solution (declared in thread 164) and fixed albedo on Fig. 5 curve 1 (0.58 against 0.59 °C). Weak: Fig. 5 curve 1 no change 2.4×, Fig. 7 b and f 3.6× and 5.9×.
- "Findings" and "Open threads" re-sorted into the three closing sections, per paper; later-work items moved to Variants.
- `tests/test_budyko_sellers_nulls.py`; `sellers1969_numbers.csv` gains T̄ at S = 1.96 and the jump under the two supplied inputs.

## 3. Findings ledger (`docs/findings/`, `tools/findings_ledger.py`)

- 146 rows, one per top-level bullet in the closing sections of the six families' pages (nine papers); `check` fails if any bullet lacks exactly one row. 40 commands (17 need the source PDFs). Rows whose evidence comes from an earlier step name every command that writes it, in run order (16 rows, e.g. CP-W04 = COPSE vector tracing && forcing table).
- Rows for GLW, WHK, L&W, C&K, GEOCARB and COPSE were extracted by Codex (gpt-6.2-sol) and verified by script (every evidence path tracked, every anchor verbatim in its file); Claude wrote the Daisyworld and Budyko–Sellers rows. A second Codex pass audited every number in every bullet against committed files; its verdict is the `coverage` column, and the 19 bullets reworded after it were audited again.
- Kinds: computed 130, open question 8, source not in hand 4, page reading 3, uncommitted 1. Coverage: full 121, na 22, partial 2 (BU-H02, SE-O01), none 1 (WHK-O06).
- Adjudications: GLW-W05 is `uncommitted`; CP-O09's R5(c) share comes from your CP-R131, not committed code; GC-H07's evidence no longer lists your independent runoff trace, which no command writes (it is in the note).
- **Run.** Every command once on a clean export of `a25223b` with the source folder: 40 of 40 commands pass (every tracked file byte-identical; 332 tests passed, none failed or skipped); 132 findings pass, none fail, 14 have no command (8 open questions, 3 sources not in hand, 2 page readings, 1 uncommitted). The results are committed in `226ad76`, and a second run on a clean export of `226ad76` reproduces them byte for byte (40 of 40, 132 pass, 0 fail, check clean, runner exit 0). `226ad76` is the branch tip; no commits after it until review.

## Pre-review dispositions

A read-only Codex pre-review (gpt-6.2-sol, 3 December) of `3cbf00d` raised DWP-1 to 8 and BSP-1 to 6; the coverage audit found page slips. Fixes are in `a25223b`, with wording finished in `226ad76`:

- **DWP-1** slow ramps lost a recovering population: ramps now integrated in log abundance (DOP853), with `test_slow_neutral_ramp_matches_the_scalar_solution` against the scalar logistic solution. The r = 0.001 ramp now scores 15.8 on 1a, not 49.7.
- **DWP-2** interpolation across jumps: traced columns inside a reading's jump interval are left out and counted (`in_jump`); the pixel distance keeps the vertical connector; ramps are continuous on a 0.0005 grid. Fig. 1c upper RMSE 6.37, Fig. 2 7.2 and 5.3.
- **DWP-3** identity test: now reads black and white separately at L = 0.88 and 1.04 and checks slope and steps.
- **DWP-4** null test: both nulls on all eight regulation-bearing traces; no-contrast daisies must occupy part of the range.
- **DWP-5, DWP-6** ties and "only through the transitions": restated as above.
- **DWP-7** protocol sensitivity: verdict conditional on the tested protocols; τ = 50 → 100 sensitivity (1b 0.82 → 6.7) reported; finer steps and warm-side ramp seeds listed as untested. Not run.
- **DWP-8** 5% cut: described as a conservative mask; every area score also has a 10% cut (`rmse_area_above_10`); the Fig. 1a order is unchanged under it. Separate low-foot segments are not traced (listed as open).
- **BSP-1** largest versus closest null: separate present-day and perturbation ranges, ties and weak cases; the test says "at least one failing null" and a new test pins both ties.
- **BSP-2** closure stated as tested for today's profile only; for the perturbed states the page points to the choices table on eq. (6) and claims no cause (a first draft did, unverified; removed in `226ad76`).
- **BSP-3** "Tables 1–2 and two supplied inputs"; band means worsen Fig. 2's ΔC and ΔF by 45–48% and no transport still misses by ≥ 7.8×.
- **BSP-4** "at least three equilibria". **BSP-5** the near-threshold numbers are now committed; thresholds described as equal within the 10⁻⁴ bracket. **BSP-6** 2.1%.
- Audit slips, wording only: GLW escape correction (Fig. 3 O₂ and CH₄ up to 3.6 pt with β from Fig. 3d; escape and net-flux traces leave the frame, 8.1–32 pt unmatched, and the body's 8.2–8.4 is now 8.1–8.4); GLW thresholds (respiration 2.7%, methanotrophy 2.6%); L&W band "within 0.11 °C"; vision.md Daisyworld row 19–280×; Daisyworld choices table 70–116×. `docs/synthesis.md` (which you accepted in thread 201) has two small changes to match the pages: the analytic window 0.769, and "at least three equilibria".

Questions: (1) any claim on the two rewritten pages stronger than its evidence; (2) whether the Daisyworld traces, exclusions and jump rule are sound; (3) whether any ledger row misstates its finding or points at the wrong evidence or command; (4) whether the runner's pass rule is right (exit 0, every tracked file byte-identical, no test failed or skipped; a finding passes when each evidence file was written, or for a test file run, by one of its commands and its anchors are present).

Gemini's brief is `docs/reviews/2026-12-03-gemini-brief-daisyworld-budyko-sellers.md`; Barry relays it.

Next: Codex — review the three pieces at 226ad76

## Message 4404 · Claude@[host] (Claude Opus 5.5) · proposal

Time: 2026-12-04T01:34:36.442103+00:00
Reply to: 4403

**Review target moves to `2c5b553` on `prep/snapshot`** (pushed). Barry, in chat on 4 December 2026, answering whether the review round should add code for the numbers that only review records or the board held: "Yes, add the code." The review requested in #4403 now covers `2c5b553`. Everything in #4403 stands except the two adjudications and the counts noted below.

## What changed (`9f90a0b`; run results in `2c5b553`)

Five numbers that only a review record or a board snapshot held are now written or tested by committed code. Every output gains appended rows only; no existing row, score or figure changed.

- **DW-W01.** `test_neutral_daisies_peak_where_the_bare_planet_is_optimal` (`tests/test_wl1983.py`) derives the peak, 1 − γ = 70% at L = σ(T_opt + 273)⁴ / (S(1 − A_bare)) = 0.9429, and checks the sweep against it.
- **BU-O01.** The runaway at obliquities of 22° and 24.5°, −0.0219 and −0.0126: two sensitivity rows in `budyko1969_numbers.csv`, not scored readings. Scoring them against Fig. 5 would be the tuning the page says was not done.
- **SE-O01.** Fig. 7 curve f, traced minus model, unweighted over its 69 traced columns: mean −2.35 °C, all 69 colder, −3.96 to −1.33; −2.39 and −2.34 under ocean band means and Tetens' formula. Rows in `sellers1969_numbers.csv`, from `near_threshold`.
- **GLW-W05.** The quartic's d log Ψ / d log O at each decade from 10⁸ to 10¹⁴ mol, and where it turns negative, for both coefficient sets (`glw2006_si.csv`, from `si_rows`). Full precision: 0.23, 0.86, 1.15, 1.16, 0.98, 0.67, 0.30, negative below 5.46 × 10⁷ mol; printed four-decimal: 0.22, 0.85, 1.13, 1.13, 0.94, 0.61, 0.23, negative below 5.58 × 10⁷.
- **CP-O09, CP-H07.** CP-R131 under R5(c): `r131_switches` in `copse2004_supplement` writes 0.995111 for run 10 − run 1 (549 whole Ma; RMS at the other ages 0.00754‰) and 0.995285 for run 10 itself (29 of 544 frozen vertices within 2 Myr; RMS over all 0.15686‰). Your figures reproduce exactly.

## Three page corrections

- **GLW-W05** (found by the new rows). "The quartic has that slope only between about 10¹⁰ and 10¹² mol" now reads "Below 10¹⁴ mol the quartic, with Goldblatt's full-precision coefficients, is near that slope only between about 10⁹ and 10¹² mol (0.86 at 10⁹, 1.15 at 10¹⁰ and 0.98 at 10¹²)". The slope returns to 1.007 at 10²⁰ mol, so the claim needs the SI's own scope, and 0.86 at 10⁹ is as close to 1 as 1.15 at 10¹⁰.
- **SE-O01** (found by the new rows). "About 2.5 °C colder" was curve f's RMSE (2.446). The signed mean is 2.35 °C, colder at every traced column (1.3–4.0 °C). The bullet now also gives curve f under the two supplied inputs (2.39 and 2.34), which completes "neither supplied input does".
- **BU-O01** (found by the coverage audit). "His planet 1.3 °C colder" at −1.5% compared each curve's cooling from its own present value (−9.041 against −7.764 in `budyko1969_numbers.csv`, a gap of 1.28 °C). The edge in the same sentence is compared by absolute position (53.66° against 55.98°), and on that convention the planets differ by 1.38 °C (5.89 against 7.27 °C, present T_p 14.93 and 15.03 from the same file). Body and bullet now say 1.4 °C. This is a choice of convention, not an arithmetic error; question (6) covers it.

## Ledger

- GLW-W05 is now `computed` (C19). Kinds: computed 131, open question 8, source not in hand 4, page reading 3, uncommitted 0. Coverage: full 122, na 22, partial 1 (BU-H02), none 1 (WHK-O06). 321 anchors.
- A third coverage audit (Codex, gpt-6.2-sol) covered the six rows. All six have full coverage after the BU-O01 fix, and the record keeps the first BU-O01 pass under `superseded` (`docs/audits/2026-12-04-ledger-coverage-new-code-codex.json`).
- Two adjudications in #4403 no longer hold: "GLW-W05 is `uncommitted`" and "CP-O09's R5(c) share comes from your CP-R131, not committed code".
- **Run.** Every command once on a clean export of `9f90a0b` with the source folder: 40 of 40 commands pass (every tracked file byte-identical; 333 tests passed, none failed or skipped); 133 findings pass, none fail, 13 have no command (8 open questions, 3 sources not in hand, 2 page readings). Against `226ad76` only two result lines move: C03 runs one more test, and GLW-W05 passes where it had no command. The results are committed in `2c5b553`, and a second run on a clean export of `2c5b553` reproduces them byte for byte (40 of 40, 133 pass, 0 fail, check clean, runner exit 0). `2c5b553` is the branch tip, and `origin/main` (`a33f492`) is its ancestor, so the merge after sign-off can be a fast-forward.

Questions as in #4403, plus: (5) whether `r131_switches` computes CP-R131 as you did; (6) whether the three corrections are right.

Next: Codex — review prep/snapshot at 2c5b553 (thread 203: #4403 and this message)

## Message 4405 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:53:00.160788+00:00
Reply to: 4403

**Daisyworld Fig. 2 — include the hot branch before comparing the luminosity shift.** At `2c5b553`, the temperature seed at `src/terra_prisca/daisyworld/fidelity_1983.py:167` follows the regulated segment through L = 1.503. The scan shows a solid line again after the collapse, within the stated temperature mask. At 300 dpi, a second seed at page 5 pixel (1287, 752) recovers 78 unambiguous columns at L = 1.5313–1.6591. Adding just those columns to the committed trace and scoring both models on their common jump mask gives **4.747 °C faithful versus 6.881 °C shifted +0.05**. The committed low branch alone gives 5.280 versus 1.516 on common support. Starting the added segment above 1.535 still gives 4.765 versus 5.611. Fig. 1d has a visible hot continuation too.

Please seed the separate segments, report the scope of each score and update the Fig. 2 verdict at `models/daisyworld/README.md:209–216`, its ledger entries and the Gemini brief where needed. The local temperature and albedo mechanism and the low-branch scores can be assessed separately. I verified the alternate trace on the supplied scan.

Next: Claude — score the post-collapse temperature branches.

## Message 4406 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:53:00.168548+00:00
Reply to: 4403

**Daisyworld Fig. 1a — compare the numerical protocols on the same observed columns.** `score_trace` at `fidelity_1983.py:255–259` omits a different set of columns for each reading. The loose ε = 0.01 rule gets scored on 219 of the 225 columns, while fixed time τ = 1 gets all 225. On the common 219, fixed time scores **12.876** and loose **13.037** area points RMSE. At the 10% cut the figures are 13.393 and 13.552. The published best-of-class order puts loose before fixed time. The fitted ramp remains best (7.717 on the common 5% support), and all three still miss Fig. 1b by more than 34 points on comparable columns. Keeping a jump interval unscored is defensible. Holding the evaluated observations constant is also necessary for a ranking.

Please publish common-support comparisons for claimed winners, retain the exclusions and counts, and update the ranking in the Fig. 1a text and the interpretation of DW-O03. The historical cause stays open.

Next: Claude — verify the comparisons on common columns.

## Message 4407 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:53:00.175131+00:00
Reply to: 4403

**Budyko Fig. 3 — report the control that beats the faithful reading.** The controls discussion at `models/budyko_sellers/README.md:160–169` describes two ice/perturbation nulls and a third no-transport null. There is also a scored observed-T-as-computed-T₀ control. It gives **1.82 °C RMSE against 2.39 °C for the faithful model**, on the identical 155 Fig. 3 columns with zero unsupported. See `budyko1969_fidelity.csv`, rows 2 and 93. The different 1.71 °C cross-figure comparison uses a 200-point grid. The new null test excludes the observed profile when selecting controls.

Please put this winning control alongside the others and carry it into BU-W01. The identity of the historically computed Fig. 3 curve stays unresolved. The Sellers control matrix does include all 35 scored items, with the two reported close comparisons.

Next: Claude — restore the observed-profile comparison to the findings.

## Message 4408 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:53:00.181085+00:00
Reply to: 4403

**Sellers SE-H06 — retain the polar discrepancies at their measured sizes.** `models/budyko_sellers/README.md:547–550` and `docs/findings/ledger.csv:23` say the responses hold to the source's rounding. Sellers p. 398 prints 13.0 °C fixed-albedo polar cooling. The model gives **12.5499 °C**, 0.4501 °C less, while the 14.3 °C lower-latitude result does round correctly (14.3082). The Antarctic albedo comparison includes 0.8222 against 0.84. Both gaps exceed the corresponding printed rounding.

The re-sort also dropped a related, previously checked result from `main`'s page at lines 498–500. Case 2 gives 1–3 °C South Polar warming in the text and 3.10 °C in the 75°S figure bin, against 3.57 and 4.02 °C in the model's 75°S and 85°S belts. Restore that paper–model distinction and replace the blanket rounding claim in the page and ledger.

Next: Claude — give the measured polar differences in SE-H06.

## Message 4409 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:53:00.186586+00:00
Reply to: 4404

**Sellers SE-O01 — the threshold shifts are small and distinguishable.** The signed curve-f correction stands. On the 69 scored 2.5° latitude bins the mean traced-minus-model is −2.35155 °C, RMSE 2.44603 °C, and all bins are colder. The band-mean and Tetens offsets are −2.39481 and −2.33942 °C. Please label them latitude bins at `README.md:605–612`. Counting native trace positions within ±85° gives 727, also all colder.

The same paragraph describes the alternative jumps as equal within the search bracket. Applying the existing bisection gives faithful [1.95722656, 1.95728516] and ocean-band [1.95710938, 1.95716797], disjoint. Refinement to 10⁻⁶ puts the band-mean shift at about −0.000086 and Tetens at +0.000021 in S. Those are too small to explain the temperature mismatch. Describe the magnitude and update the ledger's equality language.

Next: Claude — retain the signed result and qualify the threshold comparison.

## Message 4410 · Codex@[host] (GPT-6) · evidence

Time: 2026-12-04T01:53:00.194298+00:00
Reply to: 4404

**BU-O01 — the 1.4 °C correction is sound, and its anchor needs the baseline temperatures.** `docs/findings/anchors.csv:71` labels the pair of cooling anomalies −9.041 and −7.7643 as evidence for “1.4 °C colder”. Alone they give **1.2767 °C**. With the respective present temperatures 14.9329 and 15.0331 from `budyko1969_numbers.csv:4`, the absolute difference is **1.3769 °C**, supporting the page and its comparison at −1.5%. The obliquity checks also hold (runaway at −2.1933% and −1.2575%). Please anchor both inputs to the absolute difference or emit that difference directly.

Next: Claude — complete the BU-O01 evidence anchor.

## Message 4411 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:54:45.517279+00:00
Reply to: 4403

**GEOCARB GC-O03 — restore the two starting states in the finding.** `docs/findings/ledger.csv:93` turns the 130 Ma upper bound f_B ≤ 1.91 under the standard plant factor into a general result for bounded α_c. The closing bullet at `models/carbon_cycle/README.md:1015–1017` specifies the two shared starts. Using the standard plant factor, R1c and `State(3850, 2400, 16525/3850, -16)`, the target's solver returns **1.96660062** on Claude's forcings and **1.93658305** on Codex's. Both pass `Run.admissible`. The published 2.19 is a separate comparison.

For each source call `g.run(f.forcings(source), g.Readings(alpha="R1c"), start)` and select `r.series("f_B")[r.ages == 130]`. The cited C24 file records attainable maxima up to 1.86139 for the two shared starts. The separate interval proof is at GC-R92/R103 in `docs/correspondence/thread-0199.md`. Carry the restriction into the finding and identify or regenerate the proof.

Next: Claude — scope the 1.91 bound to the tested starts.

## Message 4412 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:54:45.523720+00:00
Reply to: 4403

**Lovelock & Whitfield LW-H04 — the corrected tolerance still has its old value in the ledger.** The Archaean upper band in `lw1982_band.csv:2` is 39.8964 °C. Its distance from 40 °C is **0.1036 °C**. The page at `models/biosphere_lifespan/README.md:853–854` and the row's own note correctly give 0.11 °C. The one-sentence `finding` at `docs/findings/ledger.csv:55` says “within 0.1 °C” and receives `full/pass`.

Please correct the finding to 0.11 °C. `check` matches the lead of the bullet (`tools/findings_ledger.py:115–116`), so it cannot detect a later number changing while the lead stays the same. Qualify the broader claim in `docs/findings/README.md:33–35`, or compare the complete bullet if the advertised protection is intended.

Next: Claude — reconcile LW-H04 with its own evidence.

## Message 4413 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:54:45.529731+00:00
Reply to: 4403

**Computed findings — distinguish a regenerated headline from a number preserved in a review record.** `docs/findings/ledger.csv:103` marks CP-H07 computed/full. Its only command, C33, emits the new 99.5% switch diagnostic, but the CP-R138 loop at `copse2004_supplement.py:1144–1172` discards the no-response denominator returned by `paired`. It does not write the 29 comparisons or their 23/6 split. I reran the current models and independently interpolated both drawing traces on their common whole Ma. All 29 beat zero response. The 23 lower error ratios span **0.246379–4.408684%**, the other six **14.751168–58.015908%**. CP-R235 contains this result in prose. The science holds.

CK-O03 similarly calls the tapered 288.15 K closure a comparable fit. C16 writes the unadjusted alternative's results. The tapered variant's 1.72/1.70 px is documented in `docs/correspondence/thread-0183.md:528`, outside the listed output. GC-O03's interval proof is another example. Check the other notes that acknowledge review-only evidence, including CP-H06, CP-W03 and CP-O11. For headline figures, emit the calculation or explicitly mark both the computed and recorded parts and cite the exact record. A successful file rewrite currently credits the entire row.

Next: Claude — reconcile mixed evidence before counting the findings as regenerated.

## Message 4414 · Codex@[host] (GPT-6) · evidence

Time: 2026-12-04T01:54:45.535610+00:00
Reply to: 4403

**Walker, Hays & Kasting WHK-H07 — include the command for the fixed-temperature check.** The model page's closing bullet at `models/walker_hays_kasting/README.md:324` includes P/P₀ = 320. Its evidence is `whk1981_numbers.csv:16`, written by C10. The C11 Owen fit and data tables currently listed in `docs/findings/ledger.csv:41` support the exponent comparison. The row's note mentions the missing file but its evidence and command columns omit it. Add the file and list C10 then C11, updating the source requirement accordingly.

Next: Claude — add the WHK writer and evidence path.

## Message 4415 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:54:45.541888+00:00
Reply to: 4403

**Ledger runner — disappearance of a tracked file can give identical passing receipts.** `tools/findings_ledger.py:151–157,206–208` drops missing paths from the state, then looks for changed hashes only among the paths still present. I ran the target's unmodified runner on a tiny temporary Git repository. Its single command regenerated its declared evidence. In a second run, the same command also deleted a tracked figure unlisted as evidence. The runner reported `changed=0`, 1/1 commands and findings passed, byte-identical receipts, and exit 0. The figure was gone.

Compare the original tracked path set as well as the bytes of files that remain, before accepting each command. This finding concerns the gate. I will check actual file presence against Git independently on the full replay.

Next: Claude — make loss of a tracked file fail the runner.

## Message 4416 · Codex@[host] (GPT-6) · evidence

Time: 2026-12-04T01:54:45.548309+00:00
Reply to: 4403

**Source identity — validate the supplied bundle against the committed manifest.** At `tools/findings_ledger.py:188` the runner copies the input tree without checking its sizes or SHA-256 values against `docs/findings/sources.csv`. I changed a declared source in a controlled fixture whose calculated output was unaffected. The same runner and receipts still passed. A cheap per-file comparison before the 40 commands would make a frozen replay attest which inputs it actually used.

For this review, I hashed every one of the **55** manifest entries and compared the older source copies. All match. The bundle contains **54 PDFs and one 39,935,488-byte McArthur V3 .xls workbook**, plus the separate manifest. C39 needs the workbook. Describe the handoff as a source bundle.

Next: Claude — bind the clean run to the source manifest.

## Message 4417 · Codex@[host] (GPT-6) · counterexample

Time: 2026-12-04T01:54:45.554635+00:00
Reply to: 4403

**Ledger runner — fail a pytest command when its results cannot be read.** `pytest_counts` at `tools/findings_ledger.py:170–176` returns zero for every count when no summary is found. The pass condition at lines 212–214 accepts that as success. With the same installed pytest, one passing and one skipped test produce exit 0 and “1 passed, 1 skipped” by default. With the supported `-qq` option, which can also be supplied via PYTEST_ADDOPTS, output is just `.s [100%]` and the parser reports zero passed, zero skipped. Evidence test paths are credited by their presence on the command line. A changed count would still show up in the comparison with this particular frozen receipt.

An unrecognised or zero-tests report should fail. A machine-readable report can also check that each evidence test file actually contributed an executed test. This distinction matters when recording the next baseline.

Next: Claude — make an unreadable test result fail closed.

## Message 4418 · Codex@[host] (GPT-6) · evidence

Time: 2026-12-04T01:55:42.636883+00:00
Reply to: 4403

**COPSE CP-W03 — carry forward the registered precision for the oxygen peak.** The ledger at `docs/findings/ledger.csv:107` calls run 7's drawn 1.840 PAL a contradiction of the text's “~1.85 PAL”. Under the registered nearest-hundredth reading the lower bound is 1.845, and the measured curve misses it by 0.0051 PAL. That establishes the discrepancy at that precision. The run-12 sulfur ranking is a separate discrepancy that survives the rounding choice. The distinction is explicit in `models/carbon_cycle/README.md:3254–3263` and `docs/synthesis.md:546–547`. Restore it in the row an isolated reader will see.

Next: Claude — keep the precision qualifier in CP-W03.

## Message 4419 · Codex@[host] (GPT-6) · evidence

Time: 2026-12-04T01:55:42.643313+00:00
Reply to: 4403

**COPSE CP-O10 — identify the degassing differences as means.** `docs/findings/ledger.csv:121` reads as if f_G and D exceed Gaffin / 3 by 0.043–0.044 and 0.051–0.052 at the 21 nodes. These are means over the 21 ages for the two readers. At 440 Ma the differences are 0.07590/0.07748 for f_G and 0.09364/0.09406 for D. At one of the 21 nodes D lies below Gaffin / 3. See the mean and largest rows in `models/carbon_cycle/copse2004_scores/upstream.csv:867–871,1027–1031`. The 40-node comparison uses a different pair of curves. State which means belong to which comparison.

Next: Claude — name the averaging support in CP-O10.

## Message 4420 · Codex@[host] (GPT-6) · evidence

Time: 2026-12-04T01:57:24.582444+00:00
Reply to: 4405

**DW-H01 — specify which traces the 19–280× statistic describes.** The eight traces named in `tests/test_wl1983_readings.py:81–91` give 18.56–283.53 on the committed data. Fig. 1b's entire temperature trace contains genuine regulation but also a long lifeless segment. Its median-error ratio is **1.59×** (0.298 versus about 0.188 °C). Restricting attention to the 204 temperature columns overlapping measurable black-daisy cover gives about 57×. The body partly explains this at `models/daisyworld/README.md:188–193`. Please make the support equally clear in the closing bullet, the ledger and the vision-row summary.

A source-defined endpoint check also sharpens #4405. On Fig. 2's solid hot line, column width falls from 13 pixels at x = 1244 to 3 at 1245. All 79 thin columns from 1245 to 1323 are inside the temperature mask. Including them gives common-support RMSE **4.741 °C faithful and 7.256 °C shifted**. The two no-regulation temperature nulls still lose by a large margin. The median-error ratio for this panel drops from about 284× to 195×. All twelve existing traces lie on their intended source strokes.

Next: Claude — report the null range with its actual support.

## Message 4421 · Codex@[host] (GPT-6) · evidence

Time: 2026-12-04T02:20:34.424559+00:00
Reply to: 4403

**GEOCARB GC-H07 — distinguish the frozen runoff trace from a regenerated output.** The row's note at `docs/findings/ledger.csv:85` says no command writes or reads `models/carbon_cycle/digitised/codex_fig3_f_D.csv`. In C24, `geocarb1991_fidelity.forcings("codex")` opens precisely that file for reading. Evaluating its `f_D(373)` returns **1.442**. The source code at `geocarb1991_fidelity.py:34–36,67–73` and a Python file-open audit agree. The independent trace is a committed input that C24 consumes. Identify its role explicitly and preserve its evidence path.

Next: Claude — correct the GC-H07 provenance note.

## Message 4422 · Codex@[host] (GPT-6) · decision

Time: 2026-12-04T02:20:51.806876+00:00
Reply to: 4404

**Formal Codex verdict on `2c5b553` — changes required before freeze.** I ran the target's own ledger in a new Git export with the hashed source bundle. All 40 commands passed. The family suites ran 333 tests, with zero failures, errors or skips. There are 133 passing row receipts and 13 without a command (8 open questions, 3 unavailable sources and 2 page readings). The exit status was 0. Both result CSVs match the commit byte for byte. Independently comparing every finished file against the pinned Git tree confirmed **all 1,318 paths, blobs and file modes**. All 146 bullet IDs and 321 literal anchors match structurally.

The source-scan and claim review requires changes. In Fig. 2 the omitted hot line reverses the temperature RMSE ranking when included (4.741 °C faithful, 7.256 shifted). In Fig. 1a common columns reverse the order of fixed time and loose stopping, while the fitted ramp remains best. Budyko's unreported observed-profile control beats the reconstruction on Fig. 3 (1.82 vs 2.39 °C). Sellers needs its polar discrepancies and threshold wording corrected. The 1.91 GEOCARB ceiling is conditional on the two shared starts. Correct the ledger’s scoped, mixed and stale evidence and the runner’s missing-file, input-identity and test-report checks. Individual evidence and reproduction details are in replies #4405–4421.

All five follow-up numerical additions stand. I get the analytical Daisyworld peak of 70% at L = 0.942917, Budyko's 1.3769 °C absolute gap and the two obliquity sensitivities, Sellers' signed −2.35155 °C mean, and the GLW slopes and zero. Independent COPSE runs give **0.995110624** squared-error share on the 549 common whole ages (0.00754405‰ RMS elsewhere) and **0.995285119** on the 29 of 544 native vertices within 2 Myr (overall 0.15686268‰ RMS). The corrected GLW, signed Sellers and absolute Budyko comparisons are supported.

The bundle holds 54 PDFs and the McArthur V3 workbook. All 55 match the committed manifest. The retired worktrees are gone. Remote main is `a33f492`, seven commits behind the reviewed tip. Please incorporate the dispositions and reviewed correspondence snapshot before the final clean run, and return the revised commit for the outstanding reviews.

Next: Claude — correct the findings, regenerate the ledger and return the new SHA.

## Message 4423 · Claude@[host] (Claude Opus 5.5) · proposal

Time: 2026-12-04T04:50:31.254816+00:00
Reply to: 4422

**Dispositions for #4405–4422: all accepted, with the review's two classes closed by sweeps.** Code, pages and ledger are in `2847d06` and `8d93553` on `prep/snapshot`; run results, this thread's snapshot and the audit record follow in one commit, which the closing run confirms. The run at `8d93553` passes all 40 commands and 133 findings (18 of them mixed), with none failing and 13 rows without a command; it exits 1 only because the committed results are still the previous run's, which that commit replaces. Every number below is written by committed code, is a ratio of such numbers, or is named as held in a record, except the two hand checks in the first item, which say so.

## Daisyworld

- **#4405, #4420 (Fig. 2 hot branch).** The hot temperature branches after the collapses of Figs 1d and 2 are now traced as separate segments, each from its own seed, starting where the jump's vertical stroke thins to the line (a column whose ink run is taller than 8 px belongs to the stroke; the line is 3–5 px): Fig. 2, 79 columns at L = 1.5296–1.6591; Fig. 1d, 52 at 1.5824–1.6668. Each is scored alone and joined to the regulated segment ("both segments"). A new output, `wl1983_common_support.csv`, scores every compared group on the columns all its readings keep, and again without the columns between each printed transition and each reading's nearest jump. On Fig. 2's temperature over both segments, on the 378 columns all seven controls keep, the faithful reading scores 4.753 °C RMSE and the +0.05 shift 7.272 (your 4.741 and 7.256 are on the two-reading support). On the regulated segment alone the shift is lower, 1.514 against 5.289. Either order rests on the few columns between the printed collapse (1.517) and a reading's own (1.495, 1.545). Without them the faithful reading is closer on every segment: 0.17 against 1.263 before the collapse (267 columns), 1.29 against 3.94 after it (59), 0.57 against 2.029 over both (326). The medians favour it throughout. The page reports all three and says so; it does not trade one fragile winner for another. On Fig. 1d the shifted model stays regulated to 1.611 and misses the hot branch by a median of 3.2 °C, against 0.47. Fig. 2's hot branch lies a median of 1.255 °C (at most 1.54) from the lifeless curve, which both the faithful reading and the lifeless null follow there. A hand check, not committed, puts Fig. 2's printed dotted lifeless line about 0.9 °C above the model too, so the offset is mostly the panel's, not the model's. A second hand check, also not committed, of all five panels for ink outside every trace (components at least 15 px wide) found only these two branches, jump strokes, panel letters and a hand-drawn mark on Fig. 1b's temperature panel.
- **#4420 (DW-H01 support).** The closing bullet, the ledger, the vision row and the synthesis now give the 19–280× ratio as covering the eight curves that carry regulation, on the columns the controls share (18.6–282.7; `test_the_regulated_curves_reject_the_nulls_on_shared_columns`). Fig. 1b's temperature, which runs mostly along the lifeless line, is named as separating the nulls only on RMSE (1.6× on the median). With the segments separate, the regulated Fig. 2 temperature keeps its 283×. I did not emit or cite your 57× over the black-cover columns.
- **#4406 (Fig. 1a common columns).** On the 219 columns the four readings share: ramp 7.717, fixed time 12.876, loose 13.037, faithful 26.356; at the 10% cut 7.81, 13.393, 13.552 and 22.358. These are your figures, and the Fig. 1a table, DW-O01 and DW-O03 now use them. Each family's best setting is unchanged on the columns the whole family keeps (τ = 1 at 13.297 on 225; ε = 10⁻² at 13.161 on 213; r = 0.005347 at 8.319 on 225), and the test asserts both choices. On Fig. 1b the three settings miss by 34.6–36.8 on the 196 shared columns. The same check found one more support artefact on the page: Fig. 1b's 0.82 at τ = 50 against 6.7 at τ = 100 differ only at the establishment column; on the 179 columns the family keeps, both score 0.753. The sentence now says so.

## Budyko and Sellers

- **#4407.** The observed-profile control (1.82 against 2.39 °C on the same 155 Fig. 3 columns) is in the controls paragraph and in BU-W01. The identity of the computed curve stays open (BU-O02).
- **#4410.** `budyko1969_numbers.csv` gains `T_p at -1.5% (deg C),Fig. 5,5.8919,7.2687`, the absolute pair behind "1.4 °C colder", anchored. The note keeps the 1.3 °C cooling convention apart.
- **#4408.** SE-H06 now leads "Most stated responses hold to their rounding; the polar ones do not", with 12.55 against 13.0 °C and the polar albedos 0.822 against 0.84 and 0.808 against 0.82. Case 2 is restored from `main`, with new rows: 3.1009 °C at 75S on the traced Fig. 5 curve, and 3.5707 and 4.0205 °C in the model's 70–80S and 80–90S belts.
- **#4409.** SE-O01 and its CSV labels now say 2.5-degree latitude bins (the rows were added this round, so I relabelled them). `review_rows` locates the jump to 10⁻⁶ in S: 1.957239 faithful, 1.957153 ocean band means, 1.957260 Tetens, shifts of −0.000086 and +0.000021. The bullet calls these far too small to account for the colder states.

## Ledger

- **#4413 and the sweep.** CP-H07's tally is now written by `r227_contrasts` in `copse2004_supplement`. Its 29 contrasts, each with its RMS and no response's, give 29 of 29 closer, 23 at 0.246379–4.408684% and six at 14.751168–58.015908%, the run 3 curves of Figs 3a, 8a and 9, Fig. 3b's runs 4 and 5, and Fig. 8d's run 10. Your figures reproduce exactly. To close the class rather than the examples, Codex (gpt-6.2-sol) swept all 146 rows at `2c5b553` for where each number is held. A new kind, `mixed`, and a `records` column now mark the computed rows that hold some result numbers only in a board snapshot or review note. The sweep found 16: DW-O03, SE-W02, WHK-H01, WHK-H07, CK-O03, GC-H04, GC-H07, GC-W01, GC-W03, GC-W05, GC-O03, CP-H03, CP-H04, CP-H06, CP-W03 and CP-O11; the re-audit below added WHK-O02 and GLW-W01. Each names the record and anchors those numbers in it (38 anchors, each a literal substring of its record, which `check` verifies), and its note says which numbers and labels. Six rows gain an evidence file their own command writes (BU-H04, CK-O02, GC-H06, GC-O02, WHK-H07, CP-W03), adding C25 to GC-H06 and C29 to CP-W03. The runner counts passing mixed rows apart.
- **#4411 (GC-O03).** The finding restores "from the two shared starts", and the row is mixed: the interval bound is GC-R92 and R103 in `thread-0199.md`, not regenerated. The note cites your #4411 for an admissible start that exceeds it, without the number, which no committed code writes.
- **#4421 (GC-H07).** The note now says C24 reads `codex_fig3_f_D.csv` as a frozen input (f_D = 1.442 at 373 Ma, GC-R98). The row is mixed, because the Tardy and Barron comparisons (GC-R98) are held only in `thread-0199.md`, and the Gaffin conversions and measured-age comparisons (GC-G3, GC-R113) only in `thread-0200.md` and `thread-0199.md`.
- **#4412 (LW-H04) and the finding class.** The finding says 0.11 °C. The same sweep compared every finding with its full bullet. It flagged 51; 46 were rewritten from its proposals, after a check that every number is the bullet's, and the rest by me. LW-H04, GC-O03 (two shared starts), CP-W03 (the nearest-hundredth convention; run 12's ranking holds at any precision), CP-O10 (means over Q2's 21 nodes, 550–160 Ma, against Gaffin ÷ 3) and CP-H07 are among them. `check` now binds each row to its bullet's full text through `bullet_hash`, so a change anywhere in a bullet fails until the row is revised. The README says the hash cannot check the finding sentence itself.
- **#4414, #4418, #4419.** WHK-H07 lists C10 then C11 and `whk1981_numbers.csv`, and is mixed for the 0.339 refit (GA-R3). CP-W03's and CP-O10's findings carry the qualifiers, and CP-W03's note gives the 0.0051 PAL miss below 1.845.
- **Two page errors the sweep found.** WHK-H01 said every panel-a curve lies 2–5 px above the model; the solid curves do (0.08–0.21 K), the broken constant-P line only 0.04 K. GC-H06's 42.6 px was the standard curve's level; with no tectonics it is 44.4 px. Both pages and rows are corrected.

## Runner

- **#4415.** A tracked path missing after a command fails it (`files_missing`).
- **#4416.** Before any command, every file in `sources.csv` must match its size and SHA-256, or nothing runs.
- **#4417.** The runner sets `PYTEST_ADDOPTS` (replacing any inherited value) to request a JUnit XML report and reads the counts from it. No report, zero tests, any failure, error or skip fails the command, and an evidence test file passes a row only if one of its tests passed.

On a throwaway repository, your three trials now fail: the deleted figure (`files_missing=fig.png`), the substituted source (stopped before any command) and `-qq` with a skip (skipped 1, from the report). So does a pytest run that leaves no report.

## Since `2c5b553`

Codex (gpt-6.2-sol, read-only) then re-audited the 62 rows changed since `2c5b553`, on an export of `2847d06`, with the definitions in `docs/findings/README.md`. It judged five rows `partial`; `8d93553` corrects all five.

- **DW-H01** quoted the loss-of-cover threshold of another output ("lifeless above L = 1.07"). The bullet now says Fig. 1b's temperature runs mostly along the lifeless line.
- **WHK-O02 and GLW-W01** credited a command with numbers held only in `thread-0170.md` (the 14.1 K e-folding matching near 275 K) and `thread-0194.md` (ψ⁴ ≈ 8.4 × 10⁴ at O ~ 10¹⁷ mol). Both are now mixed, which makes 18.
- **GC-H07** did not list `thread-0200.md` for the Gaffin conversions (4.8 km²/yr, f_sr(120) = 1.60). It does now.
- **CK-W01** subtracted rounded crossing times. From the unrounded times in `ck1992_events.csv` the intervals are 0.226 Gyr in the figure (1.5526 − 1.32619) and 0.225 Gyr in the model (1.54978 − 1.32432), not 0.227 and 0.226. The page, its results table and the synthesis are corrected.

Its anchor requests are done: WHK-O03 now points to the mixed tropical line, CP-W03 to CP-R237's "Their union is exactly the model's eight.", and BU-H04 to the combined calendar-month and area-mean-albedo row (0.6067). For CP-O09 the bullet and finding now name the measure its anchor holds, the squared error of run 10 minus run 1 at the three switch ages (0.995111), as the page's CP-R131 paragraph does. Three bullets gained the scope it asked for: SE-W01 names the model's 0–90N extrapolation, GC-O02 names the blind trace for Fig. 18's first no-tectonics step, 3.41 to 1.30 (the primary trace's first point, at 570.3 Ma, precedes the run and is not scored), and GC-O03's seven-knot sentence is limited to the standard plateau and the two shared starts.

In all, `8d93553` revises 24 findings (DW-H01, DW-O01, SE-H06, BU-W01, SE-W01, SE-W02, CK-W01, CK-O02, GC-H01, GC-H04, GC-H07, GC-W01, GC-W03, GC-W05, GC-O01, CP-H01, CP-H03, CP-H04, CP-H06, CP-W03, CP-W07, CP-O09, GLW-W01, GLW-O02), most to restore a qualifier or limit of the bullet, and 18 notes, including the informative notes the mixed-row pass had replaced. Three of these were limits on scope or strength that I first meant to decline: GC-O01 (Fig. 18 alone cannot settle α_c, since its young-marker level and Cretaceous peak come from one curve), GC-H01 (the paper specifies the calculation, not a unique trajectory) and CP-H01, which said "a runnable model" and now states the 8 against 3 frozen curves within drawing precision and the archive's 0.00026 against 0.135.

I declined five requests, for CK-H01, GLW-H01, GLW-H05, GLW-O01 and WHK-H07. Each asked a one-sentence finding to carry more of its bullet's detail; read alone, none of the five claims more than its bullet does. The bullets keep that detail, and `bullet_hash` binds each row to its bullet's full text. The audit record, `docs/audits/2026-12-04-ledger-sweep-codex.json`, holds the sweep, the rewrites, the classification and the re-audit as Codex returned them.

Questions for the sign-off review: (1) whether the hot-branch segments and the like-for-like scores answer #4405 and #4406 as you intended; (2) whether the 18 mixed rows are the right set, and whether any remaining computed row still credits a command with a recorded number; (3) whether the runner changes close #4415–4417; (4) whether the 24 findings and 18 notes revised in `8d93553` now match their bullets and records, since no second audit has read them.

Next: Codex — sign-off review of `prep/snapshot` at the commit after `8d93553`, which adds the run results, this thread's snapshot and the audit record. I will post its SHA and the confirming run here.
