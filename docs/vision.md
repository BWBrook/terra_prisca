# Terra Prisca: vision

*Living document. Started 8 November 2026 from the opening conversation between
Barry W. Brook and Claude (Opus 5.5). Revise it as the project grows; do not
let it go stale.*

## The question

Why has Earth stayed habitable for about four billion years? The Sun has
brightened by roughly 30% since the Archean. Over that time the planet passed
through snowball glaciations, the Great Oxidation Event, the Neoproterozoic
oxygenation, the Cambrian radiation and the greening of the continents, and
liquid water and life persisted throughout. Whether that persistence reflects
regulation by the biota (Gaia), abiotic thermostats, selection on planetary
outcomes, or plain luck is still argued.

Terra Prisca ("ancient Earth") explores simulations of Earth through the
Cryptozoic (Hadean to Proterozoic) and the early Phanerozoic. The scope is
deliberately open. There is no fixed endpoint: ideas branch, get built, get
tested, and either grow or are left as documented dead ends.

## How we work

1. **Reconstruct before reimagining.** Each classic model is first rebuilt as
   faithfully as the published record allows. Fidelity means agreeing
   quantitatively with the published figures and tables, not just looking
   similar. Each reconstruction records every interpretive choice the paper
   left open.
2. **Then branch.** Variants live beside the faithful version and are
   labelled as departures from it.
