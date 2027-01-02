# How much independent abundance and survey information does a survival test need?

**Prospective simulation protocol · 2 January 2027.** This follows the [first one-realm experiment](../release/README.md). The question is whether more resources released by a fixed numerical loss improve *subsequent survival of the same lineages*, and how accurately we must reconstruct the exposure to test that prediction. We will vary both the size of the community and the information available per lineage. All calibration quantities here are hypothetical. No empirical occurrence record will be opened.

## Target and decision

Each paired intervention removes half the community twice. The losses are concentrated among species with small or large resource shares. The same focal species survive the shock itself in both histories. A lineage survives to the target time if the original species is still extant 2 Myr later. Budding preserves the parent. Its daughters cannot stand in for a dead parent.

The biological target is the difference in survival proportions among these founder species, high minus low fraction of pre-crisis resources lost. The observable test uses the difference in their **rediscovery** after trying to balance sampling opportunity. We will measure the true contrast separately. We will also score an artificial record restricted to lineages that survived both histories, preserving the original denominator and deleting every other observation in both records. This stringent detection control cannot have a survival difference.

* **Primary comparison.** Eight independent matched pairs, a thin fossil horizon 2 Myr after the shock, strong selective removal, and the correct square-root response of preservation to abundance. Test 240, 960 and 3,840 starting species. The principal accuracy surface uses five levels of survey intensity and two independent record-level error scales. Include perfect inputs and a truth benchmark observing survival itself.
* **Primary rule.** Call a release signal if the mean balanced rediscovery difference across the pairs, less the one-sided 95% Student critical value times its standard error across pairs, exceeds **0.01**. One percentage point is a chosen minimum observable contrast. It is about a fifth of the previously simulated true advantage. Development runs at high richness showed that a fixed vulnerability model could cause a smaller positive contrast. Report also how often the lower limit clears zero. The latter is a diagnostic. No tuning on main outcomes.
* **Success.** Require a lower bound of at least 80% on sensitivity, and an upper bound of at most 10% on false calls for **each** of the five rival mechanisms and the common-survivor control. Demand simultaneous bounds across the search as specified below. To report a tolerance for independent log errors, all tested cells with both errors no larger at that depth, replication and richness must pass. Report the grid boundary, with no interpolation and no claim of an information-theoretic limit.
* **Secondary tests.** Compare 16 and 32 matched pairs, independent communities, a weaker shock contrast, other preservation laws, time-averaged deposits, selective errors and finite calibration samples. Compare more species at fixed depth and at fixed nominal collection budget. Assess absolute survival and the direction of preservation bias. A positive call supports a model comparison conditional on the assumptions. Non-detection leaves the mechanism unresolved.

## Biological model

