# What survives fossilisation?

[Interactive results](index.html) · [Frozen protocol](protocol.md) · [Numerical tables](results/test/) · [Reproduction](reproduction.md) · [Four-realm pilot](../pilot.md)

**A weak signal survives in a sparse fossil record. It falls well short of reliable identification.** In one synthetic crisis, a test based on first and last appearances recognised 7.75% of resource-release histories and falsely called release in 5.02% of count-driven histories. A more powerful design succeeded against simple diversity dependence with dense collections and replicated selective losses. Other plausible explanations still fooled it.

The comparison concerns a specific idea from [Bradshaw & Brook (2009)](https://conservationbytes.com/wp-content/uploads/2009/11/bradshaw-brook-2009-j-cosmology.pdf). After extinction, do survivors respond to the resources their neighbours held, or simply to how many neighbours are gone? The paper supplies the ecological question. We chose the mathematical response and tested its observability in simulated species histories. No real fossil, isotope or temperature series enters this experiment.

![Matched survivors benefited from the loss of large neighbours, but observed sightings rose similarly under both mechanisms. Detection of release improved with dense repeated observations and replication.](finding.png)

## A real benefit almost disappears from view

In each of 9,600 independent test communities, 240 species share a fixed budget. Protect the same 48 from the initial shock. Remove 120 of the other species, either at random, from the smallest upwards or from the largest downwards. After the shock, all species can die or give rise to daughters.

The two selective removals free **25.4% and 69.2%** of the original budget on average. The mean allocation across all 120 survivors is two units in both cases. What changes is who has that energy. Under proportional redistribution, the same focal survivors have an immediate birth-to-death hazard ratio **2.44 times** as large after losing dominant neighbours (geometric mean across matched histories). Under the count rule the factor is exactly one. The hazard calculation checks what was programmed. The observations provide the test.

| Measured over the first 2 Myr | Rare neighbours removed | Dominant neighbours removed | Change in percentage points, 95% interval |
|---|---:|---:|---:|
| Focal mortality under release | 14.91% | 10.18% | −4.73 [−4.86, −4.60] |
| Focal mortality under the count rule | 12.78% | 12.74% | −0.03 [−0.17, +0.10] |
| At least one focal fossil under release | 7.07% | 11.12% | +4.05 [+3.91, +4.18] |
| At least one focal fossil under the count rule | 7.22% | 11.15% | +3.92 [+3.78, +4.06] |

The last two rows measure the probability of detecting a given focal species. Abundance can improve preservation under either rule. Comparing the two changes directly gives a **4.70 percentage point survival advantage** for release [4.51, 4.89], yet only **0.12 points** of extra fossil detection [−0.03, +0.28]. With sampling proportional to share, detection rises by 8.53 and 8.58 points respectively. Observing more survivors after a crisis is an unreliable test of why they persisted.

[Immediate prediction](results/test/immediate.csv) · [Event and detection means](results/test/histories.csv) · [Sampling regimes](results/test/sampling.csv) · [Matched differences calculated after decoding](followup/contrasts.csv)

## Why the whole community moves the other way

When dominant neighbours disappear, the 48 focal survivors benefit. The other 72 survivors now come from the low end of the original allocation. Their higher extinction risk more than offsets the focal benefit. The immediate population-mean extinction hazard rises and the mean birth hazard falls.

| Survivors | Mean allocation after rare loss → dominant loss | Instantaneous death hazard per Myr |
|---|---:|---:|
| Same 48 focal species | 1.35 → 3.26 | 0.0810 → 0.0519 |
| Other 72 species, different identities | 2.44 → 1.16 | 0.0512 → 0.0738 |
| All 120 | 2.00 → 2.00 | 0.0631 → 0.0651 |

In the release histories the fraction regaining half the lost richness by 16 Myr falls from 88.2% to 82.8%. The mean time, counting failures at 16 Myr, rises from 9.83 to 10.82 Myr. The corresponding change under the count rule is −0.003 Myr. No community went extinct in this parameter range. We retained every history including those that failed to recover.

The [composition calculation](followup/composition.csv) is an explanatory follow-up using the original starting states. It explains the immediate reversal. Subsequent births and deaths also change the composition, so the calculation alone cannot predict the full recovery time.

## How well did the tests discriminate?

We fitted logistic regression on 9,600 separate communities and selected cutoffs on 4,800 others. A release call requires rejecting the rival while retaining release. The method may leave both explanations plausible or reject both. Useful performance requires the **lower** 95% bound for sensitivity to reach 80% and the **upper** bound for false release calls to stay at or below 10%. Intervals describe test simulation uncertainty with the trained rules fixed.

| Primary test on sparse 4 Myr ranges | AUC | Release identified | Count mistaken for release | Both plausible¹ |
|---|---:|---:|---:|---:|
| One random loss | 0.601 | 7.75% [7.23, 8.30] | 5.02% [4.60, 5.48] | 85.1% |
| Difference between selective removals | 0.526 | 6.05% [5.59, 6.55] | 4.73% [4.32, 5.17] | 89.7% |

¹ Averaged over equal numbers from the two generators. AUC measures how often a randomly chosen release history outranks a count history, with half credit for ties. The intervals were 0.596–0.606 and 0.518–0.534. Boosted trees gave AUCs of 0.617 and 0.529. Both primary tests failed the practical criterion. AUC above chance is compatible with very few decisive calls.

A random removal usually frees nearly half the budget, close to the 50% loss of species. The delayed-dose alternative still doubles effective shares at the shock and suppresses only the excess or shortfall relative to that doubling. Its AUC against immediate release in the single sparse test was 0.499. Selective removals provide a much stronger test of timing.

The analyst knows the crisis boundary. In the selective design the analyst also knows which kind of neighbour was removed. The primary fossil tests hide the true energy fractions, the species that died, the focal identities and the demographic event histories. The special tagged tests explicitly provide identities. The replay control preserves every event time and the entire richness curve while randomising which lineage experiences the event. A classifier trained on the two richness curves alone always abstained.

[All pairwise tests](results/test/pairwise.csv) · [Errors against every rival](results/test/specificity.csv) · [By preservation regime](results/test/strata.csv)

## Which observations helped?

The sparse random-loss record contains about 296 post-shock finds and detects 34.2% of all species present after the crisis under release, averaging across communities. Dense sampling has eight times the expected number of finds and detects 72.7%. Repeat data include absolute finds per unit effort and subsequent sightings in separate windows. Merely narrowing the bins from 4 to 1 Myr changed sensitivity from 7.75% to 7.82%.

| Secondary comparison against counts | Release identified | False release calls |
|---|---:|---:|
| One random loss, sparse repeat finds | 15.2% | 4.9% |
| One random loss, dense repeat finds | 28.2% | 5.3% |
| One random loss, complete 4 Myr ranges | 35.4% | 4.6% |
| Eight independent random losses, dense repeat finds | 64.5% | 4.7% |
| Eight selective pairs, only the difference in dense repeat data | 33.7% | 6.4% |
| Eight selective pairs, both dense records | **88.1%** [86.1, 89.8] | **5.5%** [4.3, 6.9] |
| Eight selective pairs, differences in dense finds of the 48 known survivors | **87.3%** [85.3, 89.1] | **3.3%** [2.5, 4.5] |

Eight selective pairs require **16 records**, with two counterfactual removals at each of eight independent starting communities. The 1,200 test groups share the abundance dependence of sampling within each group. Retaining both records lets the model use overall levels and turnover signatures that subtraction discards. Its success cannot be attributed to the resource dose alone. The tagged test is more direct but requires independent knowledge of which species survived both shocks. Finding them in the focal deposits and then using those same occurrences to score survival would be circular.

### Could a different explanation fool the successful count test?

Yes. For eight selective pairs with dense repeat finds, applying the **same count-only rule** to fixed individual quality gave 92.2% false release calls. When the dose effect was suppressed for 4 Myr it gave 96.1%. Each rival was separable in its own dedicated two-way comparison. Requiring all five comparisons to support release on the **same case** gave 77.9% sensitivity [75.5, 80.2], with at most 5.3% false calls across rivals. It misses the specified criterion. Boosted trees gave 71.2% for this stricter test.

Why did the joint rule miss? Of 1,200 true release cases, 935 passed all five comparisons. In another 99 cases every rival was rejected, but a separate lower-tail check also rejected release at least once. In 89 cases at least one rival remained plausible without rejecting release, and 77 cases encountered both problems. Thus the decision rule itself contributes to the shortfall. This [post hoc breakdown](followup/decisions.csv) keeps all original cutoffs. It cannot establish an absolute limit to identification.

The strongest positive control used both selective histories in eight communities with **complete** 4 Myr ranges. The joint rule reached 85.0% [82.9, 86.9], with at most one false call in 1,200 cases per rival. This shows the panel can contain the necessary information under ideal observation. No sampled-data setting passed this joint test in the main evaluation.

### How fragile is the result?

The following scores use the same frozen count comparison with both dense records from eight selective pairs. These are different test populations. There is no adjustment of cutoffs.

| Change | Release identified | Count mistaken for release |
|---|---:|---:|
| [Original mixture](results/test/pairwise.csv) | 88.1% | 5.5% |
| [Longer and deeper collection gap](results/dip/pairwise.csv) | 35.3% | 0.5% |
| [Less selective removal](results/weak/pairwise.csv) | 77.7% | 6.2% |
| [Exponential starting shares](results/tails/pairwise.csv) | 100% | 4.3% |

Even the last row is a warning. The same rule called release in 61.7% of [replays with exponential shares](results/tails/specificity.csv). In the original test, with sampling independent of abundance, sensitivity was 66.0% and false calls reached 15.25%. With sampling proportional to abundance the corresponding figures were 99.5% and 0% in 400 groups. Preservation can both confound a direct survival comparison and convey information about abundance to a classifier trained on a particular model.

When shares are forced equal after every event the release and count generators give **identical records**. The previously trained rule still called release in 62.7% of each set in this dense design. [AUC was exactly 0.5](results/equal/pairwise.csv). An unfamiliar world can attract confident labels despite complete observational equivalence.

## Decision

**Stop short of an Earth fit.** The primary tests failed, and richer records did not consistently identify immediate release across rivals and sampling assumptions. This is a measured limitation of the chosen summaries, classifiers and synthetic conditions. It leaves open what other observation models could achieve.

The most informative next comparison would hold the *same observed species* at risk and separate evidence for pre-crisis abundance from evidence for later persistence. A credible design would need an independent measure of sampling effort and its crisis-related drop, comparable replicates, constraints on the abundance–preservation relationship and controls for persistent vulnerability. Test feasibility on synthetic data before choosing any new fossil holdout. Environmental attribution and the balance between Gaia and Medea remain open.