3. **A tree, not a pipeline.** The repository is organised so that
   independent ideas can grow without entangling each other (see
   [Structure](#structure)).
4. **Open from the first commit.** Code is MIT and text, figures and data are
   CC BY-SA 4.0. Correspondence between Barry, Claude and Codex is published
   as reviewed snapshots.

## A lineage of models to reconstruct

These models are successive attempts at the habitability question. Rebuilding
them in sequence gives a reproducible lineage in which each one makes the next
easier to understand. Citations are from memory unless marked verified, and are
checked against the source when each model is started.

| Model | Question it asked | What reconstructing it buys us | Status |
|---|---|---|---|
| Daisyworld: Watson & Lovelock (1983), *Tellus B* 35, 284–289 (verified) | Can life regulate climate without foresight? | The minimal feedback logic | **Reconstructed** (every printed curve of Figs 1b–d and 2 traced and matched to a median of 0.13–0.66 % area or °C, with the lifeless and no-contrast nulls missing the eight regulated curves by 19–290 times on the median; transitions agree; Fig. 1a is not the stated model's steady state, and no tested numerical explanation fits it while keeping the other panels): [`models/daisyworld`](../models/daisyworld/README.md) |
| Budyko–Sellers energy-balance models: Budyko (1969), *Tellus* 21, 611–619; Sellers (1969), *J. Appl. Meteorol.* 8, 392–400 (both verified) | When does ice-albedo feedback run away? | Bistability, snowball Earth | **Reconstructed** (Budyko Figs 3–6 and Sellers Figs 2–7 and Table 3 scored against digitised scans, with nulls rejected; runaway at −1.65% of insolation against −1.63% printed, and at S = 1.957 against 1.954; cross-reviewed by Codex): [`models/budyko_sellers`](../models/budyko_sellers/README.md) |
| Walker, Hays & Kasting (1981), *J. Geophys. Res.* 86(C10), 9776–9782, doi:10.1029/JC086iC10p09776 (verified via Crossref) | Can silicate weathering offset the faint young Sun? | The abiotic thermostat | **Reconstructed** (Fig. 2a within 0.22 K and Fig. 2b within 0.009 decades of the digitised scan, nulls rejected by 2.9–320×; Fig. 1 and Table 1 reconciled once the runoff axis is read in mm; the paper's 265 K should be 267 K; cross-reviewed by Codex): [`models/walker_hays_kasting`](../models/walker_hays_kasting/README.md) |
| Lovelock & Whitfield (1982), *Nature* 296, 561–563, doi:10.1038/296561a0; Caldeira & Kasting (1992), *Nature* 360, 721–723, doi:10.1038/360721a0 (both verified via Crossref) | How long can the biosphere last? | The thermostat's end-game | **Reconstructed** (L&W Fig. 2 to 4.0 px RMS and C&K Fig. 2 to a median 2.4 px, nulls missing by 3–90×; L&W's printed 7,000 ppm should read 70,000; C&K's stated 0.5 and 0.9 Gyr hold once the unprinted sulphur term is fitted to the 10 ppm kink; a separate ingredient-swap analysis attributes the ×9.6 gap between their times to the plants' CO₂ limit (source-traced constants; ×10.8 with the fitted sulphur term) as ×5.5 CO₂ law, ×2.2 plants and threshold, ×0.8 Sun law; cross-reviewed by Codex; external review by Gemini 4 Carbon addressed): [`models/biosphere_lifespan`](../models/biosphere_lifespan/README.md) |
| GEOCARB I: Berner (1991), *Am. J. Sci.* 291, 339–376, doi:10.2475/ajs.291.4.339 (verified via Crossref); COPSE: Bergman, Lenton & Watson (2004), *Am. J. Sci.* 304, 397–437, doi:10.2475/ajs.304.5.397 (verified via Crossref); SCION (Mills et al. 2021) | What did Phanerozoic CO₂ and O₂ do? | Proxy-constrained Earth-system models | **GEOCARB I reconstructed** (Berner's sequence of high and low CO₂ reproduces, its levels less well: with the rocks started at, or held to, Table 1's modern values the model fits Table 3 to 0.16–0.19 RMS log and Fig. 20 to 64–90 px, against 0.35 and 145 px for the forcing-ratio control, but gives 2.84–2.91 times today's CO₂ at 110 Ma where Fig. 20 plots 6.03; the seawater isotope record carries the Mesozoic-to-Permo-Carboniferous CO₂ ratio, 2.8 on Fig. 20, which falls to 1.0–1.2 with the record held constant and to 1.02 in Berner's own Fig. 15; the burial-peak order behind his degassing bound turns on Arthur's unpublished α_c after 140 Ma and on the unprinted starting rocks, reversed at 25‰ and restored at 30‰; the start that returns exactly to today needs an implausible 570 Ma state; at Table 1's silicate weathering of 6.7, Table 3 and Fig. 18 cannot both hold at 520 Ma; cross-reviewed by Codex; external review by Gemini 4 Carbon addressed). **COPSE reconstructed** (three printed forms, the C:N and C:P burial terms, the anoxic fraction and eq. (33), are contradicted by the paper's own budgets or curves and work as its predecessor LW1 has them, and over the 551 forward ages the archived baseline run settles the anoxic fraction at 0.00026 RMS against 0.135 for the printed product; all 17 of run 1's drawn curves agree with that run within drawing precision, and with the archived forcing table and three readings the paper leaves open the model reaches its last printed digit in O₂, CO₂ and temperature at 551, 541 and 549 of 551 ages, not an independent test since the timing was found on the archive; all 29 experiment responses drawn in the vector figures beat no response, the fire runs closely (0.0013–0.0015 PAL RMS against 0.17–0.18), while run 3, the Friend runs' shared level and run 10's δ¹³C keep larger errors; 27 of 35 printed values agree, the eight misses being the checks the paper's own figures miss, and the text's run-12 δ³⁴S ranking and, read to the nearest hundredth, its run-7 O₂ peak contradict its own figures; run 3 survives only with one of two low-oxygen rules the paper does not print; how the uplift forcing was built from the strontium record stays open, every tested construction departing in an exploratory post hoc test with McArthur et al.'s own table; cross-reviewed by Codex; external review by Gemini 4 Carbon addressed). SCION is a candidate: [`models/carbon_cycle`](../models/carbon_cycle/README.md) |
| Goldblatt, Lenton & Watson (2006), *Nature* 443, 683–686, doi:10.1038/nature05169 (verified via Crossref) | Why did O₂ jump rather than creep? | Oxygen bistability at the Great Oxidation Event | **Reconstructed** (with Goldblatt's full-precision coefficients every Fig. 2 curve lies within 0.030 pt and every main-panel Fig. 3 trace within 0.021 pt (β read from Fig. 3d, methane on the left-hand scale) of the published vector drawings, against 10–15 pt for shifted Fig. 2 nulls; the printed four-decimal coefficients move the bistable range up by factors of 2.5–6 and cannot rerun Fig. 3; the figures carry escape at 54% of the cited Catling et al. rate; Supplementary Fig. 3 alone recovers the bistability limits to 1%; the twofold methane fall gives 2.5–3.5 K of cooling, and 6.9–8.5 K from the top of the BIF band; cross-reviewed by Codex; external review by Gemini 4 Carbon addressed): [`models/goldblatt_lenton_watson`](../models/goldblatt_lenton_watson/README.md) |

A novel simulation of our own should grow out of the gaps this lineage
exposes, rather than being designed up front.

What the reconstructed families show together, family by family and across
them, is in [`synthesis.md`](synthesis.md).

## Daisyworld: reconstruction and re-imaginings

**Faithful reconstruction (first build).** Reproduce Figs 1a–d and 2 of
Watson & Lovelock (1983) quantitatively:
- parameters: albedos 0.25 (black daisies), 0.5 (bare ground) and 0.75 (white
  daisies); parabolic growth with its optimum at 22.5 °C; death rate γ = 0.3;
  flux S = 917 W m⁻²; heat-transfer parameter q′ = 20 K;
- method: integrate to steady state at each luminosity, sweeping luminosity up
  and down to expose hysteresis;
- record the interpretive choices: seeding rule, extinction threshold, step
  size and steady-state criterion.

Fidelity is measured against the published figures, digitised.

**Re-imaginings**, roughly in order of interest:

1. **Archean haze-world (agreed next build).** Explore methane-mediated
   climate feedback with finite biological production and atmospheric loss.
   Haze is a photochemical product of the same methane; it is not a second
   biological guild. Published climate responses include both warming and
   cooling, conditional on the background atmosphere and haze treatment.
   First recover those responses, then attach a biological budget. The
   [Arney et al. (2016) response family](../models/haze_response/README.md)
   is extracted at its fixed 2.7-Ga conditions. A [first coupled
   model](../models/haze_world/README.md) has an exact equilibrium elimination
   and an approximate scalar dynamics. Under its assumed biological and loss
   budget, stable equilibria can lie near the methanogens' net-growth threshold
   without climate extrapolation. The full ODE has distinct transients and
   basin limits. Separate Eager-Nash low-methane checkpoints are recovered;
   a matched Arney loss law and missing climate branch remain unavailable.
   Methane storage, loss and solar evolution need further evidence or explicit
   assumptions. An [adaptive-dynamics
   preview](../models/haze_world/evolution-scope.md) found that unconstrained
   selection on the thermal optimum removes the threshold equilibrium and
   leaves the passive climate when peak growth is fixed. The
   [independent review](../models/haze_world/review/evolution-review-2026-11-09.md)
   shows that a growth trade-off can retain a contrast under other increasing
   methane losses. The open question is which physiological and chemical
   constraints leave a temperature signal, and whether it regulates climate
   against changing conditions. The stage-1 variant answers part of this.
   Buffering against supply changes survives in two cases: with a
   hotter-is-better trade-off when methane loss rises weakly with abundance,
   and with a hard optimum floor high enough to become the set point. Both
   cases also open a cold trap unless the methane-free climate is warm.
   An [independent stage-1 review](../models/haze_world/review/darwinian-review-2026-11-09.md)
   confirmed the endpoint and stability calculations; the local supply
   responses and re-invasion thresholds have since been corrected to its
   analytical audit.
   A strain-resolved stage 2 adds mutation and explicit extinction. When
   supply declines, the haze clears and the planet passes back through the
   warm peak, so the methanogens' danger is heat rather than cold. Survival
   depends on whether the mutation supply can keep pace. Unconstrained
   methanogens that cannot adapt die of heat in transit, even when the final
   supply could sustain them. Once supply admits a living state, the
   hotter-is-better populations survive with or without mutation; an earlier
   stranding result was an artefact of the follow-up time
   ([review](../models/haze_world/review/strains-review-2026-11-09.md)).
   Mutation can rescue a declining seed but not one that cannot divide.
   The [hydrogen-uptake benchmark](../models/haze_world/hydrogen-uptake.md)
   now implements the published kinetics with explicit rate units. It exposes
   a source-normalization discrepancy and still lacks the individual
   cessation thresholds, so it remains a benchmark rather than a climate calibration.
   [Growth-yield and maintenance sources](../models/haze_world/evidence/growth-parameters.md)
   now provide quantitative anchors. A matched
   [A. woodii benchmark](../models/haze_world/woodii-benchmark.md) and
   [two-guild model](../models/haze_world/two-guilds.md) are built. They retain
   assay transfers explicitly: cold competition depends on phenotype and
   uptake structure, and its methane effect on downstream acetate recovery.
   Sediment patterns are conditional checks; neither acetate fate nor cold
   demography is calibrated for an Archean community. Habitat, activity and
   temperature mappings remain explicit assumptions.
   The [finite-outlet extension](../models/haze_world/hydrogen-outlet.md)
   recovers the earlier capture closure in a defined limit and makes the
   lifeless resource state finite. [Switch maps](../models/haze_world/competition-switches.md)
   locate possible ecological transitions in the operating temperature range;
   their climate feedback still depends on the radiative branch.
   A [reduced switch coupling](../models/haze_world/switch-coupling.md) then
   found mixed communities that pin temperature in the prescribed model.
   The [explicit population coupling](../models/haze_world/population-coupling.md)
   now evolves hydrogen, both guilds, acetate and methane together. It tests
   the mechanism with consistent units and full local stability, rather than
   imposing a frequency response. Habitat size, recycling kinetics and
   product activities still limit its interpretation; very small
   deterministic populations are not evidence of physical survival.
   The [finite-population variant](../models/haze_world/finite-populations.md)
   tests removal floors, mean immigration and product-dependent thresholds.
   It separates locally stable mixed communities from the communities
   attained after an invasion, with both invasion directions tested.
   The [two-habitat refuge coupling](../models/haze_world/refuge-coupling.md)
   now tests endogenous rescue under a shared atmosphere. Small warm refuges
   can preserve coexistence without external immigration; initial refuge
   thresholds fail to account for the transient climate path. Physiological
   domain limits keep many reverse invasions unresolved, and measured
   equilibrium feasibility is distinguished from attainable trajectories.
   The [temperature-buffered variant](../models/haze_world/buffered-refuges.md)
   completes the paired invasion test using warm and cold habitats maintained
   independently of surface climate. Both refuges restore the same mixed
   community in the key comparisons. A one-refuge exception exposes a
   finite-census bottleneck during a warming overshoot, rather than a second
   stable continuum climate. All 192 planned cases are stationary and the
   build is reviewed. The [bottleneck test](../models/haze_world/bottleneck-test.md)
   checks demographic survival against independent stochastic simulations and
   maps the exchange transition. The steep exchange response persists, while
   the probabilities must remain conditional on the recorded environment:
   one guild's improbable uncensored recovery can create a later hazard for
   the other. The [turnover stage](../models/haze_world/turnover.md) now
   resolves the equilibrium map and 196 refuge outcomes. Refuges can shift
   establishment thresholds through methane as well as retain cells; that
   effect depends on the assumed low-methane climate branch. A named
   [dormancy variant](../models/haze_world/dormancy.md) completes 128 long flows
   and 143 first-window profiles. Seed banks can retain both guilds without
   refuges, while recurring paths qualify the picture of a static thermostat.
   Fixed turnover, dormant mortality
   and prescribed heat baths remain assumptions.
   A [solar-response search](../models/haze_response/solar-responses.md) found
   a second Sun-age checkpoint, but no matched hazy luminosity grid.
   This direction may lead to a paper.
2. **Evolving daisies.** Give the daisies a heritable optimum temperature and
   test whether regulation survives natural selection, the core of the
   critique by Robertson & Robinson (1998) and the replies from Lenton (1998)
   and others.
3. **Snowball Daisyworld.** Couple daisies to Budyko–Sellers ice-albedo
   feedback. Does biology widen or narrow the range of luminosities with no
   stable ice-free state?
4. **Spatial Daisyworld.** Run the model on a latitudinal grid or as a
   cellular automaton (von Bloh et al. 1997 and successors), which brings in
   pattern formation and spatial refugia.

Background reading: Wood et al. (2008), "Daisyworld: a review", *Reviews of
Geophysics*; Lenton & Lovelock (2001), "Daisyworld revisited"; Lenton et al.
(2018), "Selection for Gaia across multiple scales", *Trends in Ecology &
Evolution*; Tyrrell (2013), *On Gaia*.

## Cronus: speciation and extinction as a zero-sum game

Bradshaw & Brook (2009) model species conceptually as individuals in a
planetary metapopulation. Their essay leaves the equations open. The
[shift between stability and destabilisation](../models/cronus/README.md)
motivates a four-realm pilot and two narrower one-realm tests. The pilot's
comparison to marine genera spans most of the Phanerozoic. Its fitted
weights do not establish the history of biological feedback on Earth.

The [one-realm experiment](../models/cronus/release/README.md) asks whether
fossilisation preserves a distinction between the amount of resource freed
and the number of species lost. Sparse ranges failed the practical criterion.
Dense repeat observations in replicated synthetic interventions could
separate release from simple diversity dependence, with important limits
under other preservation regimes and competing mechanisms.

A [survival study](../models/cronus/persistence/README.md) follows the same
lineages through replicated synthetic losses. In the large, densely sampled
design, estimating the aggregate resource fraction to about 4 percentage
points and effective effort to 5% detected release in 95.6% of cases.
The result was sensitive to older finds, the assumed link between abundance
and preservation, and whether the two losses were observed in matched or
independent communities. Check these conditions before choosing any new
empirical holdout.

## Languages and outputs

Decided 8 November 2026. Barry: "Python sounds right to me too, with Julia and
perhaps other languages (e.g., TS/Vite for a browser version?) being optional
for later work if we want to do more elaborate visualisations."

- **Python with `uv`** for core models. It runs on all of Barry's machines and
  is easy for both agents to work in.
- **Julia**, optional later. The PALEO framework already holds COPSE in Julia,
  which may matter for the carbon-cycle models. Julia is installed only on
  `mini`.
- **TypeScript/Vite browser explorers**, optional later. Daisyworld-class
  models are cheap enough to run live in the browser, so interactive
  explorers (luminosity slider; toggles for evolution and ice) are a natural
  way to communicate them.
- **Commodore 64 BASIC versions** of some of the early classic models, for the
  pleasure of running them on period-style hardware (Barry: "a C64 BASIC
  version of some of the early classic models would be fun"). Tokenise with
  `petcat`, validate in VICE, and save the THEC64 Mini for final hardware
  confirmation.

## Structure

- `src/terra_prisca/<model>/`: Python code, one subpackage per model family.
  Shared physics moves into a common module only when a second model needs it.
- `models/<model>/`: the human-facing page for each model family, covering the
  source, equations, interpretive choices, fidelity report, figures and
  variants.
- `tests/`: analytical and regression checks.
- `docs/`: this vision, decisions and correspondence snapshots.
- `local/`: untracked working material (source PDFs, scratch output).

## Open threads

- Explain the 1983 Fig. 1a discrepancy (see the Daisyworld page).
- Choose the haze-world's radiative scheme: a parameterised fit to published
  1D photochemical and climate results, or something more mechanistic.
- Decide whether the Budyko–Sellers energy-balance model comes before or after
  the haze-world, since the haze-world may need ice-albedo feedback anyway.
