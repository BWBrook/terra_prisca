# The long-term carbon cycle: GEOCARB, COPSE and SCION

Rock weathering, burial and degassing set atmospheric CO₂ over hundreds of
millions of years. Berner's GEOCARB models first turned this cycle into a
quantitative Phanerozoic CO₂ history. COPSE and SCION later coupled it to
oxygen, nutrients and climate. This page reconstructs the lineage one faithful
paper at a time, starting with GEOCARB I.

## GEOCARB I (Berner 1991)

Status: **in progress on branch `model/geocarb`.** Built so far:
- the faithful core;
- the table-only identities;
- the conservation tests.

The forcings Berner gives only as figures (Figs 2–4) have not yet been
digitised, so no end-to-end run is scored yet. The proposal, Codex's review
(GC-R1 to R20) and the declared readings are on board thread 199 (message
3904 holds the dispositions).

### Sources

The citations were checked against Crossref on 27 November 2026. The AJS
permissions page states that the publisher holds the copyright for articles
published before 2023, and the other publishers' PDFs are copyrighted too.
The PDFs therefore stay in `local/sources/geocarb/` and are not
redistributed.

| File | Source | SHA-256 |
|---|---|---|
| `berner1991.pdf` | Berner, R. A. (1991). A model for atmospheric CO₂ over Phanerozoic time. *Am. J. Sci.* 291, 339–376. [doi:10.2475/ajs.291.4.339](https://doi.org/10.2475/ajs.291.4.339) | `07ba517ba6810c9ad2394382f6dd3b313380383b1130d7482515e16bf2c9c1a8` |
| `berner1990.pdf` | Berner, R. A. (1990). Atmospheric carbon dioxide levels over Phanerozoic time. *Science* 249, 1382–1386. [doi:10.1126/science.249.4975.1382](https://doi.org/10.1126/science.249.4975.1382) | `b53fa9ee12ac9eece8c6e828afc460ba98dbee0dbdea3b99c4a4637664167b7a` |
| `berner1987.pdf` | Berner, R. A. (1987). Models for carbon and sulfur cycles and atmospheric oxygen. *Am. J. Sci.* 287, 177–196. [doi:10.2475/ajs.287.3.177](https://doi.org/10.2475/ajs.287.3.177) | `1e5eb9cde97205b140c7a0007e33f03231050c480cf61beeba158ecc6dea6312` |
| `berner_canfield1989.pdf` | Berner, R. A. & Canfield, D. E. (1989). A new model for atmospheric oxygen over Phanerozoic time. *Am. J. Sci.* 289, 333–361. [doi:10.2475/ajs.289.4.333](https://doi.org/10.2475/ajs.289.4.333) | `b0bc8948461443d58f12cfe1e78c2539f853ef981d2c7324c4b494d6b9855142` |
| `barron_sloan_harrison1980.pdf` | Barron, E. J., Sloan, J. L. & Harrison, C. G. A. (1980). *Palaeogeogr. Palaeoclimatol. Palaeoecol.* 30, 17–40. [doi:10.1016/0031-0182(80)90047-4](https://doi.org/10.1016/0031-0182(80)90047-4) | `ef2dd4c6d65a46ae7d59fa11ad541b7ec766203150118b540800fd4e90478381` |
| `tardy_nkounkou_probst1989.pdf` | Tardy, Y., N'Kounkou, R. & Probst, J.-L. (1989). *Am. J. Sci.* 289, 455–483. [doi:10.2475/ajs.289.4.455](https://doi.org/10.2475/ajs.289.4.455) | `6398f19b5f2e0ad24e7ba8a5c487c5edb9a189ca36ae2fb75364184d17f3db13` |
| `gaffin1987.pdf` | Gaffin, S. (1987). *Am. J. Sci.* 287, 596–611. [doi:10.2475/ajs.287.6.596](https://doi.org/10.2475/ajs.287.6.596) | `1aac0cdd815d6a177adacb51704935459401f9fb28be47fd981f5c5050f6d739` |
| `berner_lasaga_garrels1983.pdf` | Berner, R. A., Lasaga, A. C. & Garrels, R. M. (1983). *Am. J. Sci.* 283, 641–683. [doi:10.2475/ajs.283.7.641](https://doi.org/10.2475/ajs.283.7.641) | `e729996e4a82d2b8ed4fd5a1bbffb4c625cdc30a1600abed953808371f6de830` |
| `garrels_lerman1984.pdf` | Garrels, R. M. & Lerman, A. (1984). *Am. J. Sci.* 284, 989–1007. [doi:10.2475/ajs.284.9.989](https://doi.org/10.2475/ajs.284.9.989) | `46cdcd8207858c97e9f413a73aedd77b272498dce265b4c3fb47551cfa1d1dcf` |
| `wilkinson_walker1989.pdf` | Wilkinson, B. H. & Walker, J. C. G. (1989). Phanerozoic cycling of sedimentary carbonate. *Am. J. Sci.* 289, 525–548. [doi:10.2475/ajs.289.4.525](https://doi.org/10.2475/ajs.289.4.525) | `708b17f25e38fabce639944a43a8a1ab9ff02905dfbd293a71d8f8cf0419f288` |
| `berner1989.pdf` | Berner, R. A. (1989). Biogeochemical cycles of carbon and sulfur and their effect on atmospheric oxygen over Phanerozoic time. *Global Planet. Change* 1, 97–122, [doi:10.1016/0921-8181(89)90018-0](https://doi.org/10.1016/0921-8181(89)90018-0). The held copy is the simultaneous printing in *Palaeogeogr. Palaeoclimatol. Palaeoecol.* 75, 97–122. | `10697ae9952f003688922e5e0ad990fb9cd8fa6dd14ff79ab4b9d29581201e40` |
| `volk1989a.pdf` | Volk, T. (1989). Rise of angiosperms as a factor in long-term climatic cooling. *Geology* 17, 107–110. [doi:10.1130/0091-7613(1989)017<0107:ROAAAF>2.3.CO;2](https://doi.org/10.1130/0091-7613(1989)017%3C0107:ROAAAF%3E2.3.CO;2) | `ad7c157ab3885c3d070cd07d37bac7979b107f11ea79c1f53ef49fe7be35434e` |
| `volk1989b.pdf` | Volk, T. (1989). *Nature* 337, 637–640. [doi:10.1038/337637a0](https://doi.org/10.1038/337637a0) | `fd6fbac7d1ae546ced9a808721d1dfb0dc86474c890a61ac07270725ea0cb62a` |
| `ronov1994.pdf` | Ronov, A. B. (1994). *Am. J. Sci.* 294, 777–801. [doi:10.2475/ajs.294.7.777](https://doi.org/10.2475/ajs.294.7.777). This is a later plausibility check on land area, not a GEOCARB input. | `092ca117d7295217ce74508683b3fd30246141f6574ff9910aa1c4e7af1495cf` |
| `berner1994_geocarb2.pdf` | Berner, R. A. (1994). GEOCARB II. *Am. J. Sci.* 294, 56–91. [doi:10.2475/ajs.294.1.56](https://doi.org/10.2475/ajs.294.1.56). This is the next paper in the lineage. | `d2dffe8d601c5e4d31c7297ddf1fd72d8630ecdbcf5b1741a5d88310efe2cc28` |

Ronov (1976), *Geochemistry International* 13(4), 172–195, has no DOI and has
no open copy. It supplies Berner's time scale, which Berner & Canfield (1989),
Table 1, reproduces in full, and his pre-140 Ma land areas. This build takes
those areas from Berner's Fig. 3, as Berner plotted them.

### Code

[`src/terra_prisca/carbon_cycle/geocarb1991.py`](../../src/terra_prisca/carbon_cycle/geocarb1991.py)
holds the model, Tables 1 and 3, the Table 2 laws, the closed-form f_B, the
shooting solver and the controls. The tests are in
[`tests/test_geocarb1991.py`](../../tests/test_geocarb1991.py). Regenerate the
table-only outputs with:

```
uv run python -m terra_prisca.carbon_cycle.geocarb1991
```

### The model as published

The model is two rock reservoirs, carbonate carbon C and organic carbon G,
each with its δ¹³C. It is stepped forward from 570 Ma in 1-Myr steps,
following eqs (1)–(10) on p. 343. At each age:
1. Weathering and degassing are set by dimensionless factors: land area f_A,
   runoff f_D, relief f_R = 1 + log₁₀ f_A, plants f_E, degassing f_G and
   carbonate degassing f_C.
2. Mass balance (1) and isotope balance (2) give carbonate and organic
   burial.
3. Eq. (11) is solved for the weathering feedback f_B(CO₂). The step after
   eq. (10) on p. 344 says this is done before the rocks advance.
4. Table 2 converts f_B into RCO₂, CO₂ relative to today.

Substituting (1)–(6) into (11) makes f_B linear, with closed form

  f_B = [(1−u)M + (1−v)H] / (S + uA),

where:
- A = f_A f_D f_E k_wc C;
- S = f_A f_D f_R f_E F_ws(0);
- M = f_G f_C k_mc C;
- H = F_wg + F_mg;
- u = (δ_o − δ_c)/α_c;
- v = (δ_o − δ_g)/α_c.

Iterating Berner's procedure converges to the same value; the tests check
this. Eqs (7)–(10) conserve C + G = 6250 × 10¹⁸ mol and
Cδ_c + Gδ_g = −21875 × 10¹⁸ mol ‰, and forward Euler keeps both exactly.

### Readings

Declared on thread 199 before any scoring: message 3904, with R2 corrected in 3907 and the
rules for starts, admissibility and digitisation added in 3924. The defaults in `Readings`
are the primary readings, and `Readings` rejects any label or combination it does not define.

| ID | Choice the source leaves open | Primary | Alternatives |
|---|---|---|---|
| R1 | α_c over 140–0 Ma (Arthur's data were never published) | 25.0‰ continued | 21.8; 30.0; linear 25.0→21.8, whose endpoint is anchored on Table 3's 0 Ma row, so that row is left out of its score; fitted history (R1e, not run in this tranche) |
| R2 | 570 Ma starting state (unprinted) | shooting: C(570) and δ_c(570) chosen so the run ends on Table 1's present C and δ_c. P. 344 says initial values "are adjusted in order to retrieve correct present values" | identity start: Table 1's present values at 570 Ma, as in Berner 1987, p. 186. Berner 1990 prints δ_c(570) = 1.5 and δ_g(570) = −23.5; with both invariants and an exact return to Table 1 those force C(570) = 5000. Whether that start returns to Table 1 depends on the forcing history |
| R3 | Interpolating between f_B laws | mix the laws at fixed RCO₂ | blend the inverted RCO₂ values |
| R4 | f_C after 150 Ma | eq. (14) | Table 2(b) as printed |
| R5 | Pre-plant f_E | 0.15 (Table 2, Fig. 8) | 0.16 (pp. 348, 357) |
| R6 | Lower bound on f_C in the Fig. 19 discussion | 0.5 | 0.05 as printed on p. 371 |
| R7 | Time stepping | forward Euler, 1 Myr, forcings at the start of each step | forcings at the step midpoint (converged solver only); 0.1-Myr steps |
| R8 | Forcings that are printed only as figures | piecewise linear between digitised markers | ±1 px jitter; a second independent trace |
| R9 | Solving for f_B | converged, i.e. the closed form | one lagged pass; two passes; either from a first seed of 1 instead of the exact root (p. 351) |

**Starts and admissibility.** Every run starts from an explicit state and every
result row names it. The *standard* start is shot once, under the primary
readings, and inherited by each ordinary perturbation; a *re-shot* start is
solved under that row's own readings and is a separate experiment; the
*identity* start is Table 1. A trajectory is admissible when C, G and f_B stay
positive, both burial fluxes stay non-negative and RCO₂ can be inverted at
every node. Inadmissible trajectories are reported as failed rows with the
affected ages, never scored on their finite part. The Table 1 control
(`table1_control`) freezes all four rock values at Table 1 and takes no start.

### Results that need no digitised forcing

From [`fidelity/table3_rco2.csv`](fidelity/table3_rco2.csv) and
[`fidelity/present_day_closure.csv`](fidelity/present_day_closure.csv):

- **Present-day closure.** With Table 1's present rocks, unit geographic
  factors and δ_o(0) = +1‰:
  - α_c = 22.5‰ balances the printed burial fluxes in eq. (2), at f_B = 0.992;
    the coupled F_ws there is 6.648, against the printed 6.7.
  - The primary reading (25‰, literal eq. 14, so f_C(0) = 0.99722) gives
    f_B(0) = 1.067 and RCO₂(0) = 1.170. With f_C(0) = 1 it gives 1.070.
  - Table 3 prints 0.97 at 0 Ma. Under eq. (14) that needs α_c = 21.96‰
    (21.82–22.10‰ for any value that rounds to 0.97), at the bottom of
    Arthur's 21.8–30.0‰ range; 21.8‰ itself gives 0.964.
  - Converted through the angiosperm law, the printed 0.97 is RCO₂ = 0.931
    today, not 1.
- **Table 3 against Table 2.** Before 350 Ma the law is linear, so RCO₂ equals
  Table 3. Over 300–130 Ma, RCO₂ = f_B². At 160 Ma that gives 5.06, against
  4.64 on the digitised Fig. 20 (GC-R8; score 2 below).
- **The two transition readings differ most at 340 Ma**, by 1.41 (3.93
  against 5.34), then at 110 Ma (1.13) and 120 Ma (0.92). At 120 and 110 Ma,
  mixing the laws at fixed RCO₂ gives 5.31 and 5.17 and blending the inverses
  gives 6.24 and 6.30. Fig. 20's young maximum, about 6 near 110 Ma, sits
  nearer the second reading: a lead to test on the digitised markers.
- **The Cretaceous "above 100" result for the BLAG law alone** cannot come
  from the printed grid. Table 3's largest Cretaceous f_B, 2.20, inverts to
  36.0 under the simplified law and 47.7 under the logarithmic one (GC-R17).

### Digitised inputs

[`digitise.py`](../../src/terra_prisca/carbon_cycle/digitise.py) traces Figs 2,
3, 4 and 20 and Berner (1990) Fig. 5 from the native scans, which stay in
`local/`. It writes the marker tables in [`digitised/`](digitised/), and
Codex's blind trace of the same figures sits beside them as `codex_*.csv`
(reading R8c).

- **Markers.** Open circles are found by ring templates and f_A's stars by a
  filled-core test. One marker per 10-Myr node is chosen by a Viterbi chain
  that trades template score against vertical jumps. Six picks were re-made
  after the overlay check, where the detector had taken the line junction
  beside a V-shaped minimum. One hidden marker, f_A at 240 Ma, takes the
  centre of the f_D circle that covers it.
- **Axes.** Each axis is fitted to every detected tick. The iso-value
  direction comes from the dashed line each figure draws at exactly 1.0,
  because the frame lines bend by up to 11 px near their corners. Figs 20
  and 1990-5 have no time ticks, so their frame corners carry −600 and 0.
- **Second trace.** Against Codex's blind trace, my first frozen trace
  (dd95518) differed by +0.055 ± 0.029‰ on Fig. 2, and ten nodes were off by
  more than 4 px. That comparison prompted the tilt check against the y = 1
  line and the six re-picks, whose starting coordinates came from Codex's
  picks, so R8c is not independent at those six nodes. After that revision,
  the difference has a standard deviation of 0.002–0.003 on Fig. 3, 0.0015 on
  Fig. 4 and 0.017 on Fig. 20. On Fig. 2 it is 0.014‰ about an offset of
  +0.027‰ that grows to +0.05‰ at the young end. My trace gives δ_o(0) =
  1.019‰ and Codex's 1.069‰, against the 1.0‰ of p. 365.
- **Anchors.** The traced f_A(570) is 0.997, against the 1 assumed on p. 347.
  The present-day ratios trace within 0.005 of 1 and are pinned there in the
  primary reading.
- **The time grid.** The markers form a regular comb. On my axes they sit on
  average 1.2–2.2 Myr younger than the 10-Myr nodes (standard deviation about
  1 Myr), and only 5–24% lie within ±1 px of a node; Codex's axes put the
  offset at 0 to −2 Myr, so its size depends on the calibration. The declared
  grid test fails either way. The primary forcings use the traced ages, and node ages are a
  post-hoc alternative (R8e).
- **Fig. 20 is Berner (1990) Fig. 5.** The two traces agree to 0.4 ± 0.8%
  over 54 nodes, which is within digitisation error.

### Score 2: Table 3 against Fig. 20, no model

| Conversion | No shift | Table 10 Myr younger | Table 10 Myr older |
|---|---|---|---|
| Laws mixed at fixed RCO₂ (R3a) | 0.096 | 0.291 | 0.196 |
| Inverses blended (R3b) | 0.071 | 0.267 | 0.226 |

The values are RMS log ratios over 10–560 Ma. Before 350 Ma, where the law
is linear, the table and the figure agree within 0.3–0.7%. Over 250–130 Ma,
Table 3 converted runs 8–12% above Fig. 20. At 300 Ma the figure shows 0.93,
above the 0.90 that either law allows for f_B = 0.90. Table 3 and the 1990
curve need not come from different runs. Over 300–130 Ma, Fig. 20's RCO₂ is
a single-valued function of Table 3's f_B, but not the printed root law:
RCO₂/f_B² falls from 1.14 at f_B = 0.90 to about 0.90 when f_B is above 1.3.
That points to a difference in conversion, which cannot explain the model's
f_B gap below.

### Scores 1 and 3: the model on the digitised forcings

All runs are in [`fidelity/scores.csv`](fidelity/scores.csv), produced by
[`geocarb1991_fidelity.py`](../../src/terra_prisca/carbon_cycle/geocarb1991_fidelity.py).
Score 1 is the RMS log ratio of model f_B to Table 3 at its 58 ages. Score 3
compares model RCO₂ with the 58 markers of Fig. 20.

| Run | Start | Score 1 | ≥ 350 Ma | < 350 Ma | Score 3 |
|---|---|---|---|---|---|
| Primary readings | standard shot | 0.382 | 0.509 | 0.266 | 0.552 |
| Identity start (R2b) | Table 1 at 570 Ma | 0.187 | 0.195 | 0.181 | 0.346 |
| Rocks frozen at Table 1 (control) | — | 0.159 | 0.102 | 0.187 | 0.343 |
| α_c 30‰ (R1c) | re-shot | 0.228 | 0.303 | 0.160 | 0.319 |
| α_c 21.8‰ or the ramp (R1b, R1d) | re-shot | failed: G < 0 | | | |
| Trace variants (R8b–e) | re-shot | 0.372–0.391 | | | 0.539–0.564 |
| Finite passes (R9b, R9c) | standard | 0.381–0.382 | | | 0.550–0.553 |
| Forcing ratio, best scale (comparator) | — | 0.331 | | | |
| Constant f_B at the Table 3 mean (null) | — | 1.141 | | | |

- **The exact shot is implausible.** The search finds a single root, and
  landing exactly on Table 1 then needs C(570) = 6061, G(570) = 189 and
  δ_g(570) = −81‰, an isotopically absurd organic reservoir. The run passes
  the declared admissibility tests but scores worse than the forcing-ratio
  comparator. Three pieces of evidence favour a start near present-day rocks:
  Berner (1990) prints the present-day isotopes as the 570 Ma values; p. 351
  says the end values were "close to" present-day ones; and the identity
  start ends with C 2.2% low, δ_c = 1.80‰ and δ_g = −22.61‰. Score rank
  cannot decide between the starts while the gap below is unexplained, since
  the frozen-rock control beats both. The identity start also misses Table 3's
  first row: with Table 1 rocks at 570 Ma the model gives f_B = 5.06 (5.04–5.08
  across the trace variants), against 5.28. Shifting the comparison by ±10 Myr
  worsens score 1 for both starts.
- **Digitisation and the solver are not the issue.** The trace variants move
  score 1 by ±0.01. Berner's single iteration (R9b) leaves Eq. 11 residuals
  of up to 0.21 × 10¹⁸ mol/Myr, yet it leaves the score unchanged, which
  bears out "repeated iteration was found to be unnecessary" (p. 344).
- **Open: a systematic gap after 350 Ma.** Even with the rocks frozen, the
  model sits 2–15% below Table 3 before 350 Ma and 15–24% below after it, and
  the gap opens as f_E ramps up from 340 Ma. Neither the start, the traces
  nor any declared reading accounts for it. The next tranche tests candidate
  causes (the f_E and f_C prescriptions, the runoff dependence, and inputs
  that differ from those printed) with labelled inverse diagnostics.

Not yet done: the check of Fig. 20's period dividers against Ronov's ages (a
first detection was inconclusive), the upstream checks on the forcing figures
(Barron Fig. 14, Tardy Table 7, Ronov 1994), R6 and R1e.
