# Which lineages survive, and which leave a fossil?

[Interactive results](index.html) · [Figure](precision.png) · [Protocol](protocol.md) · [Timing check](mixing.md) · [Reproduction and tables](reproduction.md) · [First experiment](../release/README.md)

**A useful measurement target for the large matched study was about 4 percentage points of error in the resource fraction lost and 5% relative error in effective sampling effort.** Those are root mean square errors per record. At that precision the survival test recognised resource release in **3,914 of 4,096** synthetic studies (95.6%). It made **5** false calls against simple diversity dependence (0.12%) and **52** against its hardest rival (1.27%). A fresh simulation recognised 95.2%.

This example used eight matched pairs of unusually rich, well-dated records at survey depth 8. Each starts with 3,840 species. Within each pair we knew independently that the same 768 survived both initial shocks. Surveys two million years later detected 95.2% and 97.7% of those **still alive** in the respective arms. At the same measurement precision and depth, substituting independent communities for the two versions of each crisis cut sensitivity to **49.6%**. The data are simulations. No empirical mass extinction was fitted.

![Sensitivity over the precision grid and the consequences of scaling effort and mixing fossils of different ages](precision.png)

## A survival prediction from Cronus

After a fixed number of species disappear, does the amount of resource they held improve subsequent survival? The [original idea and its interpretations](../README.md) motivate the question. The [earlier experiment](../release/README.md) showed that surviving species can become more abundant, and easier to find, under either demographic mechanism. Recovery of total richness can also move in the opposite direction to survival of the same species.

We retained the biological model and shifted attention to the original species still alive after 2 Myr. We removed half the community from among species outside a designated focal cohort. Removing small neighbours released 25.3% of the pre-crisis budget on average. Removing dominant neighbours released 69.3%. Under proportional resource release, true survival in the same focal species rose from **84.9% to 89.7%**. Under a direct response to species count it changed by only **+0.014 percentage points**. All main comparisons below use the large, strongly selective design unless specified.

### Which abundance needs estimating?

Let $F$ be the fraction of pre-crisis resource use attributable to species that died in the shock. The ratio of their combined resource use to that of all survivors is $R=F/(1-F)$. Under proportional redistribution, an immediate survivor's allocation multiplies by $1+R$. The initial mass of a focal species is the same in both histories. For balancing its detection opportunities we can therefore **estimate a community total**. We do not require equally precise estimates for each species. The argument relies on known victim identities and a separate roster of the cohort at risk. A census of individuals may be a poor proxy for energy use.

In the main test a living lineage leaves Poisson finds in a thin horizon at 2 Myr. The rate scales with effective effort $E$, the square root of its current resource share and an unknown preservation multiplier specific to that species. We use independent measurements of $E$ and $R$ to estimate the survey multiplier $U=E\sqrt{1+R}$. We thin the record with the higher estimated multiplier to match the lower one. For a species with $k$ finds, keeping each with probability $h$ gives rediscovery probability $1-(1-h)^k$. Averaging this quantity avoids introducing another sampling lottery.