Use the same [six generators](../release/protocol.md#six-post-crisis-generators) and distributions as before, with the shorter observation period and scalable populations. For each independent starting community draw the background turnover rate $r$ log-uniformly from 0.06 to 0.14 per Myr. Draw the log SD uniformly from 0.55 to 1.05, then independent lognormal masses $w_i$ with this SD and log mean zero. Rescale to sum to the initial species count $K$. The first $q=K/5$ exchangeable species are focal. Among the rest, remove exactly $K/2$ of the lightest or heaviest. The weak test ranks by log mass plus independent normal error with SD 1.75. Each pair uses the same ranking. The fraction of resources released is $F=\sum_{\mathrm{victims}} w_i/K$.

At any time there are $N$ species with masses $w_i(t)$, total $W$ and shares $n_i=K w_i(t)/W$. Death removes the species and its mass. A birth splits off a uniform fraction from 0.2 to 0.8 of the parent's mass. All mechanisms update shares for detection. Write $B(x)=r\sqrt{x}/M_+$ and $D(x)=r/(M_-\sqrt{x})$ for birth and death hazards with $M_\pm$ the initial means of $w^{\pm 1/2}$.

| Mechanism | Demography over these 2 Myr |
|---|---|
| Release | $B(n_i), D(n_i)$ |
| Count | $r\sqrt{K/N},r\sqrt{N/K}$ |
| Quality | $B(x),D(x)$ for $x=q_i K/N$ with fixed founder quality equal to starting mass and independent empirical quality draws for daughters |
| Habitat | $r/u,ru$ for the prescribed clock $u=\tanh(\operatorname{atanh}\sqrt{0.5}+rt/2)$ at each Myr midpoint |
| Delay | $B(x),D(x)$ with $x=2(1-F)n_i$. The excess or shortfall relative to doubling is suppressed throughout the window. |
| Replay | Same times and signs as release in this arm. Choose each actor uniformly from the living species. |

Keep every history. The [tree implementation](../../../src/terra_prisca/cronus/persistence/dynamics.py) factors total hazards into sums of leaf weights times shared multipliers. The event clock is exponential, restarted at calendar boundaries. A birth updates the parent and one new leaf. A death clears one leaf. The implementation integrates $\sqrt{K/W(t)}$ between events and updates integrated founder exposures at each change in their own mass. Invalid clocks, violation of mass or event ledgers, or exhaustion of the $2K$ identity capacity abort the run. The [tests](../../../tests/test_cronus_persistence.py) include a separate direct calculation of all hazards and exposure increments with the same random variates, at every population size.

## What a fossil record supplies

Assume an independent roster of the initial victims and of focal species at risk immediately **after** the shock. No later occurrence is used to put a species on this roster. Assume exact taxon links, equal time boundaries and no false finds, reworking, migration or taxonomic aggregation. These are favourable assumptions. The independent layout uses the first anonymous arm of one community and the opposite arm of a second community with independently drawn species, turnover and survey. The two communities have the same nominal $K$. This layout has no common-survivor control.

For a thin endpoint horizon, conditional on the simulated path, the occurrence count for an extant focal species is Poisson with mean

$$
m E_a p_i n_{ia}(2)^\phi.
$$

An extinct species contributes zero. The intensity $m$ is expected finds for a living species of unit share and preservability at unit effort. The horizon has negligible biological duration. Increasing $m$ represents more collections at that horizon. Its physical feasibility is open. The effective effort $E_a$ includes sampling and preservation through the crisis. It has mean one, log SD 0.5, and is independent across arms. The taxon multiplier $p_i$ is mean-one lognormal with log SD 0.6, shared across paired arms, unknown to the analyst. Effort and multipliers are shared across mechanisms, conditional Poisson innovations are separate. At each setting higher depths add independent Poisson increments to the same discoveries. All calculations use species counts including the known number with no subsequent finds.

* Main $\phi=0.5$. Depths $m=1/16,1/4,1/2,1,2,3,4,6,8,12,16$. Full accuracy grids at 4, 6, 8, 12 and 16. Compare equal $mK$ within a replication level or equal $mK$ times the number of pairs across designs. This fixes reference sampling opportunity. Report actual mean numbers of finds too.
* At depths 4 and 8, observe the same biological histories under four other processes. Use the initial reallocation $w_i/(1-F)$ for detection of endpoint survivors, use the mean of $\mathbf1_{i\ \mathrm{alive}}\sqrt{n_i(t)}$ through the whole 2 Myr, or generate the endpoint with $\phi=0$ or $1$. In the integrated case extinct species may leave earlier records. Its total exposure is divided by two to keep reference sampling opportunity comparable.
* For the two alternative exponents score with the correct value and with 0.5. For the main survey also try assumed exponents 0, 0.25, 0.40, 0.45, 0.55, 0.60, 0.75 and 1.

## Measurements and correction

A census in units of proportional resource use is assumed. A count of individuals would need an appropriate conversion. Immediately after loss the relative abundance multiplier is $G=1/(1-F)=1+R$, where $R$ is total pre-crisis mass of victims divided by that of survivors. Because we compare the same focal species in two histories, it is the aggregate ratio that matters for the initial detection correction. Multiplying all starting estimates by the same constant changes nothing.

The main instruments return $\log\hat R=\log R+aZ_A$ and $\log\hat E=\log E+eZ_E$, with independent standard normal errors per arm, shared by all species in that record. Errors are median-unbiased on ratio scales. Vary the log SDs, reusing the same standard draws. Translate them into measured root mean square errors in $F$ (percentage points) and relative effort (percent). The [design](../../../src/terra_prisca/cronus/persistence/design.py) fixes the grid and cases.

* $a$ is 0, .05, .10, .15, .20, .25, .30, .40, .50, .60, .80, 1 or 1.5.
* $e$ is 0, .025, .05, .075, .10, .125, .15, .175, .20, .25, .30, .40 or .60.
* Anchor comparisons use $(a,e)=(0,0),(.20,.05),(.40,.10)$.

For two anonymous arms compute $\hat U_a=\hat E_a(1+\hat R_a)^{\hat\phi}$ and retain each find with probability $h_a=\min(\hat U_0,\hat U_1)/\hat U_a$. A species with $k$ finds then has probability $1-(1-h_a)^k$ of still being detected. Sum these probabilities and divide by $q$ to get a balanced fraction $B_a$. Use the exact expectation over thinning. Do not simulate another sample. The pair score is

$$
d=\operatorname{sign}(\hat R_1-\hat R_0)(B_1-B_0).
$$

Include ties as zero. Raw and true-survival comparisons set both retention probabilities to one. No unobserved survival state, post-crisis abundance, other treatment labels or true effort enters a noisy comparison. A matched pair contributes one observation, regardless of its number of species. For $b$ pairs the rule uses $\bar d-t_{0.95,b-1}s_d/\sqrt b$. This is a fixed decision statistic whose performance we measure directly across simulations. It need not be a calibrated confidence bound for every distribution.

With exact inputs and the *initial* detection law the expected difference for a given species, ordering the higher release first, conditional on survival indicators $S$, equals

$$
\big[1-\exp\big(-m p_i w_i^\phi\min_a U_a\big)\big](S_{i,H}-S_{i,L}).
$$

Under that assumption a pure detectability change cancels. The result is still a detection-weighted contrast. In the main survey, subsequent deaths and mass splits alter abundance even among the same surviving species. The common-survivor record directly measures that contribution. Its paired mean subtracted from the full mean isolates the contribution of discordant survival. The latter is also detection-weighted. Neither quantity estimates an unweighted survival probability without further assumptions.

## Measurement challenges at depths 4 and 8

1. **Species errors.** Estimate each starting mass once with independent multiplicative errors of geometric SD 1.25, 1.5, 2, 3, 5 or 10, shared between interventions. Sum by victim set. Combine with $e=0,.05,.10,.15,.20$. Also swap a rounded 2.5%, 5%, 10% or 20% of victim identities with randomly selected non-focal survivors at equal counts, otherwise keeping inputs exact.
2. **Systematic discrepancies.** Add a fixed difference to log effort or log abundance ratio errors, half in each direction for the heavy and light interventions. Test both signs of .01, .025, .05, .075, .10, .15, .20, .30 and .40 with the other instrument exact. Bias is defined by selection arm even for weak selectivity. Also set all estimated efforts to one, or impose perfectly correlated or anticorrelated random errors at $a=.4,e=.1$.
3. **Ideal finite calibration samples.** Independently sample pre-crisis items with replacement in proportion to starting mass. Use one shared catalogue per pair. If $X$ of $L$ items belong to victims, estimate $R$ by $(X+.5)/(L-X+.5)$. Independently draw a standardised control count $C\sim\mathrm{Poisson}(J E_a)$ in each arm and estimate effort by $(C+.5)/J$. Cross $L$ and $J$ at 25, 50, 100, 200, 400, 800 and 1,600 using nested samples. Neither stream uses the focal endpoint finds. These counts assume the identities and sampling calibration are already known. They cannot establish either. At $L=J=400$ draw new samples proportional to $w^\theta$ for $\theta=.5,.75,.9,1.1,1.25,1.5$ while assuming proportionality to mass.

## Evaluation and integrity

For each $K$, generate 32,768 independent main starting communities. Add 16,384 with weaker selection at $K=3,840$. Each has two arms and six biological histories per arm. The common-survivor record costs no additional history. This gives 1,376,256 biological histories. Divide each split into disjoint groups for each design. The eight-pair main comparison has 4,096 trials per mechanism per size. The independent design uses twice as many starts per pair and tests eight or sixteen pairs. Designs reuse the same histories. Never pool them as independent evidence.

Report two-sided exact 95% binomial intervals for sensitivity and the largest upper limit for rival call rates. To authorise grid selection, additionally use one-sided exact binomial limits with tail area $0.05/102900$. This Bonferroni denominator covers four splits, all 1,225 configurations, three group sizes and seven bounds per configuration. It overcounts some independent-cohort comparisons. The simultaneous limits apply to the one-point rule only. Preserve all primary failures. Stress tests assess transfer outside the main assumptions.

Development used separate random streams, including small panels of 800 and 3,200 starts per tested size to choose survey depths and assess rival effects, and practice seed 531863 to exercise the workflow. The main base is 27010235. Split, size and chunk identify independent sequences with separate streams for starting communities, dynamics, survey effects, instruments, fossils and random permutations. Hide mechanism order within blocks of 32 pairs. Randomise arm order for each two adjacent pairs to permit the independent comparison. Keep keys and biological ledgers separate. Save anonymous contrasts and calls, hash the receipts and commit the hashes before decoding. Procedural concealment with public seeds is not independent escrow. There is no training phase. A material failure requires disclosure and a new seed before replacing the main experiment.

OpenAI Codex (GPT-6) designed and implemented this extension. The earlier proposal reviews by Gemini 4 Carbon and Claude Fable 5.2 motivated the competing mechanisms, matched interventions and preservation challenges. Those reviews preceded this protocol.
