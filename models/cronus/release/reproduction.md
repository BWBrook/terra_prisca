# Reproducing the one-realm experiment

[Scientific results](README.md) · [Frozen protocol](protocol.md) · [Code](../../../src/terra_prisca/cronus/release/) · [Checks](../../../tests/test_cronus_release.py)

## Sequence of evidence

1. The [protocol, source and 16 tests](https://github.com/BWBrook/terra_prisca/commit/33f455cf3a48771f57bba58c88bf38c0afae74a2) were committed and pushed before the main run. Small, separately seeded development panels informed the design. This is an internal prospective comparison. The only later edit to the [original protocol](https://github.com/BWBrook/terra_prisca/blob/33f455cf3a48771f57bba58c88bf38c0afae74a2/models/cronus/release/protocol.md) repaired the formatting of the section reference in the opening paragraph.
2. The generator wrote anonymous observations and a separate key. The scorer saw labelled fitting and calibration data, then applied the resulting rules to each hidden record separately. The [input and prediction hashes](SEAL.sha256) were [committed and pushed](https://github.com/BWBrook/terra_prisca/commit/454693aae61b55375a3c2aaf3da6c722df8f8b5d) before decoding. The [receipt](results/receipt.json) gives the source digests, randomisation base, split sizes, per-file hashes and every calibrated cutoff. The author of the simulator could in principle reconstruct the labels from the seeds.
3. The main run used four workers on macOS, arm64, Python 3.14.4, NumPy 2.5.4, Numba 0.68.1, SciPy 1.18.1 and scikit-learn 1.10.0. It completed 38,400 starting communities × 6 generators × 3 removals, plus 1,200 × 2 × 3 equal-share controls. All 698,400 histories were retained. No simulated community went extinct. The largest post-shock ledger used 993 of 4,096 IDs, including founders.
4. An isolated Git export of the frozen source, with a new environment and three workers on the same host, reproduced both SHA-256 receipts and all 26 primary and secondary CSV files byte for byte. That checks re-execution of the same implementation. [`verify.py`](verify.py) separately reconstructs the primary logistic fits, scores and cutoffs with a Newton solver. It reproduced 744 release and 482 false calls in the single test, 581 and 454 in the difference test, each out of 9,600 cases per class. It also reconstructs the rates and rank-sum AUC for 180 comparisons without importing the simulator or scorer.
5. [`decompose.py`](../../../src/terra_prisca/cronus/release/decompose.py) adds explanatory calculations after decoding. It reproduces the initial rates from census weights alone, estimates differences within matched communities and counts reasons for failed decisions. Both copies of the raw results gave the same four [follow-up tables](followup/). These calculations leave the frozen results unchanged.

## Commands

Run in a fresh output directory from the repository root. Allow about 5 GB of temporary space for the main run. The study needs no source PDFs, fossil files or pilot library. The development option `--practice` uses different random streams and much smaller samples. The SHA-256 comparison below is for the full run.

```sh
uv sync --locked
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
uv run --locked pytest -q tests/test_cronus_release.py
run=local/cronus/one-realm
page=models/cronus/release
uv run --locked python -m terra_prisca.cronus.release generate "$run" --workers 4
uv run --locked python -m terra_prisca.cronus.release score "$run"
seal="$PWD/$page/SEAL.sha256"
(cd "$run" && shasum -a 256 -c "$seal")
uv run --locked python -m terra_prisca.cronus.release reveal "$run"
uv run --locked python "$page/verify.py" "$run"
uv run --locked python -m terra_prisca.cronus.release.decompose "$run" "$run/followup"
diff -qr "$page/followup" "$run/followup"
uv run --locked python -m terra_prisca.cronus.release.figures
```

`all` combines generation, scoring and decoding. For a quick smoke test use `uv run --locked python -m terra_prisca.cronus.release all local/cronus/practice --practice`. The main stages refuse to overwrite an existing run. `verify.py` makes strict identity checks against this particular run. Floating-point libraries, architectures and tree implementations can change hashes. Investigate a mismatch before interpreting results. The figure command reads the public CSVs, then rebuilds [the plot](finding.png) and [the standalone viewer](index.html) from [its template](viewer.html.in).

## Reading the results

The directories are [test](results/test/), [deeper gap](results/dip/), [exponential starts](results/tails/), [imprecise selectivity](results/weak/) and [observational equivalence](results/equal/). A unit is a starting community or a group of eight. The two selective arms in a pair are always from the same starting community.

| Table | Contents |
|---|---|
| `immediate.csv` | Geometric mean ratio of focal birth-to-death ratios, slope on the realised log dose and largest departure from the prediction. No hazard is assigned to replay. |
| `histories.csv` | Means and approximate 95% Monte Carlo intervals for each arm and the matched difference. `restricted_time` includes non-recoveries at 16 Myr. `sparse_coverage` and `dense_coverage` are fractions of species present at any point after the shock that leave at least one post-shock fossil. |
| `sampling.csv` | Biological and sampling checks stratified by the contribution of abundance to preservation. |
| `pairwise.csv` | Dedicated binary comparisons. `units` gives replication per decision, `n` the number of decisions per class. `ambiguous` and `neither` pool the two classes equally. `log_gain` is the mean classification log-score gain over equal odds, using the mean margin for groups. |
| `specificity.csv` | Apply one decision rule to every rival. `count_only` uses the release versus count score. `all` requires a positive call from all comparisons. A joint pass requires every row for that configuration to pass. |
| `strata.csv` | Main test only. Evaluate the mixture-calibrated rules separately at each sampling exponent. |

The counts in [`decisions.csv`](followup/decisions.csv) partition true release cases. `positive` met the joint rule. `self_only` rejected every rival but also rejected release at least once. `rival_only` retained release throughout but left at least one rival plausible. `both` encountered both obstacles.

## Review and limits

The initial design critiques came from Gemini 4 Carbon via Antigravity 1.6.7 (requested `gemini-4-carbon-high`, high effort) and Claude Fable 5.2 via Claude Code 2.1.358 (`claude-fable-5-2`, maximum effort). For a subsequent implementation audit, a fresh read-only Gemini 4 Carbon session received just the frozen protocol, eight source files and test module from `33f455c`. The reviewer had no shell, results, earlier reports or web access. It reported no implementation defect requiring a replacement run. It did not run the code. OpenAI Codex (GPT-6) reviewed the objections and checked them against the outputs.

* The random intervention generally frees close to half the budget. The [realised mean and SD](followup/random_dose.csv) were 0.4998 and 0.0318. The delay control removes only the discrepancy between budget and head-count loss during the first 4 Myr. At the shock it still gives an effective doubling. Random loss is consequently a weak timing test. This is near-equivalence, with no exact upper bound on sensitivity. The fitted single-record AUC against delay was 0.499 for the primary observation tier.
* Matching initial mean turnover does not ensure stationarity or remove differences in size-dependent persistence. Gains in a comparison to the count rule can reflect these differences. Moment inequalities alone do not fix the sign of later drift relative to the normalised baseline. We use observed histories and treat eventual equilibrium as unresolved.
* With balanced, fixed preservation strata, we treat the 5% cutoffs as nominal and evaluate errors directly. Conditional error varies substantially. The reported intervals use standard large-sample approximations, without a guarantee of exact coverage. The intersection rule can reject genuine cases in more than one way. Its observed performance is a property of that particular decision rule.
* The exponential stress test is especially severe for the inverse square-root death hazard. Near zero, integrating $1/w$ against an exponential density diverges, so the inverse square-root term lacks a finite second moment before normalisation. Do not generalise normal-theory uncertainty for raw hazards from this case. The bounded classification outcomes remain directly countable.

The proposal reviews, article transcription, source PDFs, raw CLI envelopes and simulation arrays are excluded from the public package. All scientific assumptions, decision rules, numerical results and executable checks for the one-realm study are here.
