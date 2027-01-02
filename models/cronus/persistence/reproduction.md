# Reproducing the Cronus survival study

[Results](README.md) · [Main protocol](protocol.md) · [Timing protocol](mixing.md) · [Source](../../../src/terra_prisca/cronus/persistence/) · [Public tables](results/)

## Order of operations

| Stage | Evidence |
|---|---|
| Before generating the main data | [940e3f2](https://github.com/BWBrook/terra_prisca/commit/940e3f2f60d8f19803007422d624d2afd67e4452) fixed the protocol, main code and numerical tests. Development used other random streams. |
| After scoring, before decoding | [aa02800](https://github.com/BWBrook/terra_prisca/commit/aa02800c76f53029f0df3b2aa37969021516a6da) recorded the [two receipt digests](SEAL.sha256). |
| Main results available | [7e637dd](https://github.com/BWBrook/terra_prisca/commit/7e637dd39e66181aff23a52a8610561d95687ecc) recorded the calls, effects, instrument errors and [receipt](results/receipt.json) with source and full-table hashes. |
| Fresh timing check | The main finding motivated the [additional protocol and code](https://github.com/BWBrook/terra_prisca/commit/309c58a21bfdea30d3ab9aa492556052be0019a0). [473ede1](https://github.com/BWBrook/terra_prisca/commit/473ede1ab1b1d3259816c5378deba8f0f08304a0) recorded the [anonymous receipt digest](MIXING.sha256) ahead of the second decoding. [Result receipt](results/timing.json). |

The two phases used different seeds. Each decision is a fixed function of one measured scenario. No parameter was fitted to either evaluation panel. Pre-crisis inputs, contemporaneous survey effort, alternate measurements, simulation truth benchmarks and controls occupy separate columns of the generated arrays. Cases specify the only columns they use. The scoring functions have no access to the mechanism permutation. An analyst with the seeds or the full files could reconstruct labels. The concealment was procedural. No third party held the labels.

OpenAI Codex (GPT-6) designed, programmed, ran, analysed and checked both phases. The earlier independent critiques by Google Gemini 4 Carbon and Anthropic Claude Fable 5.2 informed the first one-realm design. Neither reviewed the survival results. Claude Opus 5.6 produced the [four-realm pilot](../pilot.md), which supplies no data to these analyses.

## Regeneration

From a fresh checkout at this study's revision, run the following with uv. Use new output directories. The program refuses to overwrite a completed stage. Reproduction needs no source PDFs or empirical data. The commands below use the repository's development dependencies including the Cronus group. Limit numerical libraries to a single thread within each worker.

~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
p=terra_prisca.cronus.persistence
page=models/cronus/persistence
out=local/survival-reproduction
uv sync --locked
uv run --locked pytest -q tests/test_cronus_persistence*.py tests/test_cronus_mixing.py

uv run --locked python -m "$p" generate "$out/main" --workers 4
uv run --locked python -m "$p" score "$out/main" --workers 4
shasum -a 256 "$out/main/generation.json" "$out/main/predictions.json"
cat "$page/SEAL.sha256"
uv run --locked python -m "$p" decode "$out/main"
uv run --locked python "$page/verify.py" "$out/main"

uv run --locked python -m "$p.mixing" run "$out/mixing" --workers 4
shasum -a 256 "$out/mixing/anonymous.json"
cat "$page/MIXING.sha256"
uv run --locked python -m "$p.mixing" decode "$out/mixing"
uv run --locked python "$page/check_mixing.py" "$out/mixing"

uv run --locked python "$page/archive.py" "$out/main/results" "$out/public"
cp "$out/mixing/results/"* "$out/public/"
diff -qr "$page/results" "$out/public"
uv run --locked python "$page/figure.py"
uv run --locked python "$page/viewer.py"
~~~

Compare the printed hashes by digest, allowing for different path prefixes. For a small workflow check add **--practice** to the main generation and mixing run commands only. The other stages recognise the smaller files. The practice results have different hashes and should stay separate from the public results. Rebuild the figure and reader from the committed full tables. They never read the multi-gigabyte simulation output.

The full main output takes about 5.7 GiB and the timing check about 1.1 GiB. On the Apple Silicon host with Python 3.14.4, NumPy 2.5.4, Numba 0.68.1 and SciPy 1.18.1, generation took about 137 seconds, main scoring 33 seconds and decoding 20 seconds. The additional run took 56 seconds before decoding. These are single observed wall times with four workers. Other hosts, libraries and numerical reductions could change exact bytes.

## What was checked

* The [numerical tests](../../../tests/test_cronus_persistence.py) compare individual events against a separately programmed direct simulator using the same random numbers. They check all mechanisms, both losses and communities of 20, 240, 960 and 3,840 species. They also cover the final death, capacity failure, overlapping victim sets, known calibration errors, Poisson thinning and scoring under hidden permutations. The [timing tests](../../../tests/test_cronus_mixing.py) check exposure mixtures, equal endpoint status, effort bias and explicit powers against the histogram calculation.
* A fresh export of each frozen implementation ran with new locked environments, three workers instead of four and the same seeds on the same computer. Every input, key and score archive had the same hash. All 24 main CSVs and the main receipt matched byte for byte. Both timing tables and their receipt also matched. All compacted tables from the two runs matched. These checks establish re-execution of the same model.
* [verify.py](verify.py) reconstructed selected main decisions from raw anonymous histograms without importing the simulator or scoring code. It expanded frequencies, computed direct powers, independently oriented and grouped the cases, and recovered 1,272 totals including both margins. [check_mixing.py](check_mixing.py) recovered 384 further decision totals and mean contrasts. The second programs read the saved score files only to verify their digests.
* The [public tests](../../../tests/test_cronus_persistence_results.py) check the numerical decision bounds by inverting binomial tails, the lower-error rectangles, group denominators, controls, saved source hashes and all 10,140 cells in the [offline viewer](index.html). The tests cover every published configuration. Only the selections above had their contrasts independently recomputed from the raw histograms.

## Reading the data

Start with [cases.csv](results/cases.csv). Join it to [calls.csv](results/calls.csv) by **id**. **series** distinguishes the three main community sizes and the less selective treatment. **pairs** is the number of independent pairs per decision. **studies** is the denominator for every call count on that row. The matched main sample has 4,096 studies at eight pairs, 2,048 at sixteen and 1,024 at 32. The weaker treatment has half as many. The independent layout uses two separate starting communities per pair. The control restricted to common survivors is undefined for these studies and is left blank.

| Columns | Meaning |
|---|---|
| **family**, **survey**, **method**, **layout** | Contrast being tested, timing or recovery law, raw or balanced assessment and use of matched or independent communities. The truth benchmarks use known survival. |
| **depth**, **exponent** | Reference find intensity and assumed exponent in the correction. Depth zero marks the survival benchmark. |
| **abundance**, **a** | For sd, log SD of the pre-crisis lost-to-retained mass ratio. For taxon, a geometric SD. For swap, the fraction of victims mislabelled. For bias, the signed between-arm log discrepancy. For finds, pre-crisis catalogue size. For tilt, sampling exponent at catalogue size 400. |
| **effort**, **e** | For sd, log SD of relative effective effort. Bias is a signed log discrepancy. Absent assigns equal effort. Same and opposite specify perfect error correlation at the indicated SD. Controls gives expected calibration count under unit effort. |
| **calls_release**, **calls_count** and other **calls_** columns | Numbers clearing the one-point rule. The first is a true call and the others false calls. [zero.csv](results/zero.csv) gives the analogous counts against zero. |
| **joint**, **rectangle** | The first checks this setting against every available rival and all simultaneous bounds. The second requires that every tested equally precise or more precise combination also passes. It is defined only on the main five-depth grids for each split, size and replication. |
| **mean_** columns in [effects.csv](results/effects.csv) | Mean oriented differences as proportions, with a common-survivor contribution on the same denominator. These means are invariant to regrouping. Only the eight-pair calculation is stored. |

For the worked example use **main-3840**, eight pairs and case **442**. Cases **269**, **470**, **481** and **483** give the other depth-6 and depth-8 trade-offs. Case **557** is the raw comparison and **559** uses separate communities. The full regenerated tables include pointwise exact 95% limits for sensitivity and both pointwise and adjusted upper bounds on the worst false rate, plus adjusted lower bounds on sensitivity. To reconstruct the latter for $k$ calls in $n$ studies, set $\alpha=0.05/102900$, and use the $\alpha$ quantile of $\operatorname{Beta}(k,n-k+1)$ for the lower bound if $k>0$, zero otherwise. The upper bound is one minus the lower bound for $n-k$ calls. The supplementary timing study uses $0.05/1152$.

The following files are shown for the large design. Each other series has the same suffixes.

* [Instruments](results/main-3840-instruments.csv) report errors relative to the simulated inputs. For abundance, **error_rms** is in units of $F$. For effort it is the root mean square of $\hat E/E-1$. Multiply by 100 to read as points and percent, respectively. **log_rms** uses the logs of $R$ or $E$. **higher_estimated** is the fraction with a larger estimate in the dominant-removal arm. Its interpretation as correct ordering applies to strongly selective losses for $R$.
* [Balance](results/main-3840-balance.csv) measures error in the difference of log survey multipliers between the two arms at the shock. It cannot account for later splitting and mortality. **sign_right** records how often the estimated resource fraction is higher in the dominant-removal arm, irrespective of whether the realised order reverses under weak selection.
* [Surveys](results/main-3840-surveys.csv) give mean numbers of focal finds per arm, the fraction of the original cohort seen and the pooled fraction of surviving tags seen. The latter is undefined for time-integrated surveys. For the truth benchmark finds count surviving founders.
* [Timing](results/timing.csv) includes the additional concordant-status control. **through** checks all smaller or equal earlier-opportunity fractions for the same error and bias settings. [Earlier finds](results/earlier_finds.csv) counts unique original cohort members detected despite having died before the endpoint. It cannot date individual occurrences.
