# Cronus (Bradshaw & Brook 2009)

Is the balance between speciation and extinction a zero-sum game, and could the
fossil record ever show it? Bradshaw & Brook (2009) proposed that species are
born by speciation and die by extinction in a planetary metapopulation that
shares a finite energy supply. They placed this *Cronus* hypothesis between
Gaia, where life steadies its environment, and Medea, where life wrecks it.

The essay quotes background figures, such as species lifespans of about 1–10
Myr, but prints no equations or model parameters, so there is no model to
reconstruct. This page holds a **formalisation**: our model of the essay's
argument, and a test of which evidence could separate Cronus, Gaia and Medea.
It is not a faithful reconstruction in the sense of
[`vision.md`](../../docs/vision.md).

Status: **prototype; scientific review pending.** Written by Claude Opus 5.6
(Anthropic). Not yet reviewed by Barry, Codex or Gemini.

## Source

Bradshaw, C. J. A. & Brook, B. W. (2009). The Cronus hypothesis – extinction as
a necessary and dynamic balance to evolutionary diversification. *Journal of
Cosmology* 2, 221–229. No DOI found;
[author-hosted PDF](https://conservationbytes.com/wp-content/uploads/2009/11/bradshaw-brook-2009-j-cosmology.pdf).

Claude read the essay through an automatic summary of the PDF, not page by page.
Barry, as co-author, should check the choices table below against the text.

## Code

| File | Role |
|---|---|
| [`model.py`](../../src/terra_prisca/cronus/model.py) | The simulator |
| [`theory.py`](../../src/terra_prisca/cronus/theory.py) | Mean-field predictions |
| [`fossil.py`](../../src/terra_prisca/cronus/fossil.py) | Fossilises a world; computes statistics for simulated and real ranges alike |
| [`sepkoski.py`](../../src/terra_prisca/cronus/sepkoski.py) | Downloads and bins Sepkoski's genus compendium |
| [`inference.py`](../../src/terra_prisca/cronus/inference.py) | Prior, simulation library and random-forest posterior weights |
| [`library.py`](../../src/terra_prisca/cronus/library.py) | Simulates 4,500 worlds into the gitignored `local/cronus/` |
| [`regimes.py`](../../src/terra_prisca/cronus/regimes.py) | Simulator against theory |
| [`evidence.py`](../../src/terra_prisca/cronus/evidence.py) | What the real record says, and what evidence would settle it |
| [`predictive.py`](../../src/terra_prisca/cronus/predictive.py) | Re-simulates worlds that resemble the real record |
| [`figures.py`](../../src/terra_prisca/cronus/figures.py) | The summary figure |
| [`tests/test_cronus.py`](../../tests/test_cronus.py) | Checks against independently known results |

```bash
uv run python -m terra_prisca.cronus.library      # 11 to 20 minutes on two cores
uv run python -m terra_prisca.cronus.regimes      # 1 to 2 minutes
uv run python -m terra_prisca.cronus.evidence     # 5 minutes
uv run python -m terra_prisca.cronus.predictive   # 1 minute
uv run python -m terra_prisca.cronus.figures
uv run pytest tests/test_cronus.py
```

Every table in `results/` is written by these commands from fixed seeds.
[`explorer/index.html`](explorer/index.html) runs a small version of the same
rules in a browser: download it and open it locally.

## The model

Each population is one lineage in one of four realms, holding a share *n* of
that realm's energy.

| Process | Rule per time step |
|---|---|
| Energy | Shares drift at random, then are rescaled so that each realm's total is fixed |
| Speciation | Rate λ₀ εˢ nᶜ; the parent's share is split at random |
| Extinction | Rate μ₀ ε⁻ˢ n⁻ᶜ |
| Dispersal | Rate *m* to a random realm |
| Environment | Stress *z* decays at rate κ(1 + gB), plus noise and external shocks; ε = exp(−z²/2) |

*B* is the number of populations relative to a full, unstressed biosphere,
measured in a calibration phase before each run. Three parameters carry the
argument:

- **c, zero-sum coupling.** At 0, rates ignore crowding and richness drifts
  without limit. Above 0 is Cronus.
- **g, biotic feedback.** Positive damps environmental stress (Gaia), 0 leaves
  it alone, and negative amplifies it (Medea). Below −1 a full biosphere
  destabilises its own environment.
- **s, sensitivity** of all rates to stress, whatever the diversity.

If every population held an equal share, log richness *x* relative to
equilibrium would follow dx/dt = −2λ₀ sinh(cx), so small departures decay at
rate 2cλ₀.

## Interpretive choices

| Choice | What we did | Why |
|---|---|---|
| The individual | A lineage calibrated to genera; the essay speaks of species | The compendium resolves genera |
| Subpopulations | Four equal realms | The essay names biogeographic realms but gives no number |
| Finite energy | A fixed total per realm, divided among populations | The essay's zero-sum game, taken literally. No limit on species number is imposed |
| Crowding | Rates are power laws of energy share, with one exponent *c* for both speciation and extinction | The simplest form in which each elicits the other |
| Gaia and Medea | One feedback *g* of life on environmental stress, constant through time | The essay describes a continuum, with shifts between phases over time. A constant is the simplest testable case |
| Medea-like decline | The essay also ties it to Allee effects in dwindling species. Available as `allee`, off in every result here | Keeps environmental feedback separate from small-population effects |
| Mass extinctions | External shocks arrive at random, with exponential sizes, and act through energy capture | Lets mass extinction emerge from lost energy rather than being prescribed |
| Abiotic limit | Stress is capped so that energy capture never falls below 1.1% | Otherwise a strongly Medean world diverges before its biota can respond |
| Not modelled | Entropy and panspermia | Neither is specified closely enough to test here |

## Data

Sepkoski's (2002) marine genus compendium, from the CRAN package
[`sepkoski`](https://cran.r-project.org/package=sepkoski) 0.0.1 (Jones 2022,
GPL ≥ 3). `sepkoski.fetch` downloads it to `local/sources/cronus/` and checks
its SHA-256. It is not copied into an `upstream/` folder, because the package is
GPL and this repository is MIT and CC BY-SA; that is Barry's call to change.

Of 35,826 genera, 26,907 have first and last appearances that each resolve to
one of 59 time bins between 485.4 and 2.58 Ma. Of the rest, 2,275 fall outside
the window, 5,954 are resolved too coarsely and 690 carry interval codes that
could not be matched.

## Results

![Summary of results](figures/cronus_summary.png)

(a) Mean richness over 500 Myr without external shocks; 12 worlds per point, bars show the full range. (b) Real genera against 363 re-simulations of the 100 library worlds with the most similar statistics. (c) Posterior for g. (d) Variance recovered across simulated worlds, with 95% bootstrap intervals.

**The simulator follows its theory.** Below g = −1, richness settles at 1/|g| of
a full biosphere: 0.341 at g = −3, against 0.333 predicted
([`regimes.csv`](results/regimes.csv)). Recovery halfway from a 70% loss takes
10–13% longer than the mean field for c ≥ 0.5, and 29–61% longer at c = 0.25
([`recovery.csv`](results/recovery.csv)).

**Sepkoski's genera do not separate the hypotheses**
([`probabilities.csv`](results/probabilities.csv)):

| Statement | Prior | Whole record | To end-Cretaceous |
|---|---|---|---|
| Medea (g < −1) | 0.35 | 0.21 | 0.19 |
| Cronus (−1 to 1) | 0.34 | 0.38 | 0.39 |
| Gaia (g > 1) | 0.31 | 0.41 | 0.42 |
| Zero-sum coupling (c > 0.1) | 0.84 | 0.88 | 0.92 |

**What would settle it** is the share of variance that each kind of evidence
recovers across simulated worlds ([`evidence.csv`](results/evidence.csv)):

| Evidence | Feedback, g | Coupling, c |
|---|---|---|
| Fossil ranges, as preserved | 0.15 | 0.37 |
| Perfect fossil ranges | 0.43 | 0.66 |
| Fossil ranges plus a noisy environmental proxy | 0.69 | 0.39 |

**The intervals are honest.** In 500 held-out worlds, 95% intervals held the true
g 95% of the time and the true c 96% of the time
([`coverage.csv`](results/coverage.csv)).

## What holds

- **Balance needs only a shared energy budget.** Crowding raises extinction, and
  extinction frees energy that raises speciation. No limit on species number is
  coded.
- **A Medean biosphere stalls rather than dies.** This held down to g = −3, the
  lowest value tried.
- **Testing Gaia against Medea needs an environmental series.** A noisy one adds
  more than perfecting the fossil record. Testing the zero-sum game needs better
  fossils instead.
- **A prediction.** With equal coupling, clades that turn over twice as fast
  should recover from mass extinction in roughly half the time.

## What stays open

- **The proxy is idealised.** It covers 483 Myr in 1-Myr steps, responds
  linearly to stress and carries white noise of 10–50% of its standard
  deviation. Real proxies are patchier, so 0.69 is optimistic.
- **The priors matter where the data are weak.** g is uniform from −3 to 3 and c
  from 0 to 1.2, with a fifth of worlds exactly uncoupled.
- **The predictive check is weak.** All 24 statistics of the real record fall
  inside the central 95% of similar worlds
  ([`predictive_stats.csv`](results/predictive_stats.csv)), but those worlds
  were chosen on the same statistics.
- **Compendium ranges are not corrected for sampling.** The simulated ranges are
  degraded to match. An occurrence-based dataset would be stronger.
- **Medea and low energy look alike.** A stalled Medean world resembles a Cronus
  world with a smaller energy budget.

## Related work

- Alroy (2008), [doi:10.1073/pnas.0802597105](https://doi.org/10.1073/pnas.0802597105),
  reported both of Cronus's arrows from sampling-corrected data: high diversity
  precedes high extinction (ρ = 0.44), and extinction precedes origination
  (ρ = 0.34).
- Lu, Yogo & Marshall (2006), [doi:10.1073/pnas.0511083103](https://doi.org/10.1073/pnas.0511083103),
  found that an incomplete record can create an apparent lag between extinction
  and origination. Every simulated world is therefore fossilised before it is
  compared.
- Arthur & Nicholson (2022), [doi:10.1016/j.jtbi.2021.110940](https://doi.org/10.1016/j.jtbi.2021.110940),
  simulated routes to Gaia (abstract only read).
- Raynal et al. (2019), [doi:10.1093/bioinformatics/bty867](https://doi.org/10.1093/bioinformatics/bty867),
  is the source of the inference method (not read in full).

The first two were read through automatic summaries of their full text.

## Handover

- **Decided (Barry, 1 January 2027, in chat):** Cronus joins this repository on
  its own branch, by pull request, rather than as a separate repository.
- **Evidence:** the tables in `results/`, regenerated in this repository's
  locked environment on 1 January 2027.
- **Next:**
  1. Barry checks the interpretive choices against the essay.
  2. An agent from another lab reviews the model and the inference.
  3. Replace the idealised proxy with a real carbon-isotope or temperature series.
  4. Give speciation and extinction separate coupling exponents, to test the
     essay's two arrows one at a time.