The primary test requires the high-release record to exceed the low-release record by more than one percentage point in balanced rediscovery, after subtracting a one-sided Student uncertainty margin across pairs. The unit of replication is a pair of crises. The [protocol](protocol.md#target-and-decision) explains why the test allows for a small positive effect even under a rival.

### Does the correction capture survival?

At the 4-point and 5% setting the observed balanced contrast was **+4.00 points**. We repeated the calculation after keeping only records from lineages alive after *both* interventions, with all others set to zero and the original denominator intact. This left **−0.39 points** and no positive release calls in 4,096 trials. Lineages surviving only one intervention therefore contributed **+4.38 points** before that offset. We calculated the difference before rounding.

If abundance after redistribution stayed fixed, balancing with exact inputs would cancel the change in detectability for a given survivor. In a living community, births split resources between parents and daughters, and later deaths redistribute them. The negative residual among common survivors measures part of this departure. Balanced rediscovery is a **detection-weighted** survival measure. The true survival advantage of 4.81 points was available only for validation.

| Rule at survey depth 8 | Release detected | Count mistaken for release | Fixed vulnerability mistaken for release | Common survivors alone called release |
|---|---:|---:|---:|---:|
| Raw rediscovery, correct ordering of losses | 91.8% | 15.9% | 24.2% | 9.6% |
| Balanced, 4 points and 5%, test against zero | 99.5% | 5.2% | 16.8% | 0.49% |
| Balanced, 4 points and 5%, one-point margin | 95.6% | 0.12% | 1.27% | 0% |

A fixed tendency for some species to persist, combined with a response to richness, was the hardest rival in this example. A positive contrast alone frequently confused that process with release. Other controls used a prescribed habitat clock, delayed response to the extra resources and the exact same richness history with different actors. [All decisions](results/calls.csv) · [Zero-margin comparison](results/zero.csv) · [Mean contrasts](results/effects.csv)

## How accurate is accurate enough?

A design passes if the lower uncertainty bound for sensitivity reaches 80% and the upper bound on false calls stays at or below 10% for **each** rival and control. Bounds allow for searching the grid. A reported tolerance also requires every tested combination of equally good or better measurements to pass. The estimates below are rounded empirical errors for the [two instruments](results/main-3840-instruments.csv). They are neither per-record guarantees nor confidence interval widths.

| Depth | Error in $F$, points | Relative effort error | Detected | Highest false rate | Adjusted lower sensitivity | Pass |
|---:|---:|---:|---:|---:|---:|:---:|
| 4 | 0 | 0 | 83.1% | 1.1% | 80.1% | Yes |
| 4 | 4.0 | 5.0% | 60.9% | 1.7% | 57.2% | No |
| 6 | 4.0 | 5.0% | 85.9% | 1.5% | 83.1% | Yes |
| 8 | 4.0 | 5.0% | 95.6% | 1.3% | 93.8% | Yes |
| 8 | 6.0 | 10.1% | 84.6% | 1.6% | 81.7% | Yes |
| 8 | 8.0 | 5.0% | 85.5% | 1.5% | 82.7% | Yes |
| 8 | 8.0 | 10.1% | 78.6% | 1.6% | 75.3% | No |
| 12 | 8.0 | 10.1% | 94.0% | 1.0% | 92.0% | Yes |

Depth is the expected number of occurrences for a living species of unit abundance and preservability at unit effort, integrated across collections at the horizon. At depth 8 there were **14,237 finds per matched pair** on average, before balancing. At depth 4 only the exact-input cell passed. At depth 16, raw rediscovery with the correct loss ordering already passed (99.6% sensitivity and 5.8% worst false calls). When nearly every surviving species leaves a record, thinning can cost information. There is no single precision limit independent of collection depth.

The 4-point and 5% example corresponds to log SD 0.20 on $R$ and 0.05 on $E$. Across records, 90% of the absolute errors in $F$ were within 6.6 points, and 90% of the effort errors within 8.3%. For the same example the ordinary 95% interval on sensitivity was 94.9–96.2%. The simultaneous lower bound was 93.8%, with an upper bound of 2.35% on the worst false rate.

### How the errors combine

For small log errors, $\delta\log U\approx\delta\log E+\phi F\,\delta\log R$. Effort enters directly. The error in lost-to-retained mass is attenuated by $\phi F$. This explains the trade-off in the figure. A scale error common to both arms cancels. At log SDs of .40 and .10, detection was 78.6% with independent errors, 65.2% with perfectly positively correlated errors and 97.1% with perfectly negatively correlated errors. The [measured error in the difference between survey multipliers](results/main-3840-balance.csv) helps explain these changes. When the same process can drive both errors, the design needs a separate check on their covariance.

* **Random errors by species.** Independent multiplicative errors with geometric SD 5 on each starting mass gave only 2.74 points of error in $F$ after summing. With 10.1% effort error the test detected 89.2% of release cases. At geometric SD 10 this fell to 79.3%. This averaging benefit assumes that we know which species disappeared and that errors across species are independent.
* **Selective error.** Interchanging 10% of victims with non-focal survivors, even with exact masses and effort, produced 18.0% false calls under fixed vulnerability. A consistent bias in the pre-crisis census also matters. With 400 pre-crisis observations and a mean of 400 effort controls at unit effort, sampling in proportion to the square root of mass while assuming direct proportionality gave **38.6%** false calls under fixed vulnerability. The correctly specified counterpart gave **1.1%**.
* **Effort bias.** With exact abundance, understating the high-to-low effort ratio by about 9.5% raised the worst false rate to 12.0%. Overstating it by about 10.5% reduced sensitivity to 80.7%, below the required lower bound. Ignoring effort variation altogether at 4 points of abundance error gave 41.2% sensitivity.
* **Wrong preservation law.** With perfect inputs, if detection scales linearly with abundance but the correction assumes a square root, the test falsely called release in **84.9%** of count histories and **94.3%** of fixed-vulnerability histories. The opposite problem also matters. If detection is independent of abundance, applying the same square-root correction gives just **1.6%** sensitivity. Precision in two inputs cannot compensate for a wrong observation model.

### What would independent calibration cost?

As an idealised translation into sample sizes, take a separate pre-crisis catalogue drawn in proportion to resource use. Count how many records belong to the known victims. In each later survey, count a separate standard whose expected yield at unit effort is known. These controls are drawn independently of the lineage finds used to score survival.

| Pre-crisis observations per pair | Expected controls per arm at unit effort | Error in $F$ | Effort error | Sensitivity | Worst false calls |
|---:|---:|---:|---:|---:|---:|
| 50 | 200 | 6.2 points | 8.1% | 85.4% | 1.3% |
| 100 | 200 | 4.4 points | 8.1% | 89.1% | 1.3% |
| 200 | 100 | 3.2 points | 11.4% | 83.8% | 1.2% |
| 400 | 400 | 2.2 points | 5.7% | 95.7% | 1.1% |

These counts estimate the aggregate fraction and effort **conditional on** the roster and calibration assumptions. Fifty finds cannot by themselves document which 1,920 species were lost. The table excludes the cost of establishing identities, time boundaries, proportionality and the large endpoint survey. A field sampling plan would have to cover those additional costs.

## Would a bigger fauna help?

Only with enough observations per lineage. The following comparisons use eight pairs and approximately 4 points and 5% error. The fixed-budget comparison keeps $mK$ equal across sizes. It produced 890–893 finds per pair on average.

| Starting species | Focal species per pair | True survival observed¹ | Fixed depth 8 | Fixed budget | Depth at fixed budget |
|---:|---:|---:|---:|---:|---:|
| 240 | 48 | 42.5% | 28.6% | 28.6% | 8 |
| 960 | 192 | 86.8% | 64.4% | 13.3% | 2 |
| 3,840 | 768 | 100% | 95.6% | 1.7% | 0.5 |

¹ Entries are sensitivities of the one-point rule. The truth column supplies both true survival and the true ordering of losses. More independent pairs help when errors are independent across records. At fixed depth 8, moving from eight to sixteen pairs at 960 species lifted sensitivity from 64.4% to 91.2%.

The counterfactual pairing is consequential. Independent communities vary in background turnover, composition and preservation. At 3,840 species with 4-point and 5% errors, eight independent pairs at depth 8 achieved 49.6%, and sixteen achieved 81.6% with an adjusted lower bound of 75.2%. With sixteen independent pairs at depth 12, sensitivity reached **88.3%**, the adjusted lower bound was **82.7%** and the worst false rate was **1.6%**. This required 32 separate communities and strong selectivity.

Less selective removals released about 39% versus 59% of resources. They produced only **2.21 points** of true survival advantage. Eight matched pairs at depth 8 then gave **27.0%** sensitivity. Even direct access to survival and ordering gave only 50.2% for this rule. Precision alone cannot create a strong intervention.

## How clean must the endpoint be?

The main experiment gave 2.6% sensitivity when the same total survey opportunity was spread across the full preceding 2 Myr. That motivated a [separately specified study with fresh random draws](mixing.md). The validation held survey depth at 8, with 3,840 species and eight matched pairs. It assigned a fraction of the nominal sampling opportunity uniformly to the preceding interval and the rest to the endpoint.

| Earlier opportunity | Sensitivity at 4 points and 5% | With the high-to-low effort ratio also 5.1% too high |
|---:|---:|---:|
| 0% | 95.2% | 86.0% |
| 1% | 93.9% | 83.4% |
| 2.5% | 91.7% | 79.2% |
| 5% | 88.1% | 71.3% |
| 7.5% | 83.6% | 62.8% |
| 10% | 78.3% | 55.3% |

The last passing level at 4 points and 5% was **7.5%** of earlier opportunity. With the extra systematic discrepancy it was just **1%**. At 6 points and 10% without added bias the last passing level was **0.5%**. At 10% earlier opportunity, 24.6% and 33.3% of the lineages dead by the endpoint left at least one find in the respective records. Even a small contribution of older occurrences can mask survival differences. The exposure fraction cannot be read as a dating tolerance in years or a percentage of misdated specimens. [Validation results](results/timing.csv) · [Earlier detections](results/earlier_finds.csv)

## Decision

The mechanism is recoverable in the synthetic experiment under demanding conditions. I would use **4 points on the aggregate resource fraction and 5% on effective effort** as a working benchmark for the deeper matched design. First check whether a candidate record can independently establish the crisis roster, the relation between resource share and preservation, and genuinely separate late from early observations. The biggest reason to reject a candidate might be temporal mixing or biased detection, even with thousands of well-estimated species.

There is no inference here about the role of Cronus in Earth's history. Before choosing a holdout, compare the achievable calibration and dating information against these conditions. Avoid using the same fossil sightings to certify that a lineage survived the shock and then to test whether it persisted.
