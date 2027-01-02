# Can a fossil record distinguish resource release from a response to richness?

**One-realm experiment, 2 January 2027.** Prospective internal protocol for the main simulations. Development histories used a different seed. This is a synthetic test of a proposed interpretation of [Bradshaw & Brook (2009)](https://conservationbytes.com/wp-content/uploads/2009/11/bradshaw-brook-2009-j-cosmology.pdf), sections 3 and 6–7. The essay supplies the analogy between species and individuals sharing a budget. We specify the equations, clocks, disturbance, preservation and inferential rules here. There is no empirical calibration or new use of Sepkoski's compendium.

## The question and the potential refutation

After half the lineages die, a survivor might respond to the resources those lineages held, or simply to how many neighbours remain. For equal shares the proposed processes are identical. Even with unequal shares, measuring how quickly richness returns can miss the distinction. An external clock can reproduce the entire richness path while assigning deaths to different lineages.

* **Primary practical test.** From one anonymous record after a random loss, discriminate immediate proportional release from simple diversity dependence using sparse first and last appearances in 4 Myr bins (`single/sparse4/linear/1`). Success requires useful sensitivity at low false positive rates under the rules below. This is a specified observation experiment. Its sampling intensity is hypothetical.
* **Primary mechanistic test.** At the same loss in numbers, can records reveal the effect of changing the budget fraction freed? Use the difference between two selective removals from the same starting community, with the same sparse ranges (`paired/sparse4/linear/1`). Neither the true dose nor identities enter. This counterfactual is available in simulation. Such replicated interventions would be exceptional in palaeontology.
* **Specificity.** Test each rival separately and require agreement across the five comparisons for a claim specific to immediate release. Evaluate the simple count rule on every rival as a diagnostic of false attribution. A success against counts alone cannot establish the mechanism.
* **Secondary tests.** Measure what temporal resolution, repeat collections, greater sampling, replication and access to focal identities buy. Report a flexible classifier as a sensitivity analysis. Evaluate shifts in sampling, starting distribution and selectivity without recalibrating. Interpret failures as limits of this test at these effect sizes.

Gemini 4 Carbon's design review motivated matching turnover, the share distribution comparison, exact event timing, alternative generators and time-correlated preservation. Claude Fable 5.2's review motivated the one-realm scope, equal losses with unequal fractions freed, the crossing of sampling regimes with a sampling dip, and a concealed test. The two independently considered the **proposal**. Neither has certified this implementation. OpenAI Codex (GPT-6) selected this protocol, including the sample sizes and pass criteria. We defer fitting elasticities, the species-to-genus observation problem, climate attribution, geography and a prospective empirical forecast.

## Conditioning and intervention

An independent unit starts with $K=N_0=240$ and a turnover scale $r$ sampled log-uniformly from 0.06 to 0.14 per lineage per Myr. Draw lognormal masses with log SD uniform on 0.55–1.05 and rescale the vector $w$ to sum to $K$. Eight Myr of shared prehistory provide ranges and detectability information. Going backwards, each slot changes occupant at rate $r$ with a fresh lineage ID and the same slot mass. This conditions all models on the same census, even down to the pre-crisis fossils. It makes no assumption that the census is an equilibrium of the post-crisis process. This experiment cannot test a cross-sectional forecast trained on historical extinction selectivity.

At time zero protect 48 exchangeable focal lineages from the initial shock only. From the other 192 remove exactly 120, choosing the lightest, a random sample without replacement or the heaviest. Replay from the same census, with independent post-crisis demographic and detection draws. Use the same effort and baseline preservability of each original lineage. There is no other mortality pulse. $L=0.5$ is the fraction lost and $F$ the fraction of the pre-crisis budget they carried. Immediately after the shock, the mean allocation is **2 in every arm**, even when a particular survivor receives radically different amounts.

## Six post-crisis generators

After each event let $n_i=K w_i/\sum_{\mathrm{living}} w_j$ and $y=N/K$. A parent persists and gives a uniform 0.2–0.8 fraction of its current mass to a new species. A death removes its mass. All models update the allocation for **detection**, even when the allocation has no effect on demography. Thus larger post-crisis populations can be easier to find under either hypothesis. We deliberately exclude drift, dispersal, environmental feedback and functional collapse.

Let $M_+$ and $M_-$ denote the initial census means of $\sqrt w$ and $1/\sqrt w$. They stay fixed for that community. Define

$$
B(x)=r\sqrt{x}/M_+,\qquad D(x)=r/(M_-\sqrt{x}).
$$

This choice matches both census-mean hazards to $r$ for the share and quality laws at baseline. It leaves the subsequent evolution of the distribution free. $K$ sets a scale and leaves the number of species free.

| Generator | Per-lineage birth and death hazards or event assignment | Purpose |
|---|---|---|
| `release` | $B(n_i),D(n_i)$ | Immediate redistribution drives turnover. |
| `count` | $r/\sqrt y,r\sqrt y$ | Direct diversity dependence, identical exponents in the equal-share limit. |
| `quality` | $B(q_i/y),D(q_i/y)$ | Fixed individual quality with a count response. For founders $q_i=w_i$ at census. Each daughter draws quality independently from the initial empirical distribution. Preferential removal can change the mix of vulnerabilities. |
| `habitat` | $r/u,r u$ with $u=\tanh(\operatorname{atanh}\sqrt{1-L}+rt/2)$ at each Myr midpoint | An externally prescribed recovery clock following the equal-share deterministic solution for $\sqrt y$. No dependence on the realised community. |
| `delay` | $B(x),D(x)$ with $x=n_i(1-F)/(1-L)$ for 4 Myr, then $x=n_i$ | A close relative of the target. Cancels the unequal shock dose initially, retaining responses to later events. Success against this rival is needed to identify immediacy. |
| `replay` | Copy every event time and sign from the corresponding release history. Choose a living actor uniformly at each event. | A constructed control with the identical richness trajectory and no individual hazard preference. No instantaneous hazard estimate is assigned to this conditioned path. |

For release, the immediate hazard ratio $\lambda_i/\mu_i$ of a given focal survivor is proportional to $w_i/(1-F)$. The dominant-removal to rare-removal ratio of those ratios is $(1-F_{\rm rare})/(1-F_{\rm dominant})$. The count, quality, clock and delay alternatives give one. Check every matched case to absolute log error below $10^{-10}$. This is an implementation check on an imposed rule. Population-mean rates depend on both fractional moments of the surviving distribution and need not follow this focal prediction.

Simulate 16 Myr by drawing an exponential time with the sum of all event hazards, then sampling the actor and event with probabilities proportional to their hazards. At calendar boundaries restart the exponential clock, which is exact for these piecewise-constant rates. Integrate exposures through every event. Right-censor living lineages at the horizon. Retain the last death, all extinctions and all failures to recover. Invalid clocks, nonfinite values, ledger mismatches or the 4,096-ID guard abort the experiment. There is no selection of successful worlds.

Record the first focal event (bud, death or neither), focal extinction and focal detection over the first 2 Myr. Also record population flows, first passage to 180 lineages (half the numerical deficit), time truncated at 16 Myr, final richness and extinction. Analyse arm differences within starting communities. Use normal Monte Carlo intervals on means across independent units. Ratios on the immediate log scale are reported as geometric means. The diagnostic histories remain separate from the classifiers.

## Fossilisation and information available

Within each 1 Myr bin $j$ sample independent Poisson occurrences conditional on the latent histories and observation effects. The sparse expected count for species $i$ is

$$
\psi\,p_i E_j d_j \int_{j}^{j+1}\mathbf{1}_{i\ {\rm alive}} n_i(t)^\phi\,dt .
$$

* Draw $\psi$ log-uniformly from 0.05 to 0.20 per Myr. Each lineage has a mean-one lognormal multiplier $p_i$ with log SD 0.6. Effort $E_j$ is mean-one lognormal with log SD 0.5 and stationary AR(1) correlation 0.7 on the log scale.
* Preservation drops to $d_j=0.35$ for the first three post-crisis Myr and equals one otherwise. Effort is observable in the repeat-data tiers. The dip, $\psi$, $p_i$ and $\phi$ are hidden. Use balanced regimes $\phi=0,0.5,1$. Draw dense collections with eight times the intensity, then thin each realised count by $1/8$ for the sparse record. Reuse the same finds at every resolution.
* We assume exact identities, a known crisis boundary, perfect bin assignment and one species per lineage. Taxonomic aggregation, uncertain dating and local disappearance may remove or mimic signal. Fossil intensity is an assumed function of current abundance. In particular a sighting measures both persistence and detectability.

| Data | What reaches the classifier |
|---|---|
| `richness` | True annual endpoint richness, a diagnostic control. |
| `full1`, `full4` | First and last occupied bin of every lineage ever present at 1 or 4 Myr resolution. No within-bin event order. |
| `sparse8`, `sparse4`, `sparse1`, `dense4`, `dense1` | First and last sampled bins only, at the stated resolution. Unobserved lineages leave no trace. |
| `sparse_repeat`, `dense_repeat` | Same 1 Myr ranges plus counts, effort and repeated sightings. |
| `tag_full` | Special control with the 48 known focal survivors and true numbers alive at 1, 2, 4, 8 and 16 Myr. |
| `tag_sparse`, `tag_dense` | Special controls with those identities supplied externally. Counts of finds, taxa seen and taxa seen from each window onwards, with boundaries at 0, 1, 2, 4, 8 and 16 Myr. |

Range summaries count first appearances, last appearances and single-bin taxa in each bin, plus the number detected before the crisis whose last record reaches each post-crisis bin or later. Repeated observations are also summarised over six non-overlapping 4 Myr windows. Record effort, finds per unit effort, distinct taxa, taxa seen in multiple 1 Myr bins, counts in three early abundance classes (finds per unit effort below 0.25, 0.25 to below 1, at least 1), numbers in those classes detected again in the next window, average finds per effort per observed taxon, and the fraction seen in multiple 1 Myr bins. Counts from the later window do not define the earlier classes. No variable divides individual finds by total finds. Recapture reflects both survival and preservation.

Each observation is either the random arm alone (`single`), the dominant-minus-rare feature difference (`paired`), or the pair of full feature vectors in rare then dominant order (`both`). The last allows absolute level information that subtraction discards. Comparing `both` to `single` changes the intervention **and** the amount of data. No generator label, budget fraction, ordering of lineage IDs, hidden absences or simulated biological diagnostic is included in fossil predictors.

## Estimation and decisions

For each data tier and layout fit a separate binary classifier for release against each rival, with equal class sizes. Primary scores are decision margins from standardised logistic regression with L2 penalty (inverse regularisation strength 0.01). The sensitivity analysis uses histogram gradient boosting, 90 iterations, learning rate 0.085, at most seven leaves, 60 observations per leaf minimum and L2 regularisation 5. No tuning on test data. Exactly identical paired training features return a constant score. Higher scores favour release.

Use one community or average the margins of eight independent communities in the same preservation regime, without passing regime labels to the classifier. Calibrate separately at each sample size on an independent balanced mixture. Given $n$ calibration units and $k=\lfloor0.05(n+1)\rfloor$, reject a rival above its $k$th highest score, and reject release below its $k$th lowest score. Ties retain a hypothesis. Call release only if it survives and the rival is rejected. Record when both remain plausible or both are rejected. Report actual errors overall and by $\phi$. A mixture threshold need not control errors in a given stratum or under changed conditions.

* **Useful separation** requires the lower 95% Wilson bound on sensitivity to reach 0.80 and the upper bound on the probability of a false release call to be at most 0.10. Ambiguous and double-rejection outcomes count against sensitivity. Apply the rule independently to each primary question. For the stronger mechanism claim, require a release call against all five rivals on the same observation and the above performance against each rival. Failure to separate delay limits any claim about timing.
* Report AUC with half credit for ties and an approximate 95% interval using the joint influence of the two scores from each matched unit. AUC is the chance of correctly ranking records from the two generators, with 0.5 for chance. Also report the balanced mean log-score gain over equal odds, using the logistic transform of the score (mean margin for groups), in nats. These are diagnostics of generator prediction. They do not estimate the probability that the mechanism operates on Earth.
* Intervals describe Monte Carlo uncertainty conditional on fitted scores and cutoffs. They are marginal, without multiplicity or training-variation adjustments. Subgroups, stress tests, nonlinear scores and eight-community results are secondary. A weak detectable association cannot rescue a failed primary decision.

## Allocation, concealment and checks

| Split | Independent starting communities | Use |
|---|---:|---|
| fit | 9,600 | Estimate scores |
| calibration | 4,800 | Set cutoffs |
| test | 9,600 | Primary evaluation, including 1,200 groups of eight |
| dip | 4,800 | Unrecorded post-crisis multipliers 0.12, 0.15, 0.20, 0.30, 0.50, then 1 |
| tails | 4,800 | Exponential initial masses |
| weak | 4,800 | Add independent Gaussian noise of SD 1.75 to log mass in the victim ranking only |
| equal | 1,200 | Release and count only, all masses equal after every event, identical random draws |

Each standard starting community supplies three arms for six generators, with dependence retained in analysis. The equal control supplies two generators. At 9,600 units a true 5% false positive rate has roughly 0.44 percentage points of 95% Monte Carlo half-width. For 1,200 groups the corresponding figure is 1.23 points. Balanced strata are assigned cyclically in blocks of eight. In the equal control require identical histories and features, identical predictions and AUC 0.5. Record the rate at which a classifier trained on heterogeneous communities still calls release in that unfamiliar setting. Only a classifier told of exact equivalence should be expected always to abstain. The richness-only replay comparison must abstain.

All variants of a community remain in one split. The [code](../../../src/terra_prisca/cronus/release/) fixes main base seed 27010204 and separate practice base 53714. Distinct splits use offsets of 100. Run independent streams for the census, survey, dynamics, observations and label permutations. In each concealed split, shuffle generator columns separately for each community. Save observable features, keys and diagnostic histories separately, with SHA-256 receipts. Fit and predict each record without the keys, then save all scores and cutoffs before decoding. Check digests between stages. The same investigator wrote the simulator and scorer. The separation is procedural with public seeds. There is no independent third-party escrow.

Practice runs used up to 240 evaluation units per split to debug the pipeline. They motivated retaining both the full selective pair and identities as secondary controls after seeing that even a count-driven community could show a large change in resighting. The main split is reserved for one evaluation with these choices fixed. If any invariant fails, disclose the problem and regenerate with new seeds after repair. No unplanned reclassification of a primary test.
