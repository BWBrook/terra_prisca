# A fresh check of temporal mixing and survey bias

**Supplementary protocol · 2 January 2027.** This question arose *after* the [main results](results/receipt.json) were decoded. Rediscovery at a single horizon performed well in one large design. Pooling the entire two-million-year interval performed poorly. We now test how easily time mixing and differential survey bias erase the advantage. This follow-up cannot change the main answers.

Use a new base seed 27010279, 32,768 independent starts, 3,840 species and eight matched pairs per study. Use the original strong intervention, six biological generators, 2 Myr horizon, known cohort of 768 per pair and effective depth 8. Fix the true and assumed preservation exponents to 0.5. Run the same one-point test. The earlier protocol fixes all biological and observation parameters except as follows.

## Change only what gets into the endpoint sample

Allocate a fraction $\rho$ of sampling opportunity uniformly through the preceding two million years and the rest to the endpoint. The occurrence mean is

$$
8 E_a p_i \left[(1-\rho) \sqrt{n_{ia}(2)}+
\frac{\rho}{2}\int_0^2 \sqrt{n_{ia}(t)}\,dt\right],
$$

taking the share to be zero after death. Use $\rho=0,.005,.01,.025,.05,.075,.10,.15,.20,.30,.50,1$. The same two underlying Poisson processes supply nested draws with rising historical and falling endpoint exposure. This preserves nominal survey opportunity. The realised fraction of older finds and the fraction of extinct species detected can differ from $\rho$. The experiment represents contamination from a known age distribution. It cannot give an age-resolution requirement in years.

Use $a,e$ log errors in the [main protocol](protocol.md#measurements-and-correction) of $(0,0),(.20,.05),(.30,.10),(.40,.10)$. Cross each with a fixed differential bias of $-.05,0,+.05$ in estimated log effort. Add half this bias to the heavy arm and subtract half in the light arm before concealing their order. Thus $+.05$ overstates the heavy-to-light effort ratio by 5.13%. The analyst treats the entire sample as contemporaneous. No attempt is made to optimise a correction for age mixing.

## Evaluate before interpreting

The original five rivals and common-survivor control remain. An additional control retains all founders with the same endpoint status under both losses, including those dead by 2 Myr in both histories. They can contribute older finds. Other species are set to zero in both records, with the full cohort retained as denominator. Report how often an organism that died before the endpoint leaves a find, by arm.

Score shuffled records using only the supplied instruments and counts. Store decisions, anonymous histograms, keys and SHA-256 hashes before revealing mechanisms. Require a lower sensitivity bound of 80% and upper false-call bounds of 10% for every control using one-sided exact binomial limits with tail area $0.05/(12\times4\times3\times8)$. This follow-up has its own simultaneous coverage. Report a tolerance only through a sequence of passing tested fractions beginning at zero. A trial with no added mixing or bias is a fresh replication of that main setting with the extra control.

[Source](../../../src/terra_prisca/cronus/persistence/mixing.py) · [Tests](../../../tests/test_cronus_mixing.py)
