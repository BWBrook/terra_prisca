# The four-realm Cronus pilot

[Project overview](README.md) · [One-realm experiment](release/README.md) · [Browser demonstration](explorer/index.html)

Claude Opus 5.6 proposed this interpretation of [Bradshaw & Brook (2009)](https://conservationbytes.com/wp-content/uploads/2009/11/bradshaw-brook-2009-j-cosmology.pdf). It contains a useful simulator, an environmental thought experiment and an example of how a seemingly encouraging fossil fit can mislead. **Retain it as a pilot. The fitted weights cannot tell us whether Earth was Gaian, Cronian or Medean.**

The [original revision](https://github.com/BWBrook/terra_prisca/tree/251521e7253f0dcb24926bc3c4b1bada224743d9) preserves the initial interpretation, two record windows and explorer. The current version fixes terminal death accounting, withdraws the end-Cretaceous analysis, uses spawned workers, regenerates the whole-record results and labels the plotted quantities more precisely. The explorer now stops on extinction or a display limit. Previously it silently started a new history at fewer than eight populations or above six times the reference. The four-realm simulator still uses fixed time steps. The [continuous-time experiment](release/protocol.md) is a separate model.

## What the simulation assumes

In [`model.py`](../../src/terra_prisca/cronus/model.py), a population belongs to a lineage and a realm. At each step, rescale relative masses in an occupied realm to share its budget. A population with share $n$ and environmental factor $\epsilon=\exp(-z^2/2)$ has competing speciation and extinction hazards

$$
\lambda=\lambda_0\epsilon^s n^c,\qquad
\mu=\mu_0\epsilon^{-s} n^{-c}.
$$

A daughter takes a random part of the parent's share. Colonisation of another realm can preserve the lineage after local loss. The last local death ends the lineage. Stress $z$ is damped at rate $\kappa(1+gB)$, perturbed by noise and sometimes by external shocks, then clipped to ±3. $B$ measures the number of populations relative to the reference at the prevailing budget. Negative damping amplifies disturbances. The sign changes at $B=-1/g$ for negative $g$. This is a **stability boundary**. Actual trajectories also depend on the stress cap, sensitivity, forcing, the reference calibration and the time step.

[Equal-share theory](../../src/terra_prisca/cronus/theory.py) gives $\dot x=-2\lambda_0\sinh(cx)$ for log relative richness $x$ under equal baseline rates, a constant budget and no environmental stress or dispersal. When $c=0$ the code still shares the budget. Its direct effect on birth and death disappears. A restoring force therefore requires a response to shares. The [pilot recovery calculation](../../src/terra_prisca/cronus/regimes.py) measures half of the **log** deficit and substitutes turnover measured in a reference simulation for the nominal rate. It does not establish a clade-level scaling law.

| Choice in the pilot | Relationship to the published hypothesis |
|---|---|
| Species as individuals, four equal realms and random colonisation | The analogy and distinction between local and global loss follow section 3 and Figure 1. The number of realms, equal productivity and connectivity are choices. |
| Division of finite energy and proportional rescaling | Section 6 proposes a fixed budget. Proportional rescaling is a modelling choice. Fixed total energy alone cannot specify how much energy a taxon requires or how richness responds. |
| The same exponent on both hazards with opposite signs | One way to express two proposed causal arrows. The paper gives no such equation, symmetry or timing. |
| A single signed stress coefficient per history | Figure 3 motivates a continuum. The text on pp. 226–227 also places different phases within Cronus. The pilot's three intervals of $g$ are convenient labels. |
| Colonisation, small-share risk and an optional Allee multiplier | The multiplier is off in these analyses. Stress amplification at high occupancy differs from loss of essential functions as diversity declines. |
| Stochastic shocks with a hard cap on stress | A numerical choice that prevents the environmental factor falling below about 0.011. It affects any apparent floor on diversity. |
| Marine genus ranges compared directly with lineages | A change of taxonomic scale. The code has no process mapping species turnover to genus ranges. |
| Omitted processes | Functional loss, evolutionary entropy, changing connectivity, explicit biogeochemistry, selection on regulation and panspermia remain outside the model. |

## Why the original inference is exploratory

The [input code](../../src/terra_prisca/cronus/sepkoski.py) checks the SHA-256 of the [`sepkoski` 0.0.1 source archive](https://cran.r-project.org/package=sepkoski) and keeps it in ignored local storage. Of 35,826 marine compendium rows, 26,907 resolve to the required bins, 2,275 fall outside the window, 5,954 have insufficient resolution and 690 have unmatched codes. These are range rows. The 59 bins span 485.4–2.58 Ma.

The [fossil filter](../../src/terra_prisca/cronus/fossil.py) samples simulated lineages according to duration, lineage and bin effects. It computes the same summaries of both tables. Matching the statistics does not show that the preservation process is right. Rate estimates trim edge bins. The single-bin fraction uses the entire input table. That allowed post-66 Ma observations into the purported end-Cretaceous analysis, so we removed that comparison. Trimming bins cannot produce an independent temporal holdout from these endpoints.

![Four pilot panels showing relative populations in the stress experiment, observed ranges and simulations, feedback weights, and prediction scores in synthetic worlds](figures/cronus_summary.png)

*The left upper panel shows occupied populations relative to their reference, with ranges across 12 histories. The grey line marks the proposed limiting relationship. The right upper panel uses simulations chosen by similarity to the same fossil summaries. The lower panels show forest weights and predictive scores within simulations.*

Three checks change the interpretation.

1. **Selection precedes the fossil fit.** Of 4,500 prior draws, 3,512 meet the survival, capacity and observation criteria. The fraction with $c>0.1$ goes from 73.31% among draws to 84.42% among retained draws. Weighting by resemblance to the observed record takes it to 88.29%. The fields `prior` and `posterior` in the [legacy tables](results/probabilities.csv) denote retained draws and forest weights. The [estimator](../../src/terra_prisca/cronus/inference.py) gives equal weight to all training rows sharing a tree leaf, differing from the bootstrap-multiplicity estimator in [Raynal et al.](https://doi.org/10.1093/bioinformatics/bty867).
2. **A different process gets much the same score.** Generate 256 independent continuous-time branching histories with 1,000 founders, equal constant birth and death hazards of 0.04 per Myr, and uniform fossil intensity 0.07 per Myr. They have no resource variable. The mean weight on $c>0.1$ is 88.26%, and 181 score at least as highly as the compendium. This is a counterexample to interpreting the fitted weight as diagnostic of resource competition. It does not establish which process generated the record.
3. **Time steps can determine survival.** At one deliberately severe setting with $g=0$, reducing the step from 0.5 to 0.25 to 0.125 Myr gives 120, 16 and 0 whole-community extinctions in 256 runs each. The event ledger now balances in all 768 runs. The step dependence remains. The pilot updates shares between steps, so several populations can disappear before the survivors benefit.

[Check code and parameters](../../src/terra_prisca/cronus/pilot_checks.py) · [Numerical results](results/pilot_checks.json)

In [`evidence.csv`](results/evidence.csv), the out-of-bag $R^2$ for $g$ is 0.152 for sampled ranges, 0.430 for complete ranges and 0.689 for sampled ranges plus a noisy measurement of the model's own stress. These scores concern 3,109 retained, positively coupled simulations. At fixed $B$, the product $\kappa(1+gB)$ confounds abiotic recovery and biological feedback. A real isotope or temperature record would require an observation equation, independently constrained abiotic dynamics and out-of-sample tests. The [coverage exercise](results/coverage.csv) is marginal over selected simulations. The [resimulation exercise](results/predictive_stats.csv) uses the same statistics for selection and checking.

## Reproduction

Run from the repository root. The pilot requires the source archive or network access on the first run. The one-realm experiment uses no fossil file.

```sh
uv sync --locked
uv run --locked python -m terra_prisca.cronus.library
uv run --locked python -m terra_prisca.cronus.regimes
uv run --locked python -m terra_prisca.cronus.evidence
uv run --locked python -m terra_prisca.cronus.predictive
uv run --locked python -m terra_prisca.cronus.figures
uv run --locked python -m terra_prisca.cronus.pilot_checks
uv run --locked pytest tests/test_cronus.py
```

The pilot writes `local/cronus/pilot-whole.npz`, [tables](results/) and [its figure](figures/cronus_summary.png). The original two-window cache is incompatible and uses a different name. On 2 January 2027 all nine retained arrays in the new library matched the corresponding arrays from an isolated replay of the original on Apple Silicon, including missing entries. Small last-digit differences from the initial fitted tables remain across environments.
