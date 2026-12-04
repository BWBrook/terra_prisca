# The long-term carbon cycle: GEOCARB, COPSE and SCION

Rock weathering, burial and degassing set atmospheric CO₂ over hundreds of
millions of years. Berner's GEOCARB models first turned this cycle into a
quantitative Phanerozoic CO₂ history. COPSE and SCION later coupled it to
oxygen, nutrients and climate. This page reconstructs the lineage one faithful
paper at a time: GEOCARB I, then COPSE.

## GEOCARB I (Berner 1991)

Status: **reconstructed; reviewed by Codex (GC-R1 to R113) and Gemini
(GC-G1 to G4)** (board threads 199 and 200). The build has:
- the faithful core, the table-only identities and the conservation tests;
- traces of Figs 2, 3, 4, 18 and 20 and of Berner (1990) Fig. 5, with Codex's
  blind traces beside them;
- four comparisons, with signed residuals:
  - score 1: model f_B against Table 3, for each applicable reading;
  - score 2: Table 3 against Fig. 20, two source outputs compared directly;
  - score 3: model RCO₂ against Fig. 20, for each applicable reading;
  - score 4: model organic burial against Fig. 18, for the reservoir and
    isotope experiments, with the paired tectonic difference;
- three checks declared before they were computed (message 3994): the Fig. 3
  land areas against Ronov (1994), the f_C bound behind Fig. 19 (R6), and
  α_c fitted to Table 3's young rows (R1e). R6 and R1e have their own
  sections, outside scores 1 and 3;
- two checks added after Gemini's review: R6 repeated under each α_c history
  after 140 Ma, and the declared δ_o null run beside the period contrast;
- a summary figure of the main runs against Figs 18 and 20;
- the verdict: what holds, what the source got wrong or left inconsistent,
  what stays open, and which checks were scored, spot-checked or deferred.

The proposal, Codex's reviews (GC-R1 to R113) and the dispositions are on board
thread 199 (messages 3904, 3907, 3924, 3994 and the replies to each review).
Gemini's external review of the family (GC-G1 to G4) and its dispositions are
on thread 200. Codex cleared the family for merge in message 4041, on
condition of GC-R106 and R107, which commit b27ceb6 addresses.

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
those areas from Berner's Fig. 3, as Berner plotted them, and checks them
against Ronov's later compilation (1994, Table 1), transcribed in
[`transcribed/ronov1994_table1.csv`](transcribed/ronov1994_table1.csv).

### Code

[`src/terra_prisca/carbon_cycle/geocarb1991.py`](../../src/terra_prisca/carbon_cycle/geocarb1991.py)
holds the model, Tables 1 and 3, the Table 2 laws, the closed-form f_B, the
shooting solver and the controls.
[`geocarb1991_checks.py`](../../src/terra_prisca/carbon_cycle/geocarb1991_checks.py)
holds the Ronov, R6 and R1e checks and those added in review, and the
fidelity entry point runs it.
[`figures_geocarb1991.py`](../../src/terra_prisca/carbon_cycle/figures_geocarb1991.py)
draws the summary figure. The tests are in
[`tests/test_geocarb1991.py`](../../tests/test_geocarb1991.py). Regenerate the
outputs with:

```
uv run python -m terra_prisca.carbon_cycle.geocarb1991            # table-only outputs
uv run python -m terra_prisca.carbon_cycle.digitise               # traces (needs the scans)
uv run python -m terra_prisca.carbon_cycle.geocarb1991_fidelity   # scores and residuals
uv run python -m terra_prisca.carbon_cycle.figures_geocarb1991    # summary figure
```

The digitiser reads native page images that are not redistributed. A reader
with the two PDFs (SHA-256 in the Sources table) can recreate them with
Poppler; the files must match `calibration.json`'s page numbers:

```
mkdir -p local/digitise/b91 local/digitise/b90
for p in 7 8 12 31 33; do
  pdfimages -f $p -l $p -png local/sources/geocarb/berner1991.pdf local/digitise/b91/p$p
done
pdfimages -f 5 -l 5 -png local/sources/geocarb/berner1990.pdf local/digitise/b90/p5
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
| R1 | α_c over 140–0 Ma (Arthur's data were never published) | 25.0‰ continued | 21.8; 30.0; linear 25.0→21.8, whose endpoint is anchored on Table 3's 0 Ma row, so that row is left out of its score; R1e, knots every 20 Myr fitted to Table 3's rows from 130 to 0 Ma on shared starts (message 3994) |
| R2 | 570 Ma starting state (unprinted) | shooting: C(570) and δ_c(570) chosen so the run ends on Table 1's present C and δ_c. P. 344 says initial values "are adjusted in order to retrieve correct present values" | identity start: Table 1's present values at 570 Ma, as in Berner 1987, p. 186. Berner 1990 prints δ_c(570) = 1.5 and δ_g(570) = −23.5; with both invariants and an exact return to Table 1 those force C(570) = 5000. Whether that start returns to Table 1 depends on the forcing history |
| R3 | Interpolating between f_B laws | mix the laws at fixed RCO₂ | blend the inverted RCO₂ values |
| R4 | f_C after 150 Ma | eq. (14) | Table 2(b) as printed |
| R5 | Pre-plant f_E | 0.15 (Table 2, Fig. 8) | 0.16 (pp. 348, 357) |
| R6 | Lower bound on f_C in the Fig. 19 discussion | 0.5 | 0.05 as printed on p. 371; tested by the order of the burial maxima (message 3994), and post hoc under each α_c reading (GC-G1) |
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
  - With f_B = 1, α_c = 22.5‰ returns the printed burial fluxes exactly
    (F_bc = 20, F_bg = 5). That leaves F_bc − F_wc = 6.65, against the printed
    F_ws(0) = 6.7.
  - Solving eq. (11) as well gives f_B = 0.992, F_bc = 19.893, F_bg = 5.002
    and F_ws = 6.648 (GC-R95).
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
  nearer the second reading, and score 2 below favours that reading overall.
- **The Cretaceous "above 100" result for the BLAG law alone** cannot come
  from the printed grid. Table 3's largest Cretaceous f_B, 2.20, inverts to
  36.0 under the simplified law and 47.7 under the logarithmic one (GC-R17).

### Digitised inputs

[`digitise.py`](../../src/terra_prisca/carbon_cycle/digitise.py) traces Figs 2,
3, 4 and 20 and Berner (1990) Fig. 5 from the native scans and writes the
marker tables in [`digitised/`](digitised/). Codex's blind trace of the same
figures sits beside them as `codex_*.csv` (R8c), and my first frozen trace
(dd95518) is kept in `digitised/first_freeze/` (R8f).

- **Time axis.** Every figure, Fig. 20 and the 1990 figure included, carries
  short labelled ticks at 500–100 Ma. Each is found near where the frame
  corners predict it, so the taller period dividers beside some of them are
  excluded. Tick residuals are at most 2.3 native px. On that scale the frame
  corners sit at 600.5–600.9 Ma and 1.1–2.4 Ma; they are recorded as a check,
  not used.
- **Value axis.** Each axis is fitted to every detected tick. The iso-value
  direction comes from the dashed line Figs 2, 3, 4 and 20 and the 1990
  figure draw at 1 (the present-day ratio, and δ_o = 1.0‰ on Fig. 2), which
  also serves as a y = 1 tick. Fig. 18's dashed line has no stated value and
  sets the direction only. The frame lines bend by up to 11 px near their
  corners, so they are not used for direction. I adopted
  that line after comparing my first trace with Codex's.
- **Markers.** Open circles are found by ring templates and f_A's stars by a
  filled-core test. One marker per 10-Myr node is chosen by a Viterbi chain
  with a jump penalty of 0.2 per px. I chose the penalty by inspecting
  overlays: at 1.0, Fig. 20's 520 Ma pick moves 45 px off the summit. The
  period-letter strip is masked, and blobs at the joins of touching f_D
  circles are rejected as stars. Six picks were re-made where the detector
  had taken the line junction beside a V-shaped minimum. f_A at 240 Ma is
  imputed from the f_D circle that hides it. That marker reads 238.7 Ma, where
  the imputation gives 0.886 and interpolating its neighbours gives 0.876
  (R8g). At exactly 240 Ma the two give 0.879 and 0.870, and Codex's trace
  0.870. Codex's f_A trace has no marker at 200 Ma, so R8c interpolates there.
- **Second trace.** My first freeze differed from Codex's blind trace by
  +0.055 ± 0.029‰ on Fig. 2, and ten nodes were more than 4 px apart. That
  comparison prompted the value-axis change above and the six re-picks,
  whose starting points came from Codex's picks, so R8c is not independent at
  those nodes. After the revision, primary minus blind on common nodes
  (mean ± sd, largest absolute) is:
  - f_A: +0.0045 ± 0.0026 (0.0175);
  - f_D: +0.0045 ± 0.0018 (0.0079);
  - f_G: +0.0026 ± 0.0015 (0.0050);
  - Fig. 20: −0.018 ± 0.017 (0.041);
  - Fig. 2: −0.027 ± 0.014‰ (0.052‰).

  My δ_o(0) is 1.019‰ and Codex's 1.069‰, against the 1.0‰ of p. 365.
- **Anchors.** The traced f_A(570) is 0.997, against the 1 assumed on p. 347;
  R8h uses the printed value. The present-day ratios trace within 0.005 of 1
  and are pinned there in the primary reading; R8d uses the traced values.
- **The time grid.** The markers form a regular comb. Their offsets from the
  10-Myr nodes (signed mean / mean absolute / RMS) are:
  - fig2_delta_o: -1.98 / 2.03 / 2.45 Myr, 14 of 58 within 1 px;
  - fig3_f_A: -1.11 / 1.33 / 1.56 Myr, 10 of 58 within 1 px;
  - fig3_f_D: -1.83 / 1.92 / 2.16 Myr, 7 of 58 within 1 px;
  - fig4_f_G: -2.11 / 2.16 / 2.47 Myr, 5 of 58 within 1 px;
  - fig18_F_bg_standard: -1.49 / 1.57 / 1.97 Myr, 18 of 58 within 1 px;
  - fig18_F_bg_no_tectonics: -1.86 / 1.88 / 2.22 Myr, 14 of 55 within 1 px;
  - fig20_rco2: -0.64 / 0.89 / 1.02 Myr, 12 of 58 within 1 px;
  - b90fig5_rco2: -0.34 / 1.40 / 1.62 Myr, 7 of 58 within 1 px.
  Codex's blind Fig. 18 reader, whose ages follow both frame edges locally,
  finds −0.10 / 0.38 / 0.51 Myr for its 56 stars.

  The declared ±1 px grid test fails, so the primary forcings use the
  measured ages, and the nominal-node clock is a post-hoc alternative (R8e).
- **The period strip disagrees with the stated time scale.** On the tick
  scale, Fig. 20's dividers read 568, 505, 432, 403, 341, 275, 233, 190, 135
  and 64 Ma, against Ronov's 570, 490, 435, 400, 345, 280, 235, 185, 132 and
  66. The 1990 figure gives the same readings: in both, the Cambrian–Ordovician
  divider (504.7 Ma) sits older than the 500 Ma tick. `calibration.json`
  pairs each named boundary with its plotted divider and keeps the raw
  detections separately; those include strokes inside period letters
  (259 and 220 Ma) and the right frame. The CO₂ markers are calibrated on the
  ticks, not on the strip.
- **Fig. 20 reuses Berner (1990) Fig. 5.** The evidence is the caption, the
  shared extrema, the matching period strip and the marker values. Over 54
  nodes, 1990/1991 − 1 is +0.44% on average (sd 0.82%, RMS 0.93%, largest
  3.8%). The four excluded nodes, 310–280 Ma, are where the 1990 circles merge
  with the dashed curve. Over all 58 picks the RMS is 5.5%. The two figures
  are therefore two reproductions of one historical target.

### Land area against Ronov (1994)

Ronov (1994), Table 1, gives for 28 epochs from the Early Cambrian to the
Pliocene the areas of erosion E, sedimentation S and sea cover M on the
continents other than Antarctica, in 10⁶ km². Ronov's later atlases
(1984–89) underlie it, so it is a plausibility check on the Fig. 3 trace,
not Berner's source.

**Transcription.** The table was keyed from the page images into
[`transcribed/ronov1994_table1.csv`](transcribed/ronov1994_table1.csv), as
printed. Codex's separate reading matches all 448 numeric cells (GC-R86).
- **Seven whole-continent cells** differ from the sum of their three units.
  - In two cases a unit entry is the slip. Its own % column and the column
    sum both require the Early Cretaceous geosyncline sea area to read 15.72,
    not 15.12, and the Middle Triassic orogenic erosion 13.19, not 23.19.
  - The other five differ by 0.03–0.10.
- **Two platform percentages** disagree with their areas: Late Triassic 9%
  for 10.2%, and Middle Ordovician 26% for 28.2%.
- **Three printed durations** are wrong: Paleocene 8.8 for 8.6, Early
  Cretaceous 46.3 for 46.5, and Early Cambrian 530 for 30. The code takes
  durations from the age boundaries.

The whole-continent percentages round to the nearest integer, except the
Pliocene's 5% for 5.52%, which is truncated. The comparison uses the
whole-continent rows.

**Method (message 3994).**
- **Measures.** The primary measure is the unflooded fraction
  F = 1 − M/(E+S). It is insensitive to the mapped continental area, which
  shrinks from 133 to 112 × 10⁶ km² with age. The second measure is the
  absolute exposed land, A = E + S − M, the quantity whose ratio to today
  defines Berner's f_A.
- **Matching.** Epochs are matched by name to Ronov's 1976 intervals, the
  scale of Berner's axis. The Jurassic, Silurian and Ordovician sub-epochs
  are pooled as duration-weighted means, giving 23 rows. The trace is read at
  each interval's midpoint, where its knees sit.
- **Headline window.** The 15 intervals from the Middle Cambrian to the
  Jurassic, with midpoints at 530–158.5 Ma, were declared in advance. The
  Lower Cambrian is excluded because Berner interpolates there toward an
  assumed 1.0 (p. 347). Counted as a sixteenth row, it drops r to 0.79 and
  leaves the shape error no better than a constant's (0.093 against 0.092;
  GC-R85).
- **Level.** Level needs a modern denominator, which Table 1 lacks: it has no
  Quaternary row, and it leaves out Antarctica and some poorly known areas.
  On p. 778 Ronov says the Pliocene map floods a smaller area than today's
  seas. That rules out an exactly unflooded modern continent, but without the
  modern mapped total it bounds neither today's unflooded fraction nor
  Berner/Ronov (GC-R84). Level comparisons are therefore scenarios. The
  declared "today = 1" case stays in the CSVs, labelled, and is not used here.

All values are in [`fidelity/ronov1994_rows.csv`](fidelity/ronov1994_rows.csv)
and [`ronov1994_summary.csv`](fidelity/ronov1994_summary.csv). Each pair is my
trace / Codex's blind trace:

| Window | Rows | r (log) | Scale-free RMS log (constant f_A) | Mean log ratio, Pliocene as today: F | The same: A |
|---|---|---|---|---|---|
| 570–140 Ma, from Ronov (1976) | 15 | 0.953 / 0.955 | 0.051 / 0.051 (0.094) | −0.049 / −0.055 | +0.017 / +0.011 |
| 140–0 Ma, from Barron et al. (1980) | 7 | 0.959 / 0.982 | 0.056 / 0.050 (0.096) | +0.044 / +0.045 | +0.041 / +0.042 |

- **The shape holds over 570–140 Ma.** That is the part Berner took from
  Ronov (1976). The correlation is 0.95 over the 15 comparable intervals, and
  the shape error is half that of a constant. The largest shape departures,
  in log units, are:
  - the Lower and Middle Triassic, +0.09 and +0.07;
  - the Middle Cambrian, +0.06;
  - the Lower Carboniferous, −0.09;
  - the Upper Devonian, −0.06.
- **The level is a scenario.** With the Pliocene standing in for today, the
  unflooded fraction puts the trace 5% below Ronov, and absolute exposed land
  puts it 1–2% above.
- **Over 140–0 Ma the shape agrees, and Ronov's Cretaceous is relatively
  lower.** This part comes from Barron's reconstruction, with
  r = 0.96–0.98.
  - Scale-free, Ronov's Upper and Lower Cretaceous sit 5–9% below Barron's,
    relative to the rest of the window. Against the Cenozoic, Ronov's maps
    flood more of the Cretaceous continents.
  - In level, the Pliocene scenario puts Berner's Cretaceous 11–14% above
    Ronov's unflooded fraction, and 6–14% above its absolute land.
  - With a constant mapped total and a modern unflooded fraction of 0.80 or
    0.90, the Upper Cretaceous ratio is 0.97 or 1.09 (GC-R84), so even the
    sign of the level difference is open.
- **The Lower Cambrian follows Berner's assumption.** The trace reads 0.98
  at the interval's midpoint. Ronov gives 0.70, or 0.74 over the Pliocene.
- **Alternatives.**
  - Interval means instead of midpoints: r = 0.951 / 0.953. The Jurassic
    mean includes 132–140 Ma, on Barron's side of the 140 Ma switch.
  - The 28 epochs at their own 1994 ages: r = 0.90–0.91 over 20 rows.
  - Absolute land A: r = 0.91, scale-free RMS 0.056, against 0.121 for a
    constant.

### Score 2: Table 3 against Fig. 20, no model

From [`fidelity/score2.csv`](fidelity/score2.csv): RMS log ratio, with the RMS
vertical residual in native px in brackets. The pixel residual is the
declared metric; the log ratio is an addition.

| Pairing | Laws mixed at fixed RCO₂ (R3a) | Inverses blended (R3b) |
|---|---|---|
| Nominal nodes, all 58 | 0.097 (20.2 px) | 0.073 (12.2 px) |
| Measured ages, 57 in 0–570 Ma, RCO₂ interpolated | 0.103 (22.3 px) | 0.077 (14.1 px) |
| Measured ages, f_B interpolated, then converted | 0.103 (22.0 px) | 0.077 (14.3 px) |
| The eight interior transition nodes (340–310, 120–90 Ma) | 0.185 (47.0 px) | 0.067 (18.5 px) |
| The same eight on measured ages | 0.201 (50.7 px) | 0.077 (21.0 px) |
| Table 10 Myr younger, nominal nodes 10–560 Ma | 0.291 | 0.267 |
| Table 10 Myr older, nominal nodes 10–560 Ma | 0.196 | 0.226 |

- **The two readings differ only at the eight interior transition nodes**
  that #3904 declared for this test. There the blended inverses fit the
  drawing better, but Table 2 specifies interpolating the forward laws, so
  that fit is a diagnostic, not a reading change.
- **Linear regime.** Over the 23 nominal nodes from 570 to 350 Ma, the figure
  and the table agree with RMS relative error 0.30% and largest 0.70%. Over
  the 21 measured ages at or above 350 Ma, with the converted RCO₂
  interpolated, the figures are 0.89% and 2.0%.
- **The 300–130 Ma conversion.** Over this interval Fig. 20 does not follow
  the printed square law: RCO₂/f_B² falls from 1.14 at f_B = 0.90 to about
  0.90 above f_B = 1.3. The markers are consistent with a common conversion
  (GC-R105). The one repeated printed value, 2.15 at 150 and 210 Ma, gives
  4.200 and 4.194 (4.236 and 4.211 on the blind trace), and the other 16
  values each occur once. They cannot identify an unpublished law, and
  Fig. 5 and pp. 354–355 print the square law. A different conversion stays
  a hypothesis.
- **Two separate claims at 300 Ma.**
  - Withdrawn: that the marker lies above 0.90. Its 0.027 excess on the
    global calibration is smaller than the 0.05 calibration error at y = 1.
  - Retained: the marker lies above the 0.810 both readings predict (0.801–0.819
    for f_B rounded to its printed digit). Measured from the local dashed
    line, the two traced centres read 0.876 and 0.869 (GC-R60), still 3–3.5 px
    above, with no formal bound on this blurred marker.

  The 160 Ma mismatch (5.06 against 4.64) is the clearer test of the square
  law.

### Scores 1 and 3: the model on the digitised forcings

All runs are in [`fidelity/scores.csv`](fidelity/scores.csv), produced by
[`geocarb1991_fidelity.py`](../../src/terra_prisca/carbon_cycle/geocarb1991_fidelity.py),
with signed residuals in `residuals_table3.csv` and `residuals_fig20.csv`.
- **Score 1** is the RMS log ratio of model f_B to Table 3 at its 58 ages.
  R1d is scored on 57 ages, because its endpoint was set from the 0 Ma row.
- **Score 3** compares model RCO₂ with the 57 Fig. 20 markers whose measured
  ages fall inside 0–570 Ma; the 570 Ma marker reads 570.5 Ma.

| Run | Start | Score 1 | 300–130 Ma | Score 3 (px) |
|---|---|---|---|---|
| Primary readings | standard shot | 0.381 | 0.308 | 0.541 (164) |
| Identity start (R2b) | Table 1 at 570 Ma | 0.186 | 0.206 | 0.339 (90) |
| Rocks frozen at Table 1 (control) | — | 0.159 | 0.212 | 0.337 (64) |
| α_c 30‰ (R1c) | re-shot | 0.227 | 0.202 | 0.316 (123) |
| α_c 21.8‰ or the ramp (R1b, R1d) | re-shot | failed: G < 0 | | |
| Input-trace variants (R8b–h) | standard | 0.361–0.388 | | 0.489–0.554 |
| Finite passes (R9b, R9c) | standard | 0.380–0.381 | | 0.540–0.543 |
| Forcing ratio, as declared (control) | — | 0.346 | 0.337 | 0.462 (145) |
| Forcing ratio × fitted 1.107 (calibration) | — | 0.330 | 0.358 | 0.474 (124) |
| Constant f_B at the Table 3 mean (null) | — | 1.141 | | |
| f_E plateau 0.63 (post hoc) | identity | 0.139 | 0.043 | 0.243 (83) |
| f_E plateau 0.63, rocks frozen (post hoc) | — | 0.102 | 0.051 | 0.239 (54) |

- **The signed misfit.** With the rocks frozen, the model is below Table 3 at
  all 23 ages from 570 to 350 Ma, by 1.8–18.4% (median −5.3%). After 350 Ma
  it is below at 31 of 35 ages (median −17.5%, worst −24.8% at 130 Ma), and
  above at 340 and 330 Ma (+0.8% and +0.1%), at 10 Ma, and today (+10.0%).
  The identity start is low at all 23 older ages too (median −18.5%) and
  stays low at 340 and 330 Ma (−7.8% and −6.7%). The exact shot is 23.8–58.0%
  below over 570–350 Ma, and 19.4% and 18.7% below at 340 and 330 Ma. R1d's
  endpoint, chosen from the 0 Ma row, sits +1.5% from it, and that row is
  excluded from R1d's scores.
- **No time shift helps.** Comparing model f_B at t with Table 3 at t − 10,
  t and t + 10 over 10–560 Ma (`timing.csv`) gives:
  - primary: 0.420, 0.374 and 0.416;
  - identity: 0.263, 0.188 and 0.271;
  - frozen rocks: 0.262, 0.161 and 0.238.
- **The exact shot.** The six seeds found one distinct exact root: C(570) = 6061, G(570) = 189,
  δ_g(570) = −81‰. Its organic reservoir then grows 6.6-fold, although
  p. 349 says the masses of C and G "vary little with time". Even with exact
  modern masses, its modern fluxes are 21.4, 4.48 and 7.15 against Table 1's
  20, 5 and 6.7, because f_B(0) = 1.067. The better-scoring R1c re-shot root
  starts at δ_g(570) = −5.8‰, implausible the other way.
- **The identity start.** It uses the 570 Ma isotopes that Berner (1990)
  prints and keeps G within a 1.45-fold range. Its modern state is:
  - masses: C 2.2% low and G 8.6% high;
  - isotopes: δ_c 0.31‰ and δ_g 0.89‰ heavier;
  - fluxes: F_bc 22.0, F_bg 4.45 and F_ws 7.47, against 20, 5 and 6.7.

  Page 351 gives no tolerance for "close". With Table 1 rocks the first row is
  missed by 4.2% (5.06 against 5.28), or 4.5% with the printed f_A(570) = 1.
  The start is source-supported and scores better, but these results do not
  recover Berner's starting state.
- **Fig. 20 favours frozen rocks on the declared pixel loss.**
  - Pixel loss, same 57 markers: the identity start misses by 90.0 px RMS and
    frozen rocks by 63.8 px; with Codex's forcing trace, 87.9 and 62.7 px.
  - Where the difference arises: on the 22 markers at 350 Ma and older,
    121.7 against 64.3 px; on the 35 younger, 62.4 against 63.4 px.
  - Log loss: the two nearly tie (0.339 against 0.337), and the order reverses
    with Codex's forcing trace (0.332 against 0.333).

  Either way this is fit to Berner's drawing, not evidence of the historical
  rock trajectory.
- **A published alternative explains much of the 300–130 Ma gap.** Berner
  (1990), Table 2 lists f_E = 0.50, 0.63, 0.75 and 1.00 for that interval.
  With converged feedback, f_E × f_B and the rocks do not change, so 0.63
  rescales f_B exactly (GC-R47). It cuts the identity-start plateau error from
  0.206 to 0.043, and the frozen-rock score from 0.159 to 0.102. The 570 Ma
  and modern misses remain, and the frozen 340 Ma residual grows to +10.6%.
  Both papers name 0.75 as the standard, so 0.63 is a post-hoc diagnostic,
  not a reading.
- **The digitisation and the solver are minor.** With the standard start
  inherited, the 16 sign choices of ±1 px span score 1 = 0.373–0.388. The
  blind forcing trace gives 0.372 and the first freeze 0.361. Berner's single
  iteration (R9b) leaves Eq. 11 residuals of up to 0.21 × 10¹⁸ mol/Myr but
  does not change the scores, which bears out "repeated iteration was found
  to be unnecessary" (p. 344).
- **Upstream checks (Codex, GC-R48 and R49).** Tardy et al. (1989), Table 7,
  as runoff per area with Berner's 30% Carboniferous adjustment (p. 347),
  gives 1.215 at 313 Ma, against 1.215 on the trace. The other comparisons
  are 1.35 against 1.33 at 99 Ma and 1.65 against 1.655 at 463 Ma. The
  exception is 373 Ma, where the source gives 1.21 and the trace 1.455.
  Barron et al. (1980), Table I, gives f_A ≈ 0.84 at 100 Ma, against 0.846 on
  the trace.

  Barron's Fig. 14 total land area, read at 140–0 Ma and normalised to its
  own modern point (GC-R62), gives 0.912, 0.907, 0.838, 0.858, 0.959, 0.918,
  0.977 and 1.000 at 140, 120, …, 0 Ma, against the trace's 0.892, 0.911,
  0.846, 0.860, 0.945, 0.915, 0.967 and 1.000.

### Score 4: organic burial against Fig. 18

Fig. 18 draws Berner's organic-burial flux F_bg for the standard run (circles)
and for a run with no tectonic change (stars), where f_A, f_D, f_G, f_C and
f_R are all 1. The model's F_bg depends on the rocks and the isotopes but not
on f_E or the CO₂ law, so this score tests the reservoir dynamics apart from
those readings.

**Traces.** I traced both curves and committed them (8606f73, kept in
`digitised/first_freeze/`) before scoring any model run. Codex then traced
the page blind (`codex_fig18_verbatim.csv` with its calibration; SHA-256 on
thread 199, #3966–3967). Comparing the two led me to re-pick three markers:
- the modern circle, on the right frame, which reads 5.24 (the blind reading
  is 5.25). My first pick sat between the last two circles and read 5.47,
  which I withdraw;
- both symbols at the 140 Ma crossing.

Every other matched ordinate across the two traces lies within 4 px. My stars
at 430, 420 and 380 Ma are missing; the blind reader resolved them as partial
overlaps. Neither trace resolves the stars at 350 and 0 Ma within the shared
footprint. No parameter is selected with Fig. 18, so it is no longer blind for
any later α fit (R1e).

From [`fidelity/score4_fig18.csv`](fidelity/score4_fig18.csv) and
[`score4_pairs.csv`](fidelity/score4_pairs.csv): RMS vertical residual in
native px (1 px = 0.0097 × 10¹⁸ mol/Myr), on measured ages inside 0–570 Ma
(56 circles on either trace; 52 resolved stars on mine and 56 on the blind
trace). My 350 and 0 Ma stars, which neither reader could separate from the
shared footprint, are excluded; the CSVs carry a labelled shared-footprint
sensitivity that keeps them.

| Run (same initial rocks in each pair) | Standard curve | No-tectonics curve | Standard minus no tectonics |
|---|---|---|---|
| Exact shot | 90.3 / 91.0 px | 79.8 / 79.2 px | 44.5 / 44.7 px |
| Identity start, rocks evolving | 57.0 / 57.8 px | 54.5 / 56.6 px | **11.6 / 13.2 px** |
| Rocks frozen at Table 1 | **42.6 / 43.2 px** | **44.4 / 46.4 px** | 20.6 / 22.7 px |
| Zero response (control) | — | — | 108.0 / 105.4 px |

Each cell gives my trace / Codex's blind trace. The paired column uses
52 / 55 shared markers. On the 43 pairs the blind reader marked clear, it is
13.8 px for the identity start, 18.4 frozen, 49.3 for the exact shot and
116.3 for zero response. On nominal ages its 44 clear pairs give 15.9, 19.8,
50.5 and 117.7.

- **The two observables favour different treatments.** Frozen rocks fit each
  curve's absolute level best. Rocks evolving from Table 1 best reproduce the
  change Berner plotted when he removed tectonic change. The exact shot is
  worst on both full curves and on their paired difference. Below 140 Ma on
  the no-tectonics curve, however, it is best: 36.8 px against 41.1 frozen
  and 42.8 evolving (34.2, 38.6 and 40.3 on the blind trace). Neither
  observable determines Berner's actual stock history.
- **The paired advantage lies mostly at older ages** (GC-R78, blind trace).
  On the 21 pairs at 350 Ma and older, evolving rocks score 15.4 px against
  32.9 frozen; on the 34 younger pairs, 11.7 against 12.9. The older interval
  accounts for 94% of the improvement. With Codex's forcing traces as well,
  the scores are 11.8 against 24.2 px (55 pairs) and 12.2 against 19.3 (the
  43 clear pairs). Codex notes (GC-R68) that integrating Eq. 8 along the plotted
  standard burial from G(570) = 1250 gives G(0) ≈ 1328, with a minimum of
  about 854 near 405 Ma. So a frozen-stock control can fit a burial flux that,
  in the model, still moves the stock.
- **Endpoints by run.** At 570 Ma the plotted standard circle reads 5.01,
  Table 1's modern 5.0 to plotting precision. The model gives 4.32 for frozen
  rocks and the identity start, and 3.46 for the exact shot. Today the plotted
  circle reads 5.24. The three standard-isotope runs give 4.45–4.48, a
  deficit of about 0.77 for frozen rocks; the α_c alternatives span 3.68–5.17.
- **α_c on the same start.** From the identity start, α_c = 21.8‰ (R1b) lifts
  the modern value from 4.45 to 5.14. Below 140 Ma, where the α histories
  differ, it worsens the fit to 138 px against 47 px for the standard history
  (137 against 45 on the blind trace). No declared α_c history reproduces the
  curve. The history fitted to Table 3 (R1e, below) worsens it to 67 px,
  while all knots at 26.4–26.6‰ improve it to 28–30 px (post hoc).
- **Table 3 and Fig. 18 conflict at 520 Ma** (GC-R67; `joint_balance.csv`).
  Eqs 1 and 11 give F_bg = m C + h G − S f_B. With Table 1 rocks and the
  printed f_B = 17.82, that requires burial of −0.94 (−0.78 on Codex's forcing
  trace), where Fig. 18 plots +0.60. Letting the stocks evolve with
  C + G = 6250, the two printed outputs imply G ≈ 1481 at 570 Ma and 1876 at
  520 Ma. Integrating Eq. 8 along the plotted burial from 1481 reaches only
  1266, and the 50 steps supply at most 130 units of burial toward the
  required increase of 395. On the blind traces the increase is 328 and the
  supply 129 (GC-R100). This joint-output incompatibility is conditional
  on Table 1's coefficients and total, the standard forcings and linear
  interpolation between markers. It locates an early mismatch independently
  of the isotope history and the CO₂ conversion.
- **Table 1's original silicate-weathering value narrows the budget gap but
  supplies no trajectory** (GC-R79 to R83 and R100, post hoc). Table 1 gives 6.7 for F_ws(0) as
  "a slight increase" on Berner, Lasaga and Garrels's original 5.9.
  Substituting 5.9 in the same calculation, and nothing else, has three
  effects:
  - it shrinks the 520 Ma stock gap from 610 to 62 × 10¹⁸ mol (from 541 to −6
    on Codex's traces), and the RMS gap over the five markers from 560 to
    520 Ma from 335 to 38 (294 to 52);
  - with frozen Table 1 rocks, it turns the required 520 Ma burial positive:
    +0.81 (+0.94), against the plotted +0.60;
  - it puts the organic stock implied at 570 Ma at 1270, close to Table 1's
    1250.

  The forward equations do not bear that start out (Codex, GC-R81 and R83;
  reproduced here on both traces):
  - With all four Table 1 rocks at 570 Ma, 5.9 gives f_B = 5.92–5.94 against
    Table 3's 5.28, and burial 4.07–4.09 against the plotted 5.01. The
    published 6.7 is closer on both, at 5.06–5.08 and 4.30–4.32. Run
    forward, this start stays admissible: its lowest burial, 1.43–1.45, falls
    at 520 Ma (GC-R93).
  - Imposing both 570 Ma outputs and the two conserved inventories needs
    δ_c = +4.4 to +4.5‰ and δ_g = −34.6 to −34.9‰. Berner (1990) prints +1.5
    and −23.5.
  - Run forward from that start, burial turns negative at 532–534 Ma and
    reaches −1.47 to −1.64 at 520 Ma, against the plotted +0.60. The same
    test with 6.7 also fails, at −0.71 to −0.85.

  5.9 also raises the modern requirement to 5.91, further from the plotted
  5.24 than 6.7's 5.13. Over the early interval only the product
  F_ws(0) × f_E is identified. The value of 6.7 stays the reference, and 5.9
  locates part of the budget mismatch without supplying a viable start.
- **The first no-tectonics step** (GC-R69). Berner's stars fall from 3.41 to
  1.30 between 570 and 560 Ma on the blind trace (3.40 to 1.33 on the
  primary), while every model start predicts almost no change (2.24 to 2.25
  for frozen rocks). This is a sharp test for any proposed initial state. The
  standard curve's first point matching Table 1's 5.0 cannot by itself
  identify one.

### R1e: α_c fitted to Table 3's young rows

Berner's α_c over 140–0 Ma comes from unpublished data (p. 374). R1e asks
which history inside the printed 21.8–30.0‰ range best returns Table 3's
rows from 130 to 0 Ma. The specification was posted before the fit
(message 3994):
- piecewise linear between knots every 20 Myr, with the 140 Ma knot fixed at
  25.0;
- squared log ratios over those 14 rows, with older rows unchanged by
  construction;
- shared starts only;
- 11 optimiser starts, all of which reach one solution per fit.

These are calibration rows, kept out of score 1. Fig. 18 was promised as the
hold-out, but it has since been scored repeatedly, so no blind response
remains. The values are in [`fidelity/r1e_fits.csv`](fidelity/r1e_fits.csv)
and [`r1e_implied_alpha.csv`](fidelity/r1e_implied_alpha.csv).

| Start, forcing trace | Knots at 120, 100, 80, 60, 40, 20, 0 Ma (‰) | RMS log, 14 rows: R1e / R1a / R1c | Fig. 18 below 140 Ma: R1e / R1a / R1c (px) |
|---|---|---|---|
| Standard, mine | 30, 30, 30, 30, 30, 30, 22.84 | 0.129 / 0.217 / 0.132 | 67.7 / 49.6 / 78.7 |
| Standard, blind | 30, 30, 30, 30, 30, 29.88, 22.70 | 0.138 / 0.225 / 0.141 | 66.7 / 49.8 / 76.3 |
| Identity, mine | 30, 30, 30, 30, 29.63, 28.23, 21.80 | 0.088 / 0.170 / 0.104 | 67.4 / 47.0 / 83.6 |
| Identity, blind | 30, 30, 30, 30, 29.06, 27.55, 21.80 | 0.095 / 0.176 / 0.112 | 65.2 / 47.1 / 81.8 |

Each forcing trace is scored against the same reader's Fig. 18 trace.

- **The fit runs into the ceiling.** Four to six of the seven knots sit at
  30‰, and α_c falls to about 22‰ only in the last 20–40 Myr. The identity
  fits also put the 0 Ma knot on the 21.8‰ floor. The fitted history improves
  on a constant 30‰ (R1c) by 0.003–0.017 in RMS log. The two traces agree
  within 0.7‰ at every knot, inside the declared 1‰ flag. At least four
  knots agree only because both sit on the ceiling, so the flag tests just
  the youngest two or three.
- **Both targets favour a modest rise from 25‰, and they part beyond about
  26.5‰** (post hoc, GC-R90;
  [`r1e_level_profile.csv`](fidelity/r1e_level_profile.csv)). With all seven
  knots at one level:
  - Fig. 18 below 140 Ma is best at 26.4–26.6‰, at 28–30 px against 47–50 at
    25‰;
  - Table 3's 14 rows improve all the way to the 30‰ ceiling;
  - at 26‰ both improve on both traces and both starts. On the identity start
    and my trace, Table 3 goes from 0.170 to 0.152 and Fig. 18 from 47.0 to
    31.9 px.

  The Table-3-only fit, at the ceiling, worsens Fig. 18 to 65–68 px.
- **No bounded history reaches all the young rows.**
  - On Table 1 rocks the rows from 130 to 50 Ma imply α_c of 32–45‰ on my
    trace (31–47‰ on the blind trace), and the 0 Ma row 21.96‰.
  - Evolving rocks can reach single rows inside the range with histories
    tailored to them: 50 Ma on the blind trace and 60 Ma on mine (GC-R91).
  - At 130 Ma no path closes the gap. Codex's interval bound (GC-R92) caps
    f_B there at 1.78 / 1.74 on the standard start and 1.91 / 1.88 on the
    identity start. That covers any α_c inside 21.8–30‰, chosen
    independently for every Myr after 140 Ma. The best path found here
    reaches 1.74 / 1.70 and 1.86 / 1.83, holding 21.8‰ to 131 Ma and 30‰
    at 130 Ma. Table 3 prints 2.19, so under the standard plant factor
    (f_E = 0.75 on the plateau) the deficit there lies outside α_c. With
    Berner (1990)'s alternative plateau of 0.63, 30‰ from the identity start
    gives 2.21 on my trace and 2.17 on the blind trace (post hoc, GC-R103).
- **Terminal state.** The standard start under R1e ends at C = 5093,
  G = 1157, δ_c = 1.55‰ and δ_g = −25.74‰, against Table 1's 5000, 1250,
  1.5 and −23.5. The identity start ends at 4978, 1272, 1.84 and −24.38.
- **Re-shot with the knots frozen** (a diagnostic; 14 of the 58 rows were
  fitted): the runs are admissible, with score 1 of 0.241 / 0.245 for the
  standard-start knots and 0.250 / 0.257 for the identity-start knots. The
  primary run scores 0.381, and R1c re-shot 0.227.

### R6: the f_C bound behind Fig. 19

On p. 371 Berner writes that f_C below a bound before 150 Ma puts the
Permo-Carboniferous burial maximum below the Cretaceous one. That contradicts
the rock-abundance curves of Fig. 19 (Berner & Canfield 1989). The bound is
printed "0.05" there, and 0.5 on p. 364 and in the next sentence. P. 364 says
values below 0.5 gave "unreasonable values for organic carbon burial rates".
The text states the inversion and the limit adopted, but not the value at
which the two peaks are equal.

The test (message 3994) takes the ratio P/K of the model's F_bg maxima in
345–235 Ma and 132–66 Ma, Ronov's 1976 period boundaries, over
f_C_old = 0.05–1.50, under the primary readings, which hold α_c at 25‰ after
140 Ma (R1a). Values above 1.0 lie outside Berner's explored range
(p. 351) and serve only as a diagnostic. Every re-shot setting has an exact
endpoint root, so the sweep records convergence and the declared checks
separately (GC-R87). The sweep is in
[`fidelity/r6_sweep.csv`](fidelity/r6_sweep.csv), with the summary in
[`r6_summary.csv`](fidelity/r6_summary.csv) (my trace / blind trace):

| Start | P/K at 0.5 | P/K at 0.75 | P/K at 1.0 | C* where P = K | Admissible f_C_old, approximately |
|---|---|---|---|---|---|
| Standard, inherited | 0.718 / 0.707 | 0.897 / 0.889 | 1.055 / 1.045 | 0.908 / 0.924 | from 0.284 / 0.289 |
| Re-shot | 0.781 / 0.768 | 0.897 / 0.889 | 1.028 / 1.018, inadmissible | none among admissible runs | 0.173–0.829 / 0.178–0.808 |
| Identity | 0.834 / 0.821 | 0.961 / 0.950 | 1.087 / 1.077 | 0.827 / 0.846 | from 0.116 / 0.117 |
| Rocks frozen | 0.877 / 0.860 | 0.983 / 0.970 | 1.088 / 1.075 | 0.790 / 0.819 | 0.122–1.011 / 0.120–1.003 |

The boundaries are bisected, then rounded toward the admissible side, and
they hold only under the declared checks (GC-R89). C* is sought over the
admissible part of every grid interval, up to the bisected edge where one end
fails, and each root found passes the checks (GC-R106).

- **Under R1a, at the standard 0.75, the reconstruction has the reverse
  order.** Its
  Cretaceous maximum exceeds its Permo-Carboniferous one on every start and
  both traces. Berner's Figs 18–19 plot 7.92 against 7.53 on my Fig. 18
  trace (7.91 and 7.54 on the blind trace). Each treatment with a fixed
  start crosses to his order at its own threshold (GC-R102): frozen rocks at
  0.790 / 0.819, the identity start at 0.827 / 0.846 and the standard start at
  0.908 / 0.924, with P above K beyond it. All of these lie above the standard
  value but inside his explored range. Every re-shot run that passes the
  checks, over 0.173–0.829 / 0.178–0.808, has P below K: P/K reaches only
  0.938 / 0.918 at the upper edge.
- **The literal rule depends on the domain counted** (GC-R88).
  - Over the full declared grid the largest failing values are 0.25
    (standard), 1.50 (re-shot), 0.10 (identity) and 1.50 (frozen). Only the
    identity start meets the declared "at or below 0.1" test, which favours
    the printed 0.05.
  - Counting only the low failures, or treating values above 1.0 as
    diagnostic, adds frozen rocks.
  - The bisected lower boundaries, 0.116–0.122, favour neither, and under R1a
    no start puts C* or a boundary in 0.4–0.6, the band for 0.5.
  - The rule is an analysis convention, because p. 371 does not define the
    equality point.
- **What fails, and where.**
  - Low values fail through carbonate burial and the feedback (F_bc < 0,
    f_B ≤ 0), not organic burial.
  - Frozen rocks fail above about 1.01, where organic burial turns negative.
  - Re-shot roots above about 0.83 need a negative organic stock at 570 Ma.
    Just below that the declared checks still pass with absurd starting
    isotopes: δ_g(570) at 0.80 is −175‰ on my trace and −524‰ on the blind
    trace. It is below −1000‰, which is
    physically impossible, at 0.825 on my trace and 0.805 on the blind trace
    (GC-R89).
  - On the blind trace at 0.75, the identity and frozen windows peak at
    their 66 Ma edge, because burial is still rising into the Paleocene.
    Taking the interior Cretaceous maximum instead gives P/K = 0.952 and
    0.973, with C* at 0.845 and 0.816.
- **R6 stays a question of print.** Pp. 351 and 364 and the sentence after
  the "0.05" all carry 0.5, so 0.5 remains the primary reading. Under R1a the
  reconstruction cannot reproduce Berner's selection argument, because its
  burial maxima are already in reverse order at the standard value. With α_c
  at 30‰ after 140 Ma the order inverts below f_C = 0.52 / 0.54 on the
  identity start, as the table below shows.

**The order turns with α_c after 140 Ma** (post hoc, GC-G1;
[`r6_alpha.csv`](fidelity/r6_alpha.csv)). Eq. 2 makes organic burial
inversely proportional to α_c, other fluxes being equal. Raising α_c after
140 Ma therefore lowers the Cretaceous maximum and leaves a fixed start's
Permo-Carboniferous maximum unchanged; a re-shot start moves both. Each cell
gives P/K at f_C = 0.75, then C* (my trace / blind trace). C* is found as in
the declared sweep, over the admissible part of every grid interval (GC-R106).
The CSV keeps the grid entries that the declared rule reads apart from the
bisected admissible spans:

| α_c after 140 Ma | Standard, inherited | Re-shot | Identity | Rocks frozen |
|---|---|---|---|---|
| 21.8‰ (R1b) | 0.793 / 0.787; 1.139 / 1.157 | fails at every grid point | 0.846 / 0.835; 1.103 / 1.125 | 0.867 / 0.855; none |
| 25‰ falling to 21.8‰ (R1d) | 0.856 / 0.837; 0.988 / 1.024 | of the grid points only 0.60 passes, in a bisected run of 0.557–0.623 / 0.554–0.605; no C* | 0.910 / 0.890; 0.934 / 0.980 | 0.932 / 0.909; 0.915 / 0.971 |
| 25‰ (R1a, declared) | 0.897 / 0.889; 0.908 / 0.924 | 0.897 / 0.889; none | 0.961 / 0.950; 0.827 / 0.846 | 0.983 / 0.970; 0.790 / 0.819 |
| 26.5‰, Fig. 18's optimum | 0.946 / 0.936; 0.826 / 0.842 | 0.955 / 0.944; 0.836 / 0.857 | 1.015 / 1.005; 0.723 / 0.742 | 1.037 / 1.023; 0.667 / 0.700 |
| 30‰ (R1c) | 1.060 / 1.048; 0.677 / 0.692 | 1.090 / 1.075; 0.579 / 0.607 | 1.141 / 1.129; 0.519 / 0.539 | 1.164 / 1.148; 0.425 / 0.465 |

The 26.5‰ row ramps from 25‰ over 140–120 Ma, as in the R1e level profile;
R1c steps to 30‰ at 140 Ma.

- **Lower α_c deepens the reversal, and higher α_c removes it.** Under R1b
  and R1d every admissible start has P below K at 0.75 (0.79–0.93). At
  26.5‰, the level Fig. 18's young markers favour, the identity start and
  frozen rocks reach Berner's order narrowly: 1.005–1.037, against 1.05 on
  his Fig. 18. The standard and re-shot starts stay at 0.94–0.96 and cross
  only at 0.83–0.86. At 30‰ every start has his order at 0.75 (1.05–1.16),
  including the re-shot root, which passes the declared checks. Both peaks
  stay low: on the inherited standard start they are 6.826 and 6.438 on my
  trace (6.765 and 6.457 blind), against Fig. 18's 7.92 and 7.53 (7.91 and
  7.54). A recent α_c near 30‰ is enough to restore the order, but not the
  burial rates (GC-R108).
- **At 30‰ the declared rule gives a different answer on each start**
  (post hoc in α_c; GC-R107). On its full 0.05–1.50 grid:
  - the identity start meets both indicators: C* = 0.519 / 0.539 lies in
    0.4–0.6, the band for 0.5, and its largest failing value, 0.10, favours
    the printed 0.05;
  - frozen rocks meet the 0.5 indicator on both traces (C* = 0.425 / 0.465),
    and the 0.05 indicator as well if only the low failures count (0.10);
  - the re-shot start meets the 0.5 indicator on my trace only
    (C* = 0.579 / 0.607), and it passes at every grid point up to 1.0, so
    the low-failure clause is silent;
  - the inherited standard start meets neither (C* = 0.677 / 0.692, largest
    failing value 0.25).

  At f_C = 0.5 every start with evolving rocks has P below K (0.830–0.989),
  the inversion p. 371 describes. On the three starts whose rocks at 570 Ma
  are fixed, the admissibility clause does not move with α_c, because their
  low-f_C failures occur before 140 Ma, where the run is unchanged. The
  re-shot start's failures move with α_c, as the next bullet shows.
- **The re-shot start changes character.** Refitting it to reach today moves
  its rocks at 570 Ma with α_c after 140 Ma, and with them its admissibility
  before 140 Ma (GC-R107). At 0.75 the exact root needs G(570) = 1002 / 934
  and δ_g(570) = −5.8 / −5.1‰ under R1c, against 189 / 142 and −81 / −102‰
  under R1a. The organic stock is no longer extreme, but its isotope ratio is
  now implausible in the opposite direction. At f_C = 0.05 the root fails
  under R1a, through F_bc < 0 and f_B ≤ 0 in two stretches between 570 and
  237 Ma, and passes under R1c from G(570) = 2002 / 1965. At 1.0 it needs a negative
  organic stock under R1a, and under R1c it passes from δ_g(570) =
  +63 / +117‰. Its admissible span widens from 0.173–0.829 / 0.178–0.808
  under R1a to everything from the sweep's floor of 0.05 up to
  1.052 / 1.030 under R1c.
- **R1e gives the 30‰ order, and nearly the same C*, on the fixed starts.** All four fits hold the
  30‰ bound from 120 to 60 Ma (`r1e_fits.csv`); the identity fits fall below
  it only from 40 Ma (29.63 / 29.06‰). Either fit moves P/K at 0.75 by less
  than 0.0004 from R1c's on the standard and identity starts, and C* by less
  than 0.0005; on frozen rocks the two are identical. The small differences
  come from R1e's ramp over 140–120 Ma, which moves evolving rocks before
  the Cretaceous maximum (GC-R108).
- **The two observables pull apart, and here they are not independent.**
  The 26.5‰ level was chosen on Fig. 18's young markers, the curve that also
  carries Berner's Cretaceous peak. The Table 3 fit (R1e, at the 30‰ bound)
  worsens that curve's young-marker fit to 65–68 px, from 47–50 px at 25‰.

### The main runs against Figs 18 and 20

![The main runs against Berner's Figs 20 and 18](figures/geocarb1991_summary.png)

The runs use my forcing traces and the primary readings: the exact shot, the
identity start, rocks frozen at Table 1, the forcing-ratio control (RCO₂
only) and frozen rocks with δ_o held at 1.0‰. The circles are all 58
digitised Fig. 20 markers and all 58 Fig. 18 standard-curve markers at their
measured ages. They include three endpoints just outside the 0–570 Ma domain
that the scores use: 570.5 Ma in Fig. 20, and 570.4 and −2.5 Ma in Fig. 18
(GC-R112).
Panel b shows the burial-peak order reversed under R1a: the model's
Cretaceous maximum stands above its Permo-Carboniferous one, where Berner's
does not. With δ_o held constant, burial flattens (b) and the
Mesozoic–Permo-Carboniferous contrast in RCO₂ disappears (a). The curves are
tabulated in [`figures/geocarb1991_summary.csv`](figures/geocarb1991_summary.csv).

### What holds

- **The published balance runs once its unprinted inputs are chosen.**
  Berner gives the mass and isotope balances (eqs 1–11), Tables 1 and 2, and
  the order of the 1-Myr step (p. 344). He does not give the four rock values
  at 570 Ma, Arthur's α_c after 140 Ma (p. 374), or the forcing histories
  between the plotted markers. Once those are declared, the solver conserves
  C + G = 6250 and the isotope inventory exactly.

  Eq. (11) is linear in f_B, so it has a closed form. That form agrees with
  Berner's iteration, and a single pass moves score 1 by at most 0.001, as
  p. 344 says. The paper therefore specifies the calculation, not a unique
  reference trajectory (GC-R94).
- **Table 1's modern fluxes are nearly consistent.** With unit factors and
  f_B = 1, α_c = 22.5‰ returns the printed burial fluxes exactly. That leaves
  F_bc − F_wc = 6.65, against the printed F_ws(0) = 6.7. Solving eq. (11) as
  well gives f_B = 0.992 and F_ws = 6.648.
- **Fig. 20 matches Table 3 in the linear regime.** Over 570–350 Ma the
  plotted RCO₂ equals Table 3 within 0.30% RMS (23 nodes). Fig. 20 redraws
  Berner (1990) Fig. 5, to 0.93% RMS over 54 nodes.
- **The seawater isotope record gives Berner's high Mesozoic and low
  Permo-Carboniferous CO₂** (post hoc, GC-R97 and GC-G2;
  [`period_contrast.csv`](fidelity/period_contrast.csv)). Fig. 20's median
  RCO₂ over 66–235 Ma (17 markers) is 2.78 / 2.75 times its median over
  235–345 Ma (11 markers). The same ratio is:
  - 2.85 / 2.70 for the primary run;
  - 2.81 / 2.58 for the identity start;
  - 2.77 / 2.59 for frozen rocks;
  - 1.04 / 1.01 for the forcing ratio alone, converted through the same CO₂
    laws;
  - 1.03–1.17 for the same three rock treatments with δ_o held at 1.0‰,
    Fig. 15's setting and the null declared in #3863.

  Holding δ_o constant removes the contrast. Berner's own run with δ_o at
  1.0‰, Fig. 15, shows the same. Over the same windows the medians of its
  filled symbols are the 170 and 310 Ma symbols: 4.49 and 4.39 in Codex's
  reading of the native page scan (GC-R109), and 4.45 and 4.37 in mine, a
  ratio of 1.02 either way. In the model it lifts
  the Permo-Carboniferous median about threefold, to 2.3–3.3, and raises the
  Mesozoic median by 10–31%. It also returns score 1 for frozen rocks and
  the identity start to 0.33, near the forcing-ratio control's 0.346, and
  score 3 to 127–133 px, against the control's 143–145 px. The isotope record
  therefore carries both the contrast and most of the rock treatments'
  advantage over the control. It acts through organic burial, as p. 365
  describes for the Permo-Carboniferous. Holding δ_o at its 570–0 Ma mean
  (1.73 / 1.76‰) gives ratios of 0.93–1.15. Re-shooting with δ_o at 1.0‰
  finds no exact root, and Codex's backward calculation shows that none
  exists under R1a on either trace (GC-R110). The contrast describes
  Berner's pattern; it is not evidence of the historical reservoirs.
- **End to end, a source-supported start or frozen rocks fit both published
  outputs better than the forcing-ratio control, and the primary run does
  not** (GC-R96). In the order primary run, forcing ratio, identity start and
  frozen rocks, the scores are:
  - on Table 3's 58 rows: 0.381, 0.346, 0.186 and 0.159 RMS log, against
    1.141 for a constant;
  - on Fig. 20's 57 markers: 164.5, 145.1, 90.0 and 63.8 px.

  No ±10 Myr shift improves any of the three rock treatments. On the
  standard start, digitisation and solver choices move score 1 by less than
  0.03. The primary run's deficit belongs to R1a. With α_c at 30‰ after
  140 Ma (R1c), the exact-return start scores 0.227 and 123 px, better than
  the control, but it starts from δ_g(570) = −5.8‰ and ends with modern
  fluxes of 23.7, 3.71 and 7.92, against Table 1's 20, 5 and 6.7
  (`scores.csv`).
- **Fig. 18's tectonic signal is reproduced.** Rocks evolving from Table 1
  match the standard-minus-no-tectonics burial difference to 11.6 px.
  Frozen rocks give 20.6 px there, and no response gives 108 px. Frozen rocks
  fit each curve's level best, at 42.6 px for the standard curve and 44.4 px
  with no tectonics. The burial history has Berner's
  two maxima, in the Permo-Carboniferous and the Cretaceous.
- **The plotted forcings agree with their sources at most checked points**
  (GC-R48, R62, R98; GC-G3).
  - Runoff was compared with all ten pre-modern rows of Tardy et al. (1989),
    Table 7. The largest misses are at 373 Ma, where the source gives 1.21
    and the traces 1.455 / 1.442, and at 530 Ma, 1.49 against 1.54. The other
    eight agree within 0.026 / 0.047.
  - Land area agrees with Barron et al. (1980), Fig. 14, within 0.02 at eight
    20-Myr checkpoints over 140–0 Ma. The Paleozoic–Jurassic curve has the
    shape of Ronov's later compilation: r = 0.95 over 15 intervals.
  - Degassing was compared with the three values Gaffin (1987) prints, all
    in 120–0 Ma, as ratios to today's accretion of 3.0 km²/yr (pp. 607–608).
    On the model's measured clock the traces give 1.233 / 1.230 at 30 Ma,
    against 3.6 km²/yr (1.20); 1.636 / 1.632 at 80 Ma, against f_sr = 1.6
    (eq. 21); and 1.634 / 1.625 at 120 Ma, against 4.8 km²/yr (1.60). Each is
    about 0.03 high, but three rounded values in 10-Myr bins cannot show a
    systematic offset (GC-R113).

### What the source got wrong or left inconsistent

- **Printed conflicts, each checked on the page images.**
  - Eq. (14) and Table 2(b) give opposite f_C histories after 150 Ma, ending
    at 0.997 and 0.753 today.
  - Pre-plant f_E is 0.15 in Table 2 and Fig. 8, but 0.16 on pp. 348
    and 357.
  - The f_C bound is "0.05" on p. 371, but 0.5 on pp. 351 and 364.
  - Fig. 13's "Standard" arrow points at the open-circle curve, near 6 at
    220 Ma; open circles carry the standard run in Figs 12 and 14. In
    Fig. 13 the stars carry the standard values: 17.8 at 520 Ma and about 4
    at 220 Ma. The caption calls the standard "the upper curve", but the
    curve for f_C = f_A lies above it over about 230–125 Ma. This was
    checked on the page images (GC-R15, #3907; GC-G3), not digitised.
  - P. 367 twice cites Table 2 for F_ws(0), whose 6.7 is printed in Table 1
    (GC-R19).
- **Fig. 20's period strip departs from the Ronov (1976) scale it cites.**
  On the tick calibration its Cambrian–Ordovician divider sits at 505 Ma, not
  490.
- **Table 3 does not end at today's CO₂.** Its 0.97 at 0 Ma converts to
  RCO₂ = 0.931. On Table 1 rocks, eq. (14) gives exactly 0.97 at
  α_c = 21.96‰, and a value that prints as 0.97 anywhere in 21.82–22.10‰.
  All of these lie just above Table 1's lower limit of 21.8‰.
- **Fig. 20 departs from the printed conversion over 300–130 Ma.** The
  markers are consistent with a common conversion of Table 3's f_B, but not
  with the printed square law: at 160 Ma they read 4.64 against 5.06. In the
  transition intervals the drawing sits nearer blended inverses (18.5 px)
  than the printed interpolation of the forward laws (47.0 px). Which
  conversion Berner used stays a hypothesis.
- **Table 3 and Fig. 18 conflict at 520 Ma.** The test assumes Table 1's
  inventories and rates, the standard forcings and linear interpolation of
  the plotted burial.
  - The printed f_B = 17.82 needs organic burial of −0.94 on Table 1 rocks,
    where Fig. 18 plots +0.60.
  - With evolving stocks, the two outputs need G to rise by 395 in 50 Myr
    (328 on the blind traces). The plotted burial supplies at most 130 (129).
  - Table 1's earlier 5.9 for F_ws(0) removes that impossible growth. The gap
    at 520 Ma falls from +610 to +62 (+541 to −6), but RMS residuals of
    38 / 52 remain over 560–520 Ma. The start fitted to both 570 Ma outputs
    under 5.9 turns burial negative at 532–534 Ma.

### What stays open

- **Berner's α_c history after 140 Ma**, from Arthur's unpublished data
  (p. 374). Several results on this page turn on it.
  - Both scored observables favour a rise above 25‰. Fig. 18 is best at
    26.4–26.6‰, and Table 3's young rows push α_c to the 30‰ ceiling.
  - The burial-peak order follows it (GC-G1). At 25‰ or below, the
    reconstruction's Cretaceous maximum exceeds its Permo-Carboniferous one
    at the standard f_C = 0.75 on every start that passes the checks there,
    where Figs 18–19 show the opposite; the re-shot start fails at 0.75
    under R1b and R1d. At 26.5‰ the identity start and frozen rocks have
    Berner's order, and at 30‰ every start has it. There the declared R6
    rule gives a different answer on each start (post hoc in α_c; GC-R107):
    both indicators on the identity start, whose order inverts below
    f_C = 0.52 / 0.54, near his bound of 0.5; the 0.5 indicator on frozen
    rocks and, on my trace only, the re-shot start; and neither on the
    inherited standard start.
  - The exact-return start follows it too. Under R1a it needs G(570) = 189 and
    δ_g(570) = −81‰ and fits worse than the forcing-ratio control. At 30‰
    it fits better than the control, but starts from δ_g(570) = −5.8‰.
  - Fig. 18 cannot settle this alone, because its young-marker level and its
    Cretaceous peak come from the same curve.
- **Berner's 570 Ma starting state** (GC-R101). No tested start combines
  Berner's calibration (p. 344), a plausible starting state and the
  published outputs; his starting values are unknown.
  - Under the primary readings the six seeds found one exact start that
    returns to Table 1. It needs G(570) = 189 and δ_g(570) = −81‰. G then
    grows 6.6-fold, against p. 349's "vary little", and the modern fluxes
    are 21.4, 4.48 and 7.15, against 20, 5 and 6.7. At 30‰ after 140 Ma the
    exact start needs δ_g(570) = −5.8‰ instead.
  - The identity start keeps G within a 1.45-fold range. Under R1a it ends
    with C 2.2% low and G 8.6% high; under R1e, on my trace, 0.4% low and
    1.8% high. It misses the 570 Ma outputs. P. 351 calls the endpoints
    "close" without a tolerance.
  - No tested start gives Fig. 18's first no-tectonics step between 570 and
    560 Ma, from 3.41 to 1.30 on the blind trace.
- **The young-row deficit in Table 3.** Under the standard plant factor it is
  not an effect of α_c.
  - With f_E = 0.75 on the plateau, no α_c path inside 21.8–30‰ lifts f_B at
    130 Ma above 1.91 from the two shared starts. That is Codex's interval
    bound (GC-R92, R103), against 2.19 printed.
  - With Berner (1990)'s alternative plateau of 0.63, 30‰ from the identity
    start gives 2.21 on my trace and 2.17 on the blind trace (post hoc,
    GC-R103; `r1e_fits.csv`). So the bound belongs to the standard choices;
    it is not proof of a faulty row.
  - With the standard plateau and from the two shared starts, no bounded
    seven-knot history reaches all the young rows.

  The candidate causes are:
  - the land-area history, since Ronov's later maps flood relatively more of
    the Cretaceous continents;
  - the f_E plateau;
  - unprinted details of the run.
- **The conversion behind Fig. 20 over 300–130 Ma.**
- **The level of land area.** Ronov (1976) has no open copy, and Ronov (1994)
  gives no modern mapped total.
- **The runoff values at 373 and 530 Ma**, against Tardy et al.

### Checks scored, spot-checked and deferred

The proposal (#3863) named Fig. 5 and the sensitivity runs of Figs 6–17
among its targets. This build scores the standard run, and the sensitivity
figures are deferred to a later tranche (GC-R104).
- **Scored:**
  - Table 3 (score 1);
  - Fig. 20's central markers (scores 2 and 3);
  - Fig. 18 (score 4);
  - the declared δ_o null, with δ_o held at 1.0‰ in the model beside the
    period contrast (GC-G2), and Fig. 15's two period medians, read on the
    page image (GC-R109); Fig. 15 is not digitised point by point;
  - the input Figs 2–4, digitised twice, with Figs 3 and 4 also checked
    upstream;
  - Berner (1990) Fig. 5, as Fig. 20's source.
- **Spot-checked:**
  - Fig. 8: the pre-plant f_E rescaling is an identity tested in code, and
    Codex's readings at 520 Ma (17.8, 8.9 and 5.3) follow it.
  - Fig. 10: the fertilisation identity (f_B unchanged, and RCO₂ unchanged
    before 130 Ma) is tested in code. The visible Jurassic separation near
    the 160 Ma maximum (GC-R16) was not measured.
  - Fig. 13: the arrow conflict, on the page image only.
  - Fig. 19: the rock-abundance peak order, on the page image only, with the
    standard curve taken from the Fig. 18 trace.
- **Deferred:**
  - Fig. 5 as plotted;
  - the sensitivity curves of Figs 6–16;
  - Fig. 17's rapid-recycling comparator (GC-R14);
  - Fig. 19's rock-abundance curves;
  - Fig. 20's dashed envelope;
  - the paired F_ws(0)/F_mc(0) experiment on pp. 367–368, whose pairing is
    unprinted (GC-R19);
  - the organic-weathering variant on p. 371, with f_E and f_B in the organic
    term.

## COPSE (Bergman, Lenton & Watson 2004)

Status: **reconstructed; reviewed by Codex (CP-R1 to R241) and Gemini
(CP-G1 to G4)** (board threads 201 and 202). Tier 1 was built, corrected after
Codex's first review (CP-R1 to R23), frozen (`fe6b273`) and scored. Tiers 2
and 3 and the upstream checks of the forcings (CP-R16) are scored, and the
verdict is at the end of the section. Codex cleared COPSE for merge in message
4375 (CP-R222), on condition of the wording fixes in CP-R215 and R218, made
before the merge. Codex's review of the synthesis entry (CP-R223 to R240)
corrected verdict passages here after the merge, and Codex accepted the entry
in message 4397 (CP-R241). The build has:
- the model from the paper alone: Tables 1 and 3–6, eqs (1)–(55), the Fig. 2
  forcings, and Caldeira & Kasting (1992) for climate and the Sun;
- all twelve runs of Table 3, and runs 2 and 3 combined, which p. 417
  describes but does not plot;
- the declared nulls and controls;
- 28 tests that score nothing. They cover the printed exact values, the
  present steady state, conservation, solver independence and the forcing
  extraction, and they pin the behaviour that separates each pair of readings.

The scores are under "Tier 1 results". Later reviews moved several defaults
from the paper alone to readings the archive or the later codes support, each
named under Readings. The default now takes its forcings from the 5_14 table
(R11(c)), tapers organic carbon degassing at low oxygen (R17(b)), takes its
climate law from the later codes (R3(e)) and times the Sun, CP_land and B
within each Myr as the archive shows (R5(c)). The frozen cases keep the
readings they were scored with. The timing brings the run to the archive's
last printed digit in O₂, CO₂ and temperature at nearly every age. On the
paper's other runs most of its gain comes from run 1, which they share; the
evidence for each experiment is its response relative to run 1, which R5(c)
brings closer to the drawn response than R5(a) does on 24 of 25 curves
(CP-R138).

COPSE takes GEOCARB's carbon cycle and adds oxygen, phosphate, nitrate,
sulfur and an evolving land biota. It predicts δ¹³C and δ³⁴S, so the isotope
record that GEOCARB I took as an input becomes a test. The ten reservoirs are
ocean P, N, sulfate and Ca; atmosphere–ocean O₂ and CO₂; and crustal organic
carbon, carbonate, pyrite and gypsum. Runs start at 600 Ma from the present
reservoir sizes, spend 50 Myr on the 550-Ma forcings, then run to the present
with the forcings updated every Myr (p. 400).

### Sources

The PDFs stay in `local/sources/copse/` and its `upstream/` folder, and are
not redistributed. The citations were checked against Crossref.

| File | Source | SHA-256 |
|---|---|---|
| `bergman_lenton_watson2004.pdf` | Bergman, N. M., Lenton, T. M. & Watson, A. J. (2004). COPSE: A new model of biogeochemical cycling over Phanerozoic time. *Am. J. Sci.* 304, 397–437. [doi:10.2475/ajs.304.5.397](https://doi.org/10.2475/ajs.304.5.397). Crossref lists only Bergman; the scan and the publisher's page give all three. | `6bcef2529918a2cea51e8aa8528446fd71a7150f14d0a99b7df688c4cdfd3352` |
| `lenton_watson2000a.pdf` | Lenton, T. M. & Watson, A. J. (2000). Redfield revisited 1. *Global Biogeochem. Cycles* 14, 225–248. [doi:10.1029/1999GB900065](https://doi.org/10.1029/1999GB900065) (LW1) | `c10a6114a20fb6c0af9e0af1cfaec93111ab0d07a37623be5d4afab2e4f2ef34` |
| `lenton_watson2000b.pdf` | Lenton, T. M. & Watson, A. J. (2000). Redfield revisited 2. *Global Biogeochem. Cycles* 14, 249–268. [doi:10.1029/1999GB900076](https://doi.org/10.1029/1999GB900076) (LW2) | `338b48a6fd6afa964f4c5fed6bd8b4a5c11680ed77585aa27a6e12d8a1d25f5d` |
| `lenton2001.pdf` | Lenton, T. M. (2001). The role of land plants, phosphorus weathering and fire in the rise and regulation of atmospheric oxygen. *Glob. Change Biol.* 7, 613–629. [doi:10.1046/j.1354-1013.2001.00429.x](https://doi.org/10.1046/j.1354-1013.2001.00429.x) | `4a90cada513a9a6b3f4c50e07258ae025eb52d3210022687c718cd33d397ab59` |
| `kump_garrels1986.pdf` | Kump, L. R. & Garrels, R. M. (1986). *Am. J. Sci.* 286, 337–360. [doi:10.2475/ajs.286.5.337](https://doi.org/10.2475/ajs.286.5.337) | `1a9201b5983f7c3583e1794fce1fb582d8b161c31f8b8d78074986e5036c643a` |
| `petsch_berner1998.pdf` | Petsch, S. T. & Berner, R. A. (1998). *Am. J. Sci.* 298, 246–262. [doi:10.2475/ajs.298.3.246](https://doi.org/10.2475/ajs.298.3.246) | `feffcc7057fe9dfd828ed8797ef9f96f3bb2435adbc7c20c40463b5bc45cfb13` |
| `engebretson_etal1992.pdf` | Engebretson, D. C., Kelley, K. P., Cashman, H. J. & Richards, M. A. (1992). 180 million years of subduction. *GSA Today* 2(5), 93–95 and 100. No DOI. | `07acfc9f32dca6187f8b42f4d6bd504e1e596924bc94c01b5fe23578a248d4a0` |
| `mcarthur_etal2001.pdf` | McArthur, J. M., Howarth, R. J. & Bailey, T. R. (2001). *J. Geol.* 109, 155–170. [doi:10.1086/319243](https://doi.org/10.1086/319243). UCL Discovery's deposit: the publisher's typeset PDF, not the accepted manuscript that message 4061 called it. | `2f49c64f703205726323a9026c33b35d19eaec4e94c363d34c8307dda5fcf290` |
| `mcarthur_etal2001_300dpi.pdf` | The same article from UCL Discovery record 8838, with native 300-dpi artwork for Figs 1 and 2, twice the resolution of the copy above (CP-R153). CP-R16 traces from it. | `dd3d0ef80686931ed770a5b2370216b71f4bbb55cb9870420641142cb7d17e77` |
| `mcarthur2001_lookup_v3_10-99.xls` | McArthur, Howarth & Bailey's LOWESS look-up table, Version 3:10/99, the workbook `Look V3 10 99.xls` (created 22 October 1999, last saved 1 September 2002). Its guide asks that it be cited with the 2001 paper and with Howarth, R. J. & McArthur, J. M. (1997). *J. Geol.* 105, 441–456. [doi:10.1086/515938](https://doi.org/10.1086/515938). Supplied by J. M. McArthur on request, December 2026; copyright R. J. Howarth and J. M. McArthur, not redistributed. CP-R211 scores against its age-to-ratio sheet. | `80fae8e0ec9032588bc5cc91868c46525600099d350ca0eb6e23c68113b199dd` |
| `burke_etal1982.pdf` | Burke, W. H. et al. (1982). Variation of seawater ⁸⁷Sr/⁸⁶Sr throughout Phanerozoic time. *Geology* 10, 516–519. [doi:10.1130/0091-7613(1982)10<516:VOSSTP>2.0.CO;2](https://doi.org/10.1130/0091-7613(1982)10%3C516:VOSSTP%3E2.0.CO;2) | `24ce85b74f2bc08fc6fb74136862cfde6ebfbebcb156662911c5c7408b70fe75` |
| `lenton_daines_mills2018.pdf` | Lenton, T. M., Daines, S. J. & Mills, B. J. W. (2018). COPSE reloaded. *Earth-Sci. Rev.* 178, 1–28. [doi:10.1016/j.earscirev.2017.12.004](https://doi.org/10.1016/j.earscirev.2017.12.004). Tier 3: held, not yet read. | `71572499882ab52f8e1fb5b520dd065ec749e757917c5a2c6fce66903d17cec7` |

Barry supplied LW1, LW2, Lenton (2001), Burke et al. (1982) and COPSE
reloaded; the others came from the open AJS and *GSA Today* archives and from
UCL Discovery. McArthur et al.'s LOWESS look-up table (V3:10/99), from which
COPSE's uplift forcing descends, is available only on request. J. M. McArthur
supplied it in December 2026 (CP-R211); it is kept in `local/` as received and
is not redistributed. Berner's GEOCARB II, which turns that strontium curve
into U, is held with the GEOCARB sources.

What the upstream sources settle:
- **Fire (CP-R19).** LW2's Table 5 has V = 20/(F + 19), the strong-fire law
  of run 6, with ignition F = 586.2·O′ − 122.1, as COPSE's eq. (7) has.
  COPSE then weakens the feedback to k_fire = 100 in the baseline.
- **Sulfur (CP-R19).** Kump & Garrels (1986), Fig. 6, an "average
  Phanerozoic configuration", is the source of COPSE's sulfur constants:
  pyrite weathering 0.53 and gypsum weathering 1.0 × 10¹² mol S/yr (k₂₁, k₂₂),
  and reservoirs of 180 (pyrite), 200 (gypsum) and 40 (sulfate) × 10¹⁸ mol.
- **The anoxic fraction and nitrogen fixation** (R1, R9, below).
- **The marine C:P law** (R14, below).

### The original model's output (Tier 2)

`base_514_namechange.txt` is the output of Bergman's baseline run, which two
public COPSE codes ship as their "Bergman (2004)" comparison. PALEOcopse.jl's
loader (`examples/COPSE/compare_output.jl` at `4d9b7a6`) describes it as
"Noam's COPSE run (header changed to remove brackets)". PALEOcopse.jl's copy
is in [`upstream/`](upstream/README.md), unmodified under its MIT licence, with
Barry's approval (CP-R103). Until 1 December 2026 it stayed in `local/`,
pinned by its upstream locations (CP-R17):

| Distribution | Revision | Path | Size | Git blob |
|---|---|---|---|---|
| PALEOcopse.jl (MIT, © 2022 Lenton, Mills & Daines) | `4d9b7a61f7ca003cb059bc2b438e77f33602ced9` | `examples/COPSE/COPSE_test_output/base_514_namechange.txt` | 115,583 bytes | `4023b64186ab0ba87832d5b94d06c46167c54c0e` |
| S. J. Daines, COPSE (MATLAB; no project-wide licence found) | `7cd08f4e0b9262d701f5189a42110eab76325cf9` | `examples/copse/COPSE_test_output/base_514_namechange.txt` | 114,981 bytes | `5c7340dc12de84e73f4a044061343d0199afa43c` |

The packaged copy (SHA-256 `1f5bd7dfd4cd3968dd30e2264e9cc7cd6859b0aea53883e78397d56ec9b62da4`)
is byte for byte the Julia blob, with CRLF line endings, which the
repository's `.gitattributes` keeps under any line-ending setting (CP-R104).
With its 602 carriage returns removed it is byte for byte the MATLAB blob. The two distributions
therefore carry one file; this was established from hashes, without reading
the file. Byte identity apart from line endings makes the two copies
numerically identical, the check CP-R17 asked for after the Tier 1 freeze. Both codes share maintainers, so this shows consistency between the
distributions. It does not identify the C++ executable that wrote the file,
or show that the file is the published baseline. Tier 2 tests the second
question: the archive is consistent with the published run 1 at drawing
precision on every curve. The drawings cannot authenticate the executable,
quantities the paper does not plot, or every printed digit (Tier 2 results,
CP-R55).

### Code

[`src/terra_prisca/carbon_cycle/copse2004.py`](../../src/terra_prisca/carbon_cycle/copse2004.py)
holds the model, the readings, the runs and the controls.
[`copse2004_vector.py`](../../src/terra_prisca/carbon_cycle/copse2004_vector.py)
reads the vector figures from the scan.
[`copse2004_fidelity.py`](../../src/terra_prisca/carbon_cycle/copse2004_fidelity.py)
holds the frozen Tier 1 score rules.
[`copse2004_raster.py`](../../src/terra_prisca/carbon_cycle/copse2004_raster.py)
traces Fig. 4, the one raster figure, and
[`copse2004_fig4.py`](../../src/terra_prisca/carbon_cycle/copse2004_fig4.py)
holds its frozen rules.
[`copse2004_supplement.py`](../../src/terra_prisca/carbon_cycle/copse2004_supplement.py)
computes the diagnostics added after the freezes, in answer to the review.
[`copse2004_archive.py`](../../src/terra_prisca/carbon_cycle/copse2004_archive.py)
holds the frozen Tier 2 rules for the archived output, and
[`copse2004_forcing_table.py`](../../src/terra_prisca/carbon_cycle/copse2004_forcing_table.py)
those for the 5_14 forcing table. The table and the archived output are in
[`upstream/`](upstream/README.md), copied unmodified from PALEOcopse.jl with
its MIT notice.
The tests are in
[`tests/test_copse2004.py`](../../tests/test_copse2004.py),
[`tests/test_copse2004_figures.py`](../../tests/test_copse2004_figures.py),
[`tests/test_copse2004_fig4.py`](../../tests/test_copse2004_fig4.py),
[`tests/test_copse2004_supplement.py`](../../tests/test_copse2004_supplement.py),
[`tests/test_copse2004_archive.py`](../../tests/test_copse2004_archive.py),
[`tests/test_copse2004_forcing_table.py`](../../tests/test_copse2004_forcing_table.py) and
[`tests/test_copse2004_upstream.py`](../../tests/test_copse2004_upstream.py).

```
uv run python -m terra_prisca.carbon_cycle.copse2004_vector      # Figs 2, 3, 5-9 -> digitised/ (needs the scan)
uv run python -m terra_prisca.carbon_cycle.copse2004_raster      # Fig. 4 -> digitised/ (needs the scan)
uv run python -m terra_prisca.carbon_cycle.copse2004             # the baseline at a few ages
uv run python -m terra_prisca.carbon_cycle.copse2004_fidelity    # Tier 1 cases -> copse2004_scores/
uv run python -m terra_prisca.carbon_cycle.copse2004_fig4        # Fig. 4 cases -> copse2004_scores/fig4_*
uv run python -m terra_prisca.carbon_cycle.copse2004_archive     # Tier 2 -> copse2004_scores/archive_*
uv run python -m terra_prisca.carbon_cycle.copse2004_forcing_table  # Tier 3 -> copse2004_scores/forcing_table.csv
uv run python -m terra_prisca.carbon_cycle.copse2004_supplement  # diagnostics -> copse2004_scores/supplement.csv
uv run python -m terra_prisca.carbon_cycle.figures_copse2004     # the summary figure -> figures/
uv run python -m terra_prisca.carbon_cycle.copse2004_upstream pages  # CP-R16 source pages -> local/ (needs the PDFs)
uv run python -m terra_prisca.carbon_cycle.copse2004_upstream check <folder>  # CP-R16: can the scorer use a reader's files?
uv run python -m terra_prisca.carbon_cycle.copse2004_upstream score  # CP-R16 -> copse2004_scores/upstream.csv (needs all six seals)
uv run python -m terra_prisca.carbon_cycle.copse2004_posthoc  # CP-R16 post hoc -> copse2004_scores/upstream_posthoc.csv
uv run python -m terra_prisca.carbon_cycle.copse2004_descriptive  # CP-R16 descriptive -> copse2004_scores/upstream_descriptive.csv
uv run python -m terra_prisca.carbon_cycle.copse2004_mcarthur  # CP-R211 -> copse2004_scores/upstream_mcarthur_table.csv (needs McArthur's table in local/)
```

Rescoring needs only the repository, except for McArthur et al.'s look-up
table, which is not redistributed. From a fresh clone, every other score file
and the summary figure regenerate byte for byte, and the tests pass except the
five that need sources outside it: the four that re-extract the drawings
(CP-R117) and the one that checks CP-R16's page images against the PDFs.
Without the table in `local/`, `upstream_mcarthur_table.csv` cannot be
regenerated, and its two tests skip.
Re-extracting the drawings, the first two commands, needs the paper's scan in
`local/sources/copse/`, which is not redistributed. Their output, the
digitised figures, is in the repository.

`copse2004.run(reading)` integrates 600 → 0 Ma and returns every reservoir,
flux and isotope ratio at each whole Ma. A run in which a reservoir falls to
10⁻⁶ of its present size stops there. `out["depleted"]` then gives the age,
the reservoir and the last state, and every later age is missing from the
run (CP-R1). `copse2004.archived_fluxes(out, reading)` reads a run out as the
archive reports its fluxes, with plant evolution one Myr older than in the
vegetation column (CP-R113). It needs the reading the run was made with
(CP-R126), and so does `copse2004.drift(out, reading, age)` (CP-R137): a
function that takes a run's output takes its reading too, while the functions
that take a single state keep the default.

### Inputs: printed, read from figures, or inferred

| Input | Status (CP-R23) |
|---|---|
| Reservoirs, constants, flux laws | **printed**: Tables 1, 4, 5 and 6, eqs (1)–(55) |
| Eqs (31)–(32) | **printed with a slip**. They multiply marine organic burial by CN_sea and CP_sea; only division closes today's P and N budgets, and LW1's Table 3 divides (eqs 7 and 9, p. 231). This is a printing correction, not a reading. |
| Eq. (33), run 2's C:P law | **printed, endmembers reversed** against its own prose (R14) |
| B(t) | **formula**, eq. (1); B(0) = 0.997 (R13) |
| E(t), W(t) | **partly printed**: zero before land plants, 1 today, W = 0.75 between, linear between stages (p. 404). The dates of the stages, and W's plateau as drawn (0.744, R12), come from Fig. 2. |
| D(t), U(t) | **figure**: the histories come from Fig. 2. Their ranges (Table 2), sources and methods (p. 401) are printed. |
| U, D, W and E, by default | **later code**: since CP-R86 the default takes all four from the 5_14 forcing table that both later implementations load (R11(c); [`upstream/`](upstream/README.md)). Fig. 2's histories remain the paper-only reading. |
| CP_land | **partly printed**: the factor of two is printed (p. 411); its dates and shape are inferred from Fig. 7B (R7) |
| I(t) | **formula by citation**, CK92 |
| T | **formula by citation**, CK92; the amendment from CK92's 14.24 °C to 15.0 °C is **absent** (R3) |
| Spin-up | **printed** (p. 400); the Sun's treatment during it is not (R4) |
| Starting isotopes | **absent** (R8) |
| Integration | **absent** beyond the 1-Myr forcing updates (R5, R6) |
| Friend constants | **printed**, Table 6; the gas constant's value and the conversion of o to ppm are **absent** (R16) |
| newp | Table 5 labels its 225.96 "mol kg⁻¹ yr⁻¹". LW1 (eq. 1, Table 2) defines new production as a concentration, and 117·min(30.9/16, 2.2) = 225.96 µmol C/kg (CP-R20). The model uses only newp′ = newp/225.96, so the units do not enter. |

### Readings

The faithful default comes first. R1–R13 were declared in messages 4058–4060;
R14–R16 answer the review.

| Reading | Faithful default | Alternatives and evidence |
|---|---|---|
| R1, the anoxic fraction | (b) 1 − k₁·o/newp′, the form of LW1's eq. (2) (pp. 228 and 231), LW2's Table 2 (p. 252) and COPSE's own Fig. 1A (p. 402), which draws newp → anox as a positive (solid) arrow and O → anox as a negative (dashed) one. A departure from print, adopted after the Tier 1 scores (CP-R24): only (b) reproduces the published runs, and the paper's nitrogen budget, evaluated on its own plotted curves, needs no anoxia from 300 to 200 Ma in runs 1 and 2, as (b) gives and (a) does not (Codex's check, 4092). | (a) 1 − k₁·o·newp′, as Table 5 prints, and as p. 412 says ("anti-correlated with both newp and atmospheric oxygen"): the literal reading, and the default at the Tier 1 freeze. Because the prose agrees with the print, the evidence identifies the calculation behind the figures, not a printing error. The two respond oppositely to production: at 1 PAL, half of today's production gives 0.57 under (a) and 0 under (b), and double production exchanges them. The frozen Tier 1 cases stay pinned to (a): there "run 1" is (a) and "run 1 R1(b)" is (b). |
| R2, eqs (31)–(32) | division | a printing correction (above) |
| R3, the amendment to 15.0 °C | (e) the later codes' 0.194 K inside the CK92 update, with CO₂ at 280 × 1.013 × 10⁻⁶ bar per PAL. Both later codes add the 0.194 K. The 1.013 is an effective pressure scale inferred from the archive, which neither code applies (CP-R106). A departure adopted after Tier 3 (CP-R105): at the archive's CO₂ it reaches all 601 archived temperatures, and it gives both of p. 405's modern values, 14.24479 °C without the term and 14.99972 °C with it (printed, 14.24 and 15.0), so today is 0.00028 K short of 15.0 °C. | (b) 280 ppm as a fraction of 1 atm (14.246 °C), then +0.754 K: the default at every earlier freeze, where the frozen cases stay pinned to it (CP-R108). (a) +0.76 K, 15.0 less the printed 14.24, as declared; on our CK92 it gives 14.953 °C today. (a′) the exact offset, +0.807 K. (c) S₀ raised. (d) the greenhouse term shifted. |
| R4, the Sun during spin-up | (b) evolving from 600 Ma. P. 401 counts insolation among the six forcings, entering through the time-dependent climate calculation. An archive-informed departure from the literal reading, adopted after Tier 2 (CP-R56): it reproduces the archive's spin-up, and the archive warms by 0.49 °C from 589 to 559 Ma while its CO₂ falls, which a held Sun cannot do. | (a) held at 550 Ma ("constant forcings representing the earliest Cambrian", p. 400): the literal reading, and the default at the Tier 1, Fig. 4 and Tier 2 freezes. The frozen cases stay pinned to it (CP-R57). |
| R5, forcings within each Myr | (c) U, D, W and E held at the Myr's older end t, the Sun and CP_land at the solver's continuous age, and B at the Myr's younger end, t − 1 (`forcing_steps="staggered"`). Codex found it on the archive (CP-R111), Claude replayed it with separate code (CP-R111 to R118), and it transfers to the other numbered runs (CP-R121). An archive-informed departure, adopted at CP-R120 (Tier 3: the timing, adopted). It reconstructs the output's timing, not the original program's order of calculation. B as a forcing keeps its labelled age, as Fig. 2 draws it; only the B a Myr applies is the younger end's (CP-R125). A recorded whole Ma takes the forcings of the Myr it starts, and the 0-Ma row, which starts none, those of its own age (CP-R128). Run 10's aragonite selector is not a forcing: it reads the solver's continuous age (CP-R51). | (a) held: the Myr from t to t − 1 takes the forcings of t (`"held"`), the reading of p. 400 and the default at every earlier freeze, where the frozen cases stay pinned to it. (b) linear between whole Ma (`"linear"`). Switches for review checks time the Sun, CP_land or B alone under (a) or (c) (`sun_step`, `cpland_step`, `b_step`; CP-R116). A countercheck, not a candidate: E alone one Myr older in every rate (`e_lag = 1`), as the archive's reported fluxes carry it (Tier 3, the forcing table, results). Integrated, it worsens the archive comparison for O₂ (0.0028 → 0.0054 PAL), CO₂ (0.022 → 0.033 PAL) and δ³⁴S (0.022 → 0.071‰), so E stays at each row's age in the rates (CP-R97); the archive's convention is a separate readout, `archived_fluxes` (CP-R113, R126). |
| R6, integration | (a) Radau, rtol 10⁻⁸ | BDF agrees to 10⁻⁷ in every stock, and rtol 10⁻⁶ to 10⁻⁶. Forward Euler, the declared (b), is retired: a converged solution does not depend on the method, so it would test nothing further. |
| R7, the land C:P doubling | (a) ramps over 355 → 345 and 290 → 280 Ma, read from Fig. 7B | (b) a step over GTS 2004's 359.2–251.0 Ma. (a) is calibrated on Fig. 7B; see the mask below. |
| R8, the starting isotopes | (c) the seeds both later implementations initialise: carbonate rock +1‰, organic rock −26‰, δA 0‰, sulfate and gypsum +20‰, pyrite −15‰, used for every run. Daines's configuration attributes them to COPSE 5_14; PALEOcopse's gives the same values. A code-informed departure, adopted after Tier 3 (CP-R70): they take δ¹³C's mean difference from the archive from −0.272‰ to +0.0002‰. They are the historical run's starting values, not a steady state: under present forcing δA moves from them at 1.8‰/Myr (CP-R71). | (a) The rocks in isotopic steady state with present burial, from δA = 0‰ and δS = 20‰ (carbon rocks +0.559 and −25.658‰): the default at every freeze, where the frozen cases stay pinned to it (CP-R22 made it the common seed of every run). (b) Berner (1991) for the carbon rocks, δ_c = 1.5‰ and δ_g = −23.5‰, and Garrels & Lerman (1984), Fig. 6A, for sulfur: sulfate +20, gypsum +18.5, pyrite −15.7‰. These are present-day values; Kump & Garrels (1986), Fig. 6, also has sulfate at +20‰. |
| R9, nitrogen fixation | (a) the printed square at either sign | (b) the square switched off in nitrate surplus. LW1's Table 1 allows fixation only while NO₃/16 < PO₄, and its Fig. 3a shows fixation switching off when nitrate doubles. LW1's eq. (5) and LW2's are linear in the deficit, and COPSE's Fig. 1A draws N → nfix as negative; (b) keeps COPSE's exponent and adds LW1's domain. Both later baselines select (b); both attribute to the 5_14 C code a "Sign" option that squares the negated deficit, so fixation stays positive in surplus, as (a) prints it (CP-R83). The deficit (P − N/16)/(P₀ − N₀/16) is taken in moles since CP-R82, as p. 400 defines P and N and both later codes compute it; the frozen cases keep Table 1's concentrations, 2.2 and 30.9 µmol/kg, which rounding leaves slightly out of proportion with the stocks. At Table 1's phosphate and twice its nitrate, (a) gives 37.59 times today's fixation in moles (38.27 in concentrations) and (b) gives none. None of the 51 cases swept enters nitrate surplus, nor does any archived row (CP-R83). The smallest nutrient excess in the model runs is 0.707 of today's, and in the archive's rounded phosphate and nitrate columns 0.702–0.703, at 173 Ma (CP-R219), so (b) changes none of them. Table 1's concentrations reproduce the archive's phosphate, 545 of 551 forward ages against 341, whether they enter the deficit or only the reported phosphate. The other columns slightly favour moles (CP-R140, R141; Phosphate against the archive). |
| R10, Δ_B's limit | (a) none | (b) a cap at 33‰ |
| R11, U, D, E and W | (c) the 5_14 forcing table both later implementations load, joined linearly between its whole-Ma rows ([`upstream/`](upstream/README.md)). A code-informed departure, adopted after Tier 3 (CP-R86): it matches Fig. 2 closely, with no uniform whole-Myr shift (CP-R88), has the printed W plateau of 0.750, and brings all 14 compared archive columns closer, 24 of all 26 (CP-R89). Its 600- and 550-Ma rows are equal, so U, D, W and E stay fixed through the spin-up while the Sun evolves. It is the best surviving version of the published forcings; whether it is exactly the 2004 input is open, since Daines describes removing missing entries and the file dates from 2013. | (a) Fig. 2's dash and dot vertices, joined linearly, with the modern anchor added (below): the paper-only reading, and the default at every freeze, where the frozen cases stay pinned to it. |
| R12, W's plateau in Fig. 2 | (a) as drawn, 0.744. R12 corrects the drawing, so it applies to R11(a) only: the table's plateau is 0.750 as tabulated, and combining (b) with the table raises an error (CP-R98). | (b) the text's 0.75 (p. 404), the table's value (CP-R87) |
| R13, B today | (a) eq. (1) as printed, B(0) = 0.997 | (b) rescaled to 1 today (p. 401) |
| R14, run 2's C:P law | (a) C:P = 1/[(1 − anox)/217 + anox/4340], LW1's eq. (19) (p. 240). It gives 217 under oxic water, 4340 under anoxic water and 250.3 today, as the prose of p. 412 assigns them. | (b) eq. (33) as printed, k_oxic·k_anoxic/[(1 − anox)·k_oxic + anox·k_anoxic]: 4340 oxic, 1186 today, 217 anoxic. At today's stocks it buries a fifth of today's organic P, adding 4.58 ocean P inventories per Myr. |
| R15, run 11 | (b) J = 0 in eq. (49), the land-plant term, as well as in eq. (46), the marine term. The text under eq. (49) gives land plants the marine O₂ dependence, and p. 427 describes removing the effect generally. A departure from Table 3, adopted after the Tier 1 scores (CP-R31, CP-R44): Fig. 8D's run 11 minus run 1, which cancels any shared isotope zero, misses by 0.0089‰ RMS under (b) and 0.192‰ under (a). | (a) J = 0 in eq. (46) only, as Table 3 says: the literal reading, and the default at the Tier 1 freeze. The frozen cases, and the supplement's rows computed before CP-R44, stay pinned to (a). Mass histories are run 1's under both. At 2 PAL the land δ¹³C differs by 5‰. |
| R17, low-oxygen rules | (b) organic carbon degassing times min(1, max(0, 10·o)), a taper below 0.1 PAL, in every run: both later codes' "O2copsecrashprevent". Both attribute it to the original. PALEOcopse.jl (`src/COPSE/ModelBergman2004.jl` at 4d9b7a6) says the "COPSE 5_14 C code (and Berman 2004)" use it. Daines's MATLAB code (7cd08f4) says 5_14 applies it "always", and its run-3 experiment notes "Bergman (2004) uses this", though the setting is commented out there. Both keep oxygen-independent degassing as their active 2004 default (`f_ocdeg: 'O2indep'`). A code-informed departure, adopted after Tier 3 (CP-R90): it lets run 3 survive, and it takes run 9's early-Paleozoic errors in O₂ from 0.019 to 0.0008 PAL and in δ¹³C from 0.022 to 0.0018‰ (Tier 3, the degassing taper). | Eq. (11) as printed (p. 408), degassing independent of O₂: the literal reading, and the default at every freeze, where the frozen cases stay pinned to it. Under it run 3 exhausts oxygen. (a) Daines's run-3 weathering, o/(o + 10⁻⁶) in place of 1 in eq. (22) and pyrite weathering: a named reading (CP-R78, R91). |
| R16, o″ in the Friend law | (a) 210,000·o, scaled like a″ = 280·a | (b) 10⁶·o/(o + k₁₆), eq. (6)'s mixing ratio. They agree at 1 PAL. |

Two further unprinted details of the Friend law: R = 8.314 J mol⁻¹ K⁻¹, and
V′npp is held at zero below the CO₂ compensation point. The law reproduces
the printed losses: cooling from 20 to 15 °C costs 27.9% of V at today's CO₂
and O₂ (printed, 28%), and 42% at ten times today's CO₂ (printed, "more than
40 percent at high pCO₂").

### Runs and controls

`RUNS` holds Table 3's runs 1–12 and the combination of runs 2 and 3. Run 2
uses R14(a); run 11 uses R15(b) (CP-R44), and the frozen Tier 1 cases keep
R15(a). Every run evolves the Sun through the spin-up, R4(b), since CP-R56,
starts from R8(c)'s isotopes since CP-R70, takes R9's deficit in moles
since CP-R82, takes its forcings from the 5_14 table, R11(c), since CP-R86,
tapers organic carbon degassing below 0.1 PAL, R17(b), since CP-R90, takes
R3(e)'s climate law since CP-R105 and R5(c)'s timing since CP-R120.
Every frozen case keeps R4(a), R8(a), concentrations, Fig. 2's forcings and
eq. (11) as printed.

**Run 3 exhausts oxygen (CP-R1), and the published run 3 did not.** Without
the √o dependence of oxidative weathering, oxygen falls to 10⁻⁶ PAL at
545.28 Ma, 4.7 Myr into the forward run; sulfate is then at 2.7 × 10⁻⁶ of
today's. Pyrite burial, which varies as 1/o, has drained the sulfate, and
with it the oxygen source that balanced a weathering sink no longer tied to
oxygen. Every declared reading that acts before 545 Ma does the same, between
544.1 and 545.3 Ma (R1(b) at 544.99, R4(b) at 544.41, both at 544.13). Under
the defaults from CP-R56 to CP-R85, R1(b) with R4(b), it stops at 544.13 Ma,
and with the table's forcings at 544.12 Ma (544.06 Ma under R3(e), the default
since CP-R105).
The run therefore has no results after 545 Ma, and the paper's "extremely
low pO₂ < 0.05 PAL in the early Paleozoic" (p. 417) is not a target it can
meet: an exhausted ocean–atmosphere would meet it trivially. Fig. 3A,
however, draws run 3 from 550 Ma to the present, low until land plants and
close to the baseline after them. The printed equations, read every declared
way, fail to reproduce a run the paper shows. The cause is unknown: a floor
or limiter in the original code, a different early state, or a misreading
here. It is a question for the later implementations, after the freeze.
Tier 3 found two low-oxygen rules in the later code that let it survive
(R17). Under R17(b), the default since CP-R90, run 3 completes, with O₂ never
below 0.016 PAL; its whole curve still misses Figs 3A and 9 (Tier 3, the
degassing taper).
Every other run, every reading tried, and every control completes.

**Controls** (`copse2004.controls`), each a forcing held fixed for the whole
run:
- all forcings held at their 550-Ma values, insolation included;
- all forcings held at their present values. Over 600 Myr no reservoir moves
  by more than 2 × 10⁻⁵ of its size under R13(b). Under R13(a), B(0) = 0.997
  is not the checked steady state, and the reservoirs settle up to 0.5% away
  (atmospheric CO₂);
- each of D, U, E, W, B and I held at its present value in turn. For I that
  is 1368 W m⁻²: insolation enters the climate in its own units (CP-R6);
- no land biota, E = W = 0;
- CP_land = 1 throughout, with E, W and fire still acting. This isolates
  what the imposed doubling adds to the Permo-Carboniferous peaks of coal
  burial and oxygen (CP-R7).

A held forcing is applied after the within-step selection, so it is the value
the integrator uses at every intermediate age (CP-R6; the build before review
let the evolving spin-up Sun and the linear interpolation overwrite a held
insolation).

**The spin-up leaves the model in motion (CP-R10).** The 50-Myr spin-up of
p. 400 is kept. At 550 Ma the baseline's reservoirs are still changing, per
Myr: sulfate −1.43%, calcium +1.07%, oxygen −0.87%, pyrite +0.22%, CO₂
−0.13%, gypsum −0.12%, nitrate −0.10%, organic carbon −0.09%, phosphate
−0.06% and carbonate +0.02%. Codex continued the 550-Ma forcings for another
50 Myr as a diagnostic: oxygen fell from 0.266 to 0.194 PAL, sulfate from
0.423 to 0.247 of today's, and calcium rose from 1.49 to 2.28. Early Paleozoic
results are therefore transients from the start, not steady states. These
rates were measured with the Sun held; with it evolving, R4(b), they are
nearly the same (sulfate −1.42%, calcium +1.06%, oxygen −0.90% per Myr), and
the table's forcings, R11(c), leave those digits unchanged.

### Fig. 2, read by drawing order (CP-R5)

SigmaPlot draws each curve as one left-to-right sweep in its own line style:
U (long dashes), D (dots), E (solid), W (medium dashes), then B (dash-dot).
The extractor splits the subpaths inside the frame wherever the pen returns
to the left edge, and names each sweep by its style alone. The first build
assigned points by their distance from eq. (1) and then reported that same
distance as a check on B. With the new extraction:
- two dots at 19.06 and 23.54 Ma belong to B, not D, which lowers D's
  interpolated value at 19 Ma by 0.0127;
- U's last dash, from 1.17 to 0.054 Ma, belongs to U, not W, which raises W
  near 2 Ma by 0.008;
- B, now classified independently, lies within 0.0021 of eq. (1);
- D, U, E and W all end at 0.054 Ma at 1.0005, and B at 1.17 Ma at 0.9972.

[`digitised/copse2004_fig2_forcings.csv`](digitised/copse2004_fig2_forcings.csv)
holds the observed vertices only. The model adds the modern anchor, every
forcing equal to 1 at 0 Ma (p. 401), and holds E and W to Table 2's 0–1. The
extracted ranges match Table 2: D 0.981–1.724 (printed 0.98–1.73) and U
0.528–1.167 (printed 0.53–1.17).

### Figs 3 and 5–9, extracted (CP-R8)

Figs 3 and 5–9 are vector line art like Fig. 2; Fig. 4 is a raster scan.
`copse2004_vector.PANELS` defines 14 panels and 47 named curves, held in
[`digitised/copse2004_figures.csv`](digitised/copse2004_figures.csv) as 19,339
observed points: dash vertices and dot centres, each mapped through its panel's
tick fit (residuals under 0.2 Myr). SigmaPlot draws each panel's curves in
legend order, each as one left-to-right sweep. A curve is therefore named by
its place in the drawing order. A test confirms every name independently
against the legend row in the same place: line width, grey level, dots between
dashes and dash length all match, for all 47. Two details of the drawing
mattered:
- Berner & Canfield's curve in Fig. 7A is drawn right to left. A run therefore
  ends wherever a stroke starts left of the previous stroke's start, or more
  than 20 pt from its end; consecutive strokes of one curve are never more than
  a dash gap apart.
- The same rule keeps Fig. 6's data markers out of run 8.

Where the paper draws the baseline more than once, the copies give the
reading precision:

| Quantity | Copies | Median RMS between copies | Largest difference |
|---|---|---|---|
| O₂ | Figs 3A, 3B, 3C | 0.0015 PAL | 0.010 PAL (Figs 3A and 3B, 344 Ma) |
| δ¹³C | Figs 8A–D | 0.005‰ | 0.07‰, at the steps near 350 and 290 Ma |
| Organic burial | Figs 7A and 7B | 0.013 × 10¹² mol/yr | 0.07 × 10¹² mol/yr (284 Ma) |

This reproduces Codex's 0.00153 and 0.0104 PAL at 344 Ma. Fig. 5 reproduces
its 14.060 °C (baseline minimum, 305 Ma), 15.506 °C (baseline at 0.05 Ma) and
13.507 °C (run 7's trough).

### The frozen comparison

[`copse2004_fidelity.py`](../../src/terra_prisca/carbon_cycle/copse2004_fidelity.py)
holds the rules. The commit that adds this section is the freeze, and its
hash is on board thread 201. No score was computed before it, and no later
implementation has been read.

**Figure targets.** Each curve is compared with the model quantity it plots:

| Panel | Model quantity | Curves |
|---|---|---|
| Figs 3A, 3B, 3C | O₂ (PAL) | runs 1, 2, 9, 3; runs 1, 4, 5; runs 1, 7, 6 (from 350 Ma) |
| Fig. 5 | T (°C) | runs 1, 7, 9 |
| Fig. 6A | PO₄ = 2.2·P and NO₃ = 30.9·N, µmol/kg (Table 1; NO₃ on the right-hand axis) | runs 1, 2 |
| Fig. 6B | SO₄ = 28.6·S, mmol/kg (Table 1) | runs 1, 2, 8 |
| Fig. 6C | Ca = 10·CAL, mmol/kg (Table 1) | runs 1, 2, 8 |
| Fig. 7A | organic burial, locb + mocb, 10¹² mol/yr | runs 1, 7, 2 |
| Fig. 7B | total, marine (mocb) and land (locb) burial | run 1 |
| Figs 8A–D | δ¹³C of newly buried marine carbonate | runs 1, 2, 3; 1, 7, 6; 1, 9, 8; 1, 11, 10 |
| Fig. 9 | δ³⁴S of sulfate | runs 1, 2, 3, 12, 8 |

- **Residuals.** Model minus figure, at each observed point, with the model
  joined linearly between whole Ma.
- **Points left out.** A point on the top or bottom edge of a frame, where the
  curve may be clipped, is dropped; land burial's zeros are kept. Under R7(a),
  Fig. 7B's total and land burial and Fig. 7A's baseline are masked within
  5 Myr of 355, 345, 290 and 280 Ma (CP-R7); the rest is conditional on R7(a).
  A run that stopped is scored only at ages before it stopped.
- **Supports.** The curves R7(a) was calibrated on are scored twice in every
  case, on the masked and on the full support, so that cases compare like with
  like. Under R7(a) the full support is labelled "calibrated on".
- **Verdict.** A curve is "within drawing precision" if its RMS residual is
  at most twice the precision. That is the repeat spread above, or half a
  point of the axis where the paper draws a curve once. Otherwise the numbers
  stand alone, with the RMS also given as a fraction of the curve's plotted
  range; no further grade is applied.
- **Physical domain.** The only domain frozen is that no reservoir is
  exhausted. A run that falls below 10⁻⁶ of a present size stops, and is
  scored only before it stopped.
- **Isotopes.** The RMS after removing the mean residual is reported beside
  the absolute RMS (CP-R11).

**Printed values.** There are 35 checks. Each is a statistic of a model
quantity over a window of GTS 2004 (Gradstein et al. 2004), and is checked
at the precision it is printed to: the model agrees if it rounds to the
printed value. For "~1.4 PAL" that is [1.35, 1.45); for "~300 Ma", [250,
350). A printed range "a to b" asks that the model's extremes fall within a
and b at the same precision. Stated inequalities ("< 0.05 PAL") are checked
as stated. Temperature anomalies are taken against the run's own 0-Ma value
(CP-R9). The Early Paleozoic window runs from the model's 550 Ma to the end
of the Ordovician (443.7 Ma). Where the paper also draws the curve, the same
statistic is taken from its figure and reported beside the model's. The paper
is not always consistent with itself here. Before the freeze, the figures were
run through these checks as a test of the windows and intervals. They fail 6
of the 26 checks that have a figure:
- the Early Paleozoic mean O₂ is 0.227 PAL against "~0.25";
- O₂ after 350 Ma peaks at 1.553 PAL (the Cretaceous peak, printed as
  "~1.55"), above the "~1 to 1.5" printed for the same interval;
- run 1's δ³⁴S minimum falls at 304 Ma, outside the Early Permian, as the
  frozen rule reads it: it takes the oldest of tied ages. The drawn minimum is
  flat from 304.1 to 295.9 Ma and overlaps the Early Permian (CP-R25, CP-R47;
  below);
- run 7's Cretaceous peak is 1.840 PAL against "~1.85";
- run 9's minimum after 251 Ma is 1.099 PAL against "> 1.1";
- run 12's δ³⁴S amplitude is 10.8‰ against "~9".

The windows and intervals were kept as declared, not fitted to the figures.
Where the figure fails its printed value, only the model-against-figure
difference is informative.

| Run | Checks |
|---|---|
| 1 | O₂: Early Paleozoic mean ~0.25, range ~1 to 1.5 after 350 Ma, Permo-Carboniferous peak ~1.4, Cretaceous peak ~1.55, 1.08 today. CO₂: ~14 to 18 in the Early Paleozoic, Permo-Carboniferous minimum ~3.0 at ~300 Ma, 1 to 5 after 300 Ma. T: minimum 1.4 K below present. Sulfate below half of today's in the Early Paleozoic. Ca peak 2 to 3.5 times today's, ca. 400 Ma. δ³⁴S drop ~20‰ with land plants, minimum in the Early Permian. |
| 2 | O₂ 0.5 to 0.6 in the Early Paleozoic; Ca peak ~2 times today's |
| 2+3 | O₂ 0.4 to 0.5 in the Early Paleozoic; both peaks above run 1's, under the same R1 reading |
| 3 | O₂ < 0.05 in the Early Paleozoic |
| 4 | O₂ up to ~2 after 145.5 Ma |
| 6 | peaks 1.17 and 1.27; 1.0 today |
| 7 | peaks ~1.6 and ~1.85; 1.22 today; CO₂ minimum ~2.7; T minimum 2 K below present |
| 9 | O₂ < 0.1 early, peak > 1.6, > 1.1 after 251 Ma; CO₂ minimum ~4.0 |
| 12 | δ³⁴S amplitude ~9‰ |

**Cases.** Run 1 is scored under the defaults and under each single
alternative reading: R1(b), R3(a), (a′), (c) and (d), R4(b), R5(b), R7(b),
R8(b), R9(b), R10(b), R12(b) and R13(b). The ten nulls and controls are scored
against run 1's targets. Each variant run is scored under the defaults and
under R1(b), with R14(b) also for runs 2 and 2+3, R15(b) for run 11 and R16(b)
for runs 4 and 5.

**Deferred.** Fig. 4, the pCO₂ panel, is a raster scan and is not part of
this freeze. The printed pCO₂ values are. Fig. 4 was traced and frozen on its
own; see below.

### Tier 1 results

Scored on the freeze commit (`fe6b273`, board message 4090), with no change to
the rules. The scores are in
[`copse2004_scores/`](copse2004_scores/): `figure_scores.csv`,
`printed_scores.csv` and `run1_residuals.csv`.
[`figures/copse2004_summary.png`](figures/copse2004_summary.png) sets run 1
beside the paper's own drawing of it. It is the Tier 1 comparison: run 1 under
the readings scored at the freeze, under both R1 laws, not under today's
defaults.

![COPSE run 1 against the paper's figures](figures/copse2004_summary.png)

**For runs 1, 2 and 6–9, the model reproduces the paper's figures once the
anoxic fraction is read as a quotient, R1(b).** R1(b) has since become the
reconstruction default (CP-R24, `cad3f55`). The frozen cases keep their
names, so here "run 1" is R1(a) and "run 1 R1(b)" the quotient. The
exceptions are:
- run 3, which is not reproduced;
- the levels of runs 4 and 5;
- total organic burial;
- δ¹³C.

Under R1(b), run 1 is within drawing precision for 8 of these 11 curves; under
R1(a), for 3:

| Curve | R1(a), as printed | R1(b), quotient | Drawing precision | Frozen verdict under R1(b) |
|---|---|---|---|---|
| O₂, Fig. 3A (PAL) | 0.019 | 0.0031 | 0.0015 | beyond, by 2% (0.00311 against 2 × 0.00153) |
| T, Fig. 5 (°C) | 0.085 | 0.034 | 0.026 | within |
| PO₄, Fig. 6A (µmol/kg) | 0.088 | 0.0041 | 0.0061 | within |
| NO₃, Fig. 6A (µmol/kg) | 0.51 | 0.060 | 0.098 | within |
| SO₄, Fig. 6B (mmol/kg) | 0.059 | 0.029 | 0.098 | within (also under R1(a)) |
| Ca, Fig. 6C (mmol/kg) | 0.082 | 0.044 | 0.089 | within (also under R1(a)) |
| Organic burial, Fig. 7B, masked (10¹² mol/yr) | 0.077 | 0.042 | 0.013 | beyond |
| Marine burial, Fig. 7B | 0.12 | 0.017 | 0.023 | within |
| Land burial, Fig. 7B, masked | 0.078 | 0.045 | 0.023 | within |
| δ¹³C, Fig. 8A (‰) | 0.26 | 0.27 | 0.005 | beyond |
| δ³⁴S, Fig. 9 (‰) | 0.088 | 0.043 | 0.11 | within (also under R1(a)) |

The table gives RMS residuals at every drawn vertex, the frozen rule. The
precision is the spread between the paper's own copies, or half a point of
the axis. The diagnostics below were computed after the freeze, in answer to
the reviews (CP-R24 to CP-R53). They are in
[`copse2004_scores/supplement.csv`](copse2004_scores/supplement.csv), and they
change no frozen score.

- **O₂ under R1(b)** (CP-R29).
  - **The verdict depends on the sampling.** On the frozen rule the O₂ RMS
    misses twice the redraw spread by 2% (0.00311 against 0.00306 PAL).
    Sampled at every whole Ma, as the redraw spread itself is, Fig. 3A gives
    0.00293 PAL, which is within, and the tally becomes 9 of 11. Figs 3B and
    3C stay just beyond (0.00322 and 0.00319).
  - **The spread itself moves.** Measured on the ages all three copies share
    (1–349 Ma), the redraw spread is 0.00164 PAL. The drawing cannot resolve
    a 2% excess.
  - **The residuals.** The mean residual is 0.0001 PAL. The largest, 0.016
    PAL, falls at 281 Ma, the end of R7(a)'s inferred ramp.
- **What the quotient gains.** In the frozen scores it improves phosphate
  21.8-fold (0.0885 to 0.0041 µmol/kg), nitrate 8.5-fold (0.512 to
  0.060 µmol/kg) and O₂ 6.1-fold.
- **Why the product departs** (CP-R39).
  - **Over 330–150 Ma** (181 whole Ma), the product's own trajectory has newp′
    0.772–0.894 and an anoxic fraction of 0–0.255, oxic at 20 of the ages.
    The quotient's has newp′ 0.730–0.893 and no anoxia at any age.
  - **The paper says so.** P. 417 says that in run 2 "higher pO₂ levels
    result in anoxia disappearing from the oceans ... between 300 to 200
    MaBP". Run 2's largest anoxic fraction over 300–200 Ma is 0 under R1(b)
    and 0.195 under R1(a).
  - **Codex's test on the paper's own curves** (CP-R24) is independent of
    this model. Fig. 6A's nutrients, Fig. 3A's O₂ and the Table 1 nitrogen
    budget imply a mean anoxic fraction of 0.002 (run 1) and −0.0003 (run 2)
    over 300–200 Ma. On those same states the quotient predicts none, and
    the product 0.19 and 0.21.
- **Total organic burial** is largest near the CP_land ramps, whose dates and
  shape are inferred (R7).
- **δ¹³C** (CP-R30).
  - **Run 1.** Under R1(b) its Fig. 8A residual averages −0.274‰ and ranges
    from −0.427 to −0.072‰. With the mean removed, 0.031‰ remains, three
    times twice the redraw spread (0.0106‰). Of that squared error, 88% falls
    in the two coal-ramp intervals (within 5 Myr of the CP_land ramps);
    outside them 0.0115‰ remains.
  - **The other runs.** Runs 2 and 6–9 behave alike: 0.047–0.067‰ with the
    mean removed, 86–98% of it in the ramps. Runs 10 and 11 keep larger
    time-varying residuals: 0.165 and 0.207‰ with the mean removed, run 11
    under R15(a). Under R15(b), its default since CP-R44, run 11 joins the
    others: 0.051‰ with the mean removed, 94% of it in the ramps.
  - **So the offset is not constant.** A shared isotope zero point could
    explain a common level, not these. Whether the archive is the published
    run will be tested on several quantities, not on a mean offset (Tier 2).
    δ³⁴S shows no such offset. Tier 2 found the archive, the published run,
    at Fig. 8A's level: the offset is the reconstruction's, and it forms in
    the spin-up (Tier 2 results).

The quotient is the form of LW1 (eq. 2) and LW2 (Table 2), and the sign of
COPSE's own Fig. 1A. It is also the form the paper's own curves need. Table 5
and the prose of p. 412 both describe the product, so the evidence identifies
the calculation behind the published figures, not a printing error (CP-R24).
R1(b) is the reconstruction default; R1(a) is kept as the literal reading.

**The variant runs**, under R1(b):
- **Run 2** needs both R1(b) and R14(a), LW1's C:P law.
  - **With both**, it is within drawing precision for phosphate, nitrate,
    sulfate, calcium and δ³⁴S, with O₂ at 0.0034 PAL RMS, and both its printed
    values agree.
  - **Crossing the two readings** (CP-R41). O₂ misses by 0.823 PAL with R1(b)
    and eq. (33) as printed, by 0.063 PAL with R1(a) and R14(a), and by 0.832
    PAL with R1(a) and eq. (33). Runs 2+3 exhaust oxygen under eq. (33)
    with either law: at 548.2 Ma under R1(b) and 546.3 Ma under R1(a). This
    confirms R14(a).
- **Runs 6, 7, 8 and 9** lie within or close to drawing precision.
  - **Levels.** O₂ RMS is 0.0025, 0.0051 and 0.0078 PAL for runs 6, 7 and 9.
    Fig. 5's runs 7 and 9 are within precision, and so are run 8's sulfate,
    calcium and δ³⁴S.
  - **The fire experiments' responses** are recovered almost exactly
    (CP-R36). The change from run 1 to run 6 in Fig. 3C is matched to 0.0019
    PAL RMS, where no response would miss by 0.170. The change to run 7 is
    matched to 0.0021 PAL, against 0.185.
- **Runs 4 and 5**, the Friend law: their difference is recovered, their
  levels are not (CP-R36).
  - **The difference.** The change from run 4 to run 5, which removes the
    temperature dependence, is matched to 0.0077 PAL RMS, where identical
    histories would miss by 0.151.
  - **The levels.** They miss by 0.034 and 0.027 PAL RMS, and by 0.027 and
    0.022 outside the coal ramps, so the error reaches beyond the 343-Ma
    peaks.
  - **The common error is unexplained.** R16(b) is worse.
- **Run 10** (CP-R32, CP-R51). Its difference from run 1 in Fig. 8D misses by
  0.108‰ RMS. Of that squared error, 99.5% sits at the three aragonite switch
  ages printed on p. 426, one recorded sample each: +1.71‰ at 335 Ma, +0.46‰ at
  180 Ma and +1.78‰ at 30 Ma. At the other 546 ages the miss is 0.008‰.
  - **How the model assigns the switches.** R5(a), the default then, holds the
    forcings at each Myr's older end, but the aragonite selector reads the
    solver's continuous
    age, and the intervals include both ends. So the record at exactly 335,
    180 and 30 Ma is aragonite, while the Myr from 336 to 335 Ma, the Myr
    from 31 to 30 Ma and the Myr from 180 to 179 Ma are integrated as
    calcite.
  - **At 335 and 30 Ma** the record is the first aragonite sample, taken on a
    reservoir still settled to calcite, and the model's value jumps to 4.63‰
    and 2.88‰ there. The figure shows no such jump. A jump in one recorded
    sample does not show a whole Myr at that value. One Myr later, at 334 Ma,
    run 10 minus run 1 is 0.686‰ in the figure and 0.718‰ in the model; at
    333 Ma both round to 0.49‰ (0.4926 and 0.4905).
  - **At 180 Ma** the model's record is still aragonite, and the figure has
    already returned. The figure's 180-Ma contrast, −0.195‰, is the model's
    at 179 Ma.
  - **What follows.** Boundary handling is strongly implicated, but the
    reconstruction cannot establish how the original solver or plotting code
    assigned the boundaries. The faithful solver is unchanged.
- **Run 11** (CP-R31). Fig. 8D's run 11 minus run 1, which cancels any shared
  isotope zero, separates R15's readings.
  - **R15(a)**, J = 0 in the marine term only (Table 3): 0.192‰ RMS.
  - **R15(b)**, J = 0 on land as well (the text of p. 427): 0.0089‰ RMS.
  - **No response at all** would miss by 0.552‰.
  - **At 290 Ma** the two readings miss by +0.479 and +0.002‰.

  R15(b) is now run 11's reconstruction default (CP-R44), with R15(a) kept as
  the literal Table 3 reading. The frozen case list tried R15(b) only under
  R1(a).
- **Run 3** is not reproduced (above): it is scored only before 545.3 Ma.

**Printed values.** The frozen count stands: under the frozen rules the
paper's vector figures fail 6 of the 26 printed checks they cover; Fig. 4
covers six more (CP-R226). They are not six contradictions (CP-R28):

| Check | Printed | Figure | What the difference is |
|---|---|---|---|
| 1.1 | early Paleozoic pO₂ ~0.25 PAL | mean 0.227 over 550–443.7 Ma; the drawn curve runs from 0.198 to 0.269, median 0.229 | depends on the statistic: a typical value near 0.25 lies inside the drawn range, and the mean misses |
| 1.2 | ~1 to 1.5 PAL from ~350 Ma | maximum 1.553 | depends on the cutoff: 0.0034 beyond 1.55, and the same paragraph gives the Cretaceous peak as ~1.55 |
| 1.15 | δ³⁴S minimum in the Early Permian | a flat minimum from 304.1 to 295.9 Ma (10.80‰) | an artefact of the frozen rule, which took the oldest tied age (CP-R25); the drawn minimum overlaps the Early Permian (299–270.6 Ma) and agrees. The archive's minimum ties at 301 and 300 Ma (10.77‰), 1–2 Myr before the Early Permian on GTS 2004: a nominal difference between the file and the period, finer than Fig. 9 resolves (CP-R60). |
| 7.2 | run 7's Cretaceous peak ~1.85 PAL | 1.83992, the top two drawn vertices (95.02 and 94.07 Ma) | a small discrepancy between the drawing and the rounding, which the drawing resolves: 0.0101 below the nominal 1.85 and 0.0051 below the rounding bound, 1.845 (CP-R46) |
| 9.3 | run 9 > 1.1 PAL to the present | 1.0995 at 0 Ma | unresolved at drawing precision: 0.0005 below, a third of the redraw spread; the penultimate whole Ma is above 1.1 |
| 12.1 | run 12's amplitude, the smallest, ~9‰ | 10.82‰ (10.61 to 21.43) | a ranking error: run 8's drawn amplitude is smaller, 9.78‰, so "the smallest" reverses their order at any reporting precision. The magnitude misses too (CP-R26, CP-R46). |

- **The model follows the figure on five scalar summaries**, within 0.01 in
  the check's units under R1(b): 1.1 0.2265 against 0.2271, 1.2's maximum
  1.553 against 1.553, 7.2 1.838 against 1.840, 9.3 1.098 against 1.0995,
  and 12.1 10.81 against 10.82‰. Two quantities in these checks differ by
  more (CP-R47): 1.2's low endpoint, 0.7469 against 0.7578 PAL, and 1.15's
  minimum level, 10.782 against 10.803‰. The age of that minimum, 300 Ma,
  falls inside the drawn plateau.
- **Two nominal misses of the model where the figure passes**, both
  unresolved by their drawings (CP-R47).
  - **6.1**, run 6's Permo-Carboniferous peak, 1.1753 PAL against "1.17": the
    model is 0.0003 past the rounding bound, unresolved at drawing precision.
    The figure's peak is 1.1739, but Fig. 3C covers only 350–251 Ma of the
    359.2–251 Ma window. The model's peak is at 289 Ma either way. These are
    Tier 1's readings. Under the defaults since CP-R105 the peak is 1.176 PAL
    with R5(a) and 1.174 with R5(c), which crosses the 1.175 bound, so the
    check agrees under today's defaults (CP-R122).
  - **1.15**, once ties count: the model's minimum is a single whole Ma,
    300 Ma (10.78‰), one Myr older than the Early Permian. It falls inside
    the drawn plateau (304.1–295.9 Ma), and at 299 Ma the model is only
    0.0026‰ higher, against Fig. 9's half-point precision of 0.109‰.
    The archive's minimum ties at 301 and 300 Ma, so the model agrees with
    the file. The file's own minimum is 1–2 Myr before the period, a nominal
    difference finer than the drawing resolves (CP-R60).

  Run 3 is apart from these: it cannot be scored over its full window,
  because its oxygen is exhausted at 544.99 Ma.
- **Incomplete figure support** (CP-R27). Four comparisons are incomplete,
  because the figure does not reach every age the statistic uses:
  - **4.1:** run 4 ends at 2.3 Ma; on the drawn part, the figure's peak is
    2.024 PAL at 94 Ma and the model's 2.028 at 93 Ma.
  - **6.1 and 7.1:** Fig. 3C starts at 350 Ma. On the drawn interval run 7's
    peak is 1.615 in the figure and 1.617 in the model, both at 288 Ma.
  - **7.5:** Fig. 5's run 7 ends at 3.41 Ma, at 15.72 °C, and its published
    trough is 13.51 °C at about 304 Ma. The frozen figure statistic, −2.21 °C,
    carried that last dash forward to the present. Against run 1's drawn
    present (15.51 °C) the trough is 2.00 °C colder. The model's own anomaly
    is −2.08 °C, inside "2 °C below present".
- **Windows** (CP-R34). The frozen early Paleozoic window ends at 443.7 Ma,
  the end of the Ordovician. The text's "Early Paleozoic" and "before vascular
  plants" admit other ends.
  - **Run 9's "< 0.1 PAL"** reverses with the window. To 466 Ma, where Fig.
    2's E begins to rise, the figure's maximum is 0.093 and the model's 0.078.
    To 443.7 Ma they are 0.097 and 0.083; to 416 Ma, 0.113 and 0.113.
  - **Run 3's drawn maximum** goes from 0.047 to 0.051 PAL across the last two
    windows.
  - **Run 1's mean** barely moves (0.227 to 0.226), and the choice of anoxia
    law does not depend on the window.
- **Discrimination** (CP-R35). Some passed checks discriminate little.
  - **1.8**, "~300 Ma", read as 250–350: every frozen null passes it,
    holding everything at 550 Ma and at present only at the window's edge,
    251 Ma. The model's trough is at 303 Ma under either law.
  - **1.9**, "1 to 5 PAL": seven nulls pass, the nearly flat
    present-forcing null among them at 0.995 PAL.
  - **1.13:** calcium peaks at 401 Ma in both model and figure ("ca. 400").
  - **Strictness.** The frozen rule counted equality as passing "> 1.1",
    "> 1.6" and "above the baseline". No scored value sits on a bound, so
    strict inequalities change no verdict.
- **The two falls** (CP-R42).
  - **δ³⁴S (check 1.14).** The fall is 24.6‰ from the 550–400 Ma high to the
    trough, 21.0‰ from E's rise at 466 Ma, and 20.0‰ from 443.7 Ma. The
    last two match p. 427's "~20 permil with the advent of land plants".
  - **pCO₂**, which p. 420 says falls by an order of magnitude, falls by a
    factor of 5.71 in the model (17.29/3.028) and 5.66 in Fig. 4. The
    printed levels imply 4.7 to 6.

**The other readings**, each tried alone on run 1 under R1(a) in the frozen
scores:
- **R3**, the amendment to 15 °C: its five forms' scores against Fig. 5 differ
  by only 0.006 °C RMS (0.079–0.085). That is a difference of scores, not of
  curves (CP-R38): the curves themselves lie up to 0.024 °C RMS and 0.039 °C
  at one vertex apart (the same under R1(b)). That is still below half a point
  of Fig. 5's axis, 0.026 °C. Fig. 5 cannot choose among them; Fig. 4
  separates them a little (Fig. 4 results).
- **R9(b) and R10(b)** change nothing: no run is in nitrate surplus, and Δ_B
  never reaches 33‰ in run 1. **R4(b)** changes Fig. 9's δ³⁴S RMS by 0.0022‰
  (0.0878 to 0.0857), and the rest by less.
- **R5(b)**, forcings linear within each Myr, is slightly better on δ¹³C in
  all four Fig. 8 panels (Fig. 8A 0.2584 to 0.2547‰), on Fig. 6A's phosphate
  (0.08849 to 0.08840) and on the burial curves' full supports. It is slightly
  worse on calcium, δ³⁴S, nitrate, marine burial, temperature and sulfate,
  by at most 0.052 mmol/kg (calcium).
- **R7(b)**, the GTS step for CP_land, is far worse (O₂ RMS 0.10 PAL, sulfate
  0.86 mmol/kg). R7(a) is preferred, but it was calibrated on Fig. 7B. Fig. 4,
  held out when R7(a)'s dates were read, favours R7(a)'s shorter interval over
  R7(b). It does not identify the ramps' shape or their four dates (Fig. 4
  results, CP-R45).
- **R8(b)**, the source isotopes, is far worse on the isotopes' level (δ¹³C
  0.95‰, δ³⁴S 1.08‰ RMS). On shape the two are close: δ¹³C 0.048 against
  0.041‰, and δ³⁴S 0.115 against 0.087‰, with each curve's mean offset
  removed. R8(a)'s advantage is in the level, which it took from the archive.
- **R12(b)**, W's plateau at the text's 0.75, fits Fig. 5 slightly better
  (0.074 °C) and the rest about equally. **R13(b)**, B rescaled, is slightly
  worse.
- **The nulls** (CP-R33). One null beats the baseline anywhere.
  - **Holding B at its present value** beats it on the absolute level of
    δ¹³C, in all four Fig. 8 panels: in Fig. 8A, 0.2015 against 0.2584‰
    under R1(a), and 0.2049 against 0.2753‰ under R1(b).
  - **On every other primary curve**, under either law, every null is worse.
  - **With each curve's mean removed**, the baseline is far closer (0.031
    against 0.205‰ under R1(b)). The baseline recovers δ¹³C's variation; the
    held-B null only sits at a level nearer the drawing.
  - **Elsewhere, holding W at present costs least** (O₂ 0.027 PAL and
    sulfate 0.48 mmol/kg RMS under R1(a)). The other nulls are 16 to 350
    times worse on sulfate.

### Fig. 4, traced and frozen

Fig. 4 (p. 420) is the paper's one raster figure: a 300-ppi greyscale scan of
the pCO₂ of runs 1, 7 and 9 among proxies and Berner's GEOCARB curve.
[`copse2004_raster.py`](../../src/terra_prisca/carbon_cycle/copse2004_raster.py)
traces it from the PDF's own image stream (SHA-256 `cc1a396a…`), and
[`copse2004_fig4.py`](../../src/terra_prisca/carbon_cycle/copse2004_fig4.py)
holds the comparison rules. The trace and the rules were committed before any
model pCO₂ series was set beside the trace; the commit's hash is on board
thread 201.

**The trace**
([`digitised/copse2004_fig4.csv`](digitised/copse2004_fig4.csv), with its
calibration record):
- **Axes.** The frame is a box. Its seven value ticks and six age ticks point
  outward and fit linearly with residuals of at most 0.45 px. The left frame
  falls at 550.0 Ma and the right one at the present.
- **Thick strokes.** The legend draws runs 1, 7 and 9 5–6 px thick and Ekart's
  curve 3 px; Berner's dots, the error bars and the open markers are thinner
  still. Opening the ink mask (density ≥ 128) with a 5-px disk keeps the thick
  strokes and the filled markers. A zone around each marker, and around strokes
  piled on one another, is obscured.
- **Run 1**, the solid curve, is the one thick stroke in every column; a
  Viterbi path follows it. Of its 1,287 columns, 569 are clean, 26 crossed by
  a thin line, 76 merged with another COPSE curve, 271 obscured, and 345
  ambiguous: they lie in stretches between merges too short to rule out a
  dash. The clean stretches are 549–441, 437–419, 339–253 (with short
  breaks) and 226–190 Ma. The fall from 440 to 340 Ma and the last 190 Myr,
  where the three runs lie on one another among the proxies, are not read.
- **Runs 7 and 9** are dashed. The 17 dashes that touch nothing else are
  assigned by their side of run 1: 11 to run 9 (550–171 Ma) and 6 to run 7
  (328–47 Ma). Their lengths match the legend's 37 and 29 px, except one
  37.8-px dash below run 1 at 322 Ma, which the blind trace also reads as
  run 7. Dots and fragments are not read.
- **Steep points**, where the value changes by more than 1 px per px of age,
  are scored apart. There an age error of half a point moves the value by more
  than half a point. They are 165 of run 1's 569 points, 9 of run 7's 166 and
  61 of run 9's 357.

**Reading precision.**
- **A blind second trace.** Codex (GPT-6.2 sol, through the delegate
  wrapper) traced the figure every 5 Ma, from a folder holding only the PDF:
  [`codex_copse2004_fig4.json`](digitised/codex_copse2004_fig4.json), with
  its prompt beside it. The prompt forbade reading anything else. Its
  command log (21 commands) shows only the PDF and the project's Python, which
  the committed prompt names without its path. On the primary support the two
  agree:
  - run 1: −0.7 ± 3.6 ppmv (RMS 3.7 ppmv over 35 ages);
  - run 7: RMS 2.8 ppmv (11 ages);
  - run 9: RMS 6.4 ppmv (24 ages; the largest difference is 28 ppmv, at a dash end).

  Its tick fits match mine to 0.03 px. Where I marked run 1 ambiguous at
  160–150 Ma, the blind trace reads it 58–73 ppmv higher: my path had run along
  a run-7 dash there, and the ambiguity rule had excluded it.

  These shared ages check where the ink lies, not which curve it belongs to:
  the blind trace marks 27 of run 1's 35 as merged, where the runs share ink
  (CP-R43). Its own clean readings make a second, independent support: 22 ages
  for run 1, 11 of them younger than 190 Ma and so outside this trace's run-1
  support; 37 for run 7; and 75 for run 9.
- **Threshold.** At density thresholds of 160 and 96 the points move by
  1.6–1.75 ppmv RMS. At 96, a thickened thin line is taken for a run-7 dash,
  so the threshold is held at 128.
- Both are well inside half a point of the axis, 13.47 ppmv (0.048 PAL). That
  is the precision the Tier 1 rule gives a panel drawn once.

**The rules.**
- **Residuals.** Each traced point is compared with the model's pCO₂,
  280 ppmv × A (the caption's PAL), joined linearly between whole Ma.
  Residuals are model minus figure.
- **Supports.** The primary support is run 1's clean points and the dash
  points of runs 7 and 9, steep ones excluded. Steep points are scored apart.
- **Verdict.** A curve is within drawing precision when its RMS residual is at
  most twice 13.47 ppmv. A run that stops is scored only before it stopped.
- **Cases**, 25 in all:
  - on the reconstruction default, R1(b): runs 1, 7 and 9;
  - run 1 under each other single reading that can move pCO₂: R3(a), (a′),
    (c) and (d), R4(b), R5(b), R7(b), R12(b) and R13(b);
  - the ten nulls, against run 1's targets;
  - under R1(a), the printed product: runs 1, 7 and 9.

  R8 and R10 act only on the isotopes, and R9(b) acts in no run, so they are
  not cases. (Checked after scoring: they change A by at most 3 × 10⁻⁹ PAL.)
- **Printed values** (supplementary, because the Tier 1 checks of the model
  stand as scored). The six printed pCO₂ checks are taken from the figure on
  its scored points alone, never across a gap.
  - The support is complete when points lie within 1 Myr of both ends of the
    window and no gap inside it exceeds 5 Myr.
  - An extremum's age is the span of point ages within 1 px of the extremum
    (CP-R25), and it agrees when the span overlaps the interval.
  - Inequalities are strict (CP-R35).
  - The model's statistic on the same ages stands beside the figure's, and
    the model's own over the whole window beside both (CP-R27).

**The figure against its printed values**, from the trace alone:

| Check | Printed (p. 420–421) | Figure | Support | Figure verdict |
|---|---|---|---|---|
| 1.6 | pCO₂ ~14 to 18 PAL in the Early Paleozoic | 15.36 to 17.27 PAL | complete | agrees |
| 1.7 | a Permo-Carboniferous minimum of ~3.0 PAL | 3.051 PAL, at 305–300 Ma | incomplete (the foot of the fall is not read) | differs, by 0.001 PAL (0.3 ppmv); unresolved at drawing precision (CP-R48). The archive's minimum, 3.054 PAL, is consistent with both calibrations (CP-R59). |
| 1.8 | that minimum at ~300 Ma | 305–300 Ma | incomplete | agrees |
| 1.9 | 1 to 5 PAL from 300 Ma | 2.51 to 4.18 PAL over 299–190 Ma | incomplete (nothing after 190 Ma) | agrees |
| 7.4 | run 7's minimum ~2.7 PAL | 2.705 PAL, at 303.6–303.2 Ma | incomplete | agrees |
| 9.4 | run 9's minimum ~4.0 PAL | 4.125 PAL, the minimum on the long dashes, at 307–305 Ma | incomplete: the trough falls between the dashes | differs, by 0.075 PAL; a dot at 4.080 PAL bounds the minimum from above (CP-R49) |

The figure's early Paleozoic maximum is 5.66 times its Permo-Carboniferous
minimum. P. 420 calls the fall "an order of magnitude" (CP-R42).

**Seen before this freeze.**
- **Model pCO₂ statistics.** The Tier 1 printed checks 1.6–1.9, 7.4 and 9.4
  for all 53 frozen cases are in `printed_scores.csv`: run 1's early range,
  its Permo-Carboniferous minimum and that minimum's age, its later range, and
  the minima of runs 7 and 9, under both R1 readings.
- **Codex's figures.** CP-R35 and CP-R42 quote run 1's 303-Ma trough and
  17.29/3.028 under R1(b).
- **While debugging.** CO₂ at 550 and 300 Ma.
- **Not done.** No model pCO₂ series was compared with the trace, plotted
  against it, or printed while tracing. The trace was checked against the scan
  (overlays kept outside the repository), the legend and the blind trace only.

### Fig. 4 results

Scored on the Fig. 4 freeze (`7254bb1`, board message 4113), with no change to
the rules: [`copse2004_scores/fig4_scores.csv`](copse2004_scores/fig4_scores.csv)
and [`fig4_printed.csv`](copse2004_scores/fig4_printed.csv). Codex regenerated
the trace, its calibration and both score tables from the PDF and `7254bb1`;
all four matched byte for byte (CP-R43).

**All three runs are within drawing precision under the reconstruction
default.** RMS residuals on the primary support (precision 13.47 ppmv; within
means at most 26.9):

| Curve | Points | R1(b), the default | R1(a), the product |
|---|---|---|---|
| run 1 | 404 | 10.4 ppmv (0.037 PAL), mean −5.1 | 13.1 ppmv (0.047 PAL), mean +1.8 |
| run 7 | 157 | 9.1 ppmv (0.032 PAL), mean −3.5 | 6.4 ppmv (0.023 PAL), mean +1.2 |
| run 9 | 296 | 13.6 ppmv (0.049 PAL), mean −4.5 | 15.8 ppmv (0.056 PAL), mean −0.9 |

- **Steep points.** On the steep points scored apart, the RMS is 9.8, 8.3 and
  11.9 ppmv under R1(b), and 8.2, 10.5 and 11.5 ppmv under R1(a).
- **A second support** (CP-R43, after the freeze). On the blind trace's own
  clean readings the default misses by 8.7, 8.6 and 13.8 ppmv for runs 1, 7
  and 9, and the printed product by 15.2, 10.1 and 14.5: all within. The
  verdict holds on the readable parts of the curves, read independently.
- **The start** (CP-R50). At the left frame (549.15 Ma) the residual is
  −43.9 ppmv for run 1 and −51.7 ppmv for run 9, the largest among the three
  default runs. By 547.0 Ma both are −33.8 and −33.5 ppmv.
  - **Not the trace.** The frame cuts the stroke in the first two columns, but
    the full-height columns after them miss alike. The model starts low: a
    level difference over its first few Myr.
  - **The spin-up.** R4(b), the Sun evolving during the spin-up, raises the
    model by 33 ppmv at 550 Ma. That is a diagnostic, not a change of
    reading.
- **The anoxia laws.** Fig. 4 does not separate them: both are within
  precision, R1(b) slightly closer on runs 1 and 9 and R1(a) on run 7. The
  nutrients of Fig. 6A are what separate them.
- **The responses** (CP-R52, after the freeze). Subtracting run 1 from run 7,
  and from run 9, at the same columns cancels what the runs share, as Tier 1's
  paired comparisons do.
  - **Removing fire feedback** (run 7): on the 57 columns clean in both, the
    model's response misses by 6.7 ppmv RMS, where no response would miss by
    102.
  - **Removing the sulfur cycle** (run 9): on 197 columns, 5.6 ppmv against
    298.
  - **On the blind trace's** 22 ages clean in both: 7.2 against 94, and 8.3
    against 203. The printed product recovers both responses too (7.8 and
    9.5 ppmv on the traced columns).
- **R7** (CP-R45). Fig. 4's pCO₂ was held out when R7(a)'s dates were read from
  Fig. 7B, and both figures draw the same run, so the frozen comparison tests
  the two declared histories independently: R7(a) misses by 10.4 ppmv and
  R7(b) by 42.4 (8.7 and 29.1 on the blind trace's clean ages). It does not
  identify the ramps' shape or their four dates. Changing one thing at a time,
  after the freeze:
  - abrupt switches at R7(a)'s midpoints, 350 and 285 Ma, also pass: 16.4
    ppmv (17.2 on the blind support);
  - 10-Myr ramps centred on the period boundaries, 359.2 and 251.0 Ma, fail:
    42.6 (28.6);
  - R7(a)'s onset with enhanced burial extended to 251.0 Ma: 36.4 (18.0);
  - an onset at 359.2 Ma with R7(a)'s end: 22.7 (24.7).

  Among these the held-out curve favours the shorter interval. Which end
  matters more depends on the support: the end on the trace's, the onset on
  the blind trace's.
- **R3.** Its five forms spread from 10.4 (b, the default) and 10.7 (a′)
  through 15.0 (d) and 16.2 (c) to 19.9 ppmv (a), all within. R3(a) carries a
  +14 ppmv mean residual, and its steep points fall beyond (27.9 ppmv).
- **Other readings.** R4(b) (8.2) and R13(b) (8.8) are slightly closer than
  the default, and R5(b) and R12(b) slightly further (both 11.4). These
  differences are smaller than the precision.
- **The nulls.** Every null misses, from 111 ppmv (CP_land held at 1) to
  2,811 ppmv (every forcing held at present).
- **Printed values: the model and the image apart** (CP-R48, R49, R53).
  - **The model over each whole window** agrees with all six printed pCO₂
    values under R1(b) (1.7: 3.028 PAL, against 3.057 under R1(a), which
    differs). These are Tier 1's checks, scored on the same rules.
  - **The image on its readable points.** Only 1.6 has complete support under
    the frozen coverage rule, and it tests containment in the stated range,
    not each endpoint. On the figure's own ages the model and the figure agree
    together on 1.6, 1.8, 1.9 and 7.4.
  - **1.7 is unresolved at drawing precision.** The frozen seven-tick fit
    reads the trough at 854.3 ppmv (3.051 PAL), 0.3 ppmv past the bound.
    Interpolating between the 0 and 1,000 ppmv ticks puts the same ink at
    852.9 ppmv (3.046 PAL), inside it. The model reads 3.029 on the same ages.
    The archive's minimum, 3.054 PAL, is consistent with both calibrations at
    drawing precision; it does not make either one accurate to 0.001 PAL
    (CP-R59).
  - **9.4.** The frozen statistic is the minimum on run 9's long dashes: 4.125
    PAL in the figure and 4.063 in the model on the same ages, so both
    differ. A dot of run 9's dash-dot-dot pattern, which the trace does not
    read, sits at 300.54 Ma and 4.080 PAL (1,142.4 ppmv, and 1,142.6–1,142.9
    at thresholds of 96 and 160), 8.4 ppmv above the rounding bound. The
    blind trace reads 1,145 ppmv at 300 Ma, and the model gives 1,139.6 at
    the dot. The dot bounds the figure's minimum from above; the continuous
    trough between the symbols is unresolved. The model's minimum over the
    whole window is 4.038 PAL, which agrees.
  - **1.9.** The trace's ages stop at 190 Ma and span 2.51–4.18 PAL. The blind
    trace reads a clean 4.625 PAL at 110 Ma and a merged 1.54 ± 0.20 PAL at
    15 Ma, both inside 1–5 PAL and outside the traced range. The model spans
    1.129–4.683 PAL over the whole window. The figure supports the broad
    claim, with gaps.
- **The fall.** The early Paleozoic maximum over the Permo-Carboniferous
  minimum is 5.66 on the figure, and 5.71 (R1(b)) and 5.65 (R1(a)) in the
  model on the same ages.

### Tier 2: the archive, frozen

[`copse2004_archive.py`](../../src/terra_prisca/carbon_cycle/copse2004_archive.py)
holds the rules. The commit that adds this section is the freeze, and its hash
is on board thread 201. No row of the archive after 594 Ma had been read
before it, and no later implementation's code has been read.

**Reading.** The archive has 601 rows, from 600 to 0 Ma, and 28 columns. Each
scored column maps to a model quantity:
- O₂, CO₂ and the ocean stocks are normalised to today, as in the model;
- T is in °C;
- fluxes are in 10¹² mol/yr, and phosphorus weathering in 10¹⁰ mol P/yr;
- C and G are in 10²¹ mol, PYR and GYP in 10²⁰ mol: the 600-Ma row is today's
  stocks (5.00, 1.25, 1.80, 2.00);
- d13C is carbonate burial's, eq. (43), and d34S is sulfate's.

A repeats CO₂ to two decimals and is checked against it, not scored. Alk has
no counterpart. A column's resolution is half a unit of its last printed
decimal. The committed score files hold statistics only, never the archive's
values at each Ma (CP-R17); the text quotes a few values from its first rows,
as the proposal did.

**Question 1: is the archive the published run 1?** It is scored against the
paper's drawings as one more case, under rules already frozen:
- **the Tier 1 rules,** for run 1's 17 figure curves (the eleven primary curves
  and the baseline's repeats in Figs 3, 7 and 8) and its 15 printed checks;
- **the Fig. 4 rules,** for run 1's pCO₂ curve and its four printed checks.

The points, supports, precisions and verdicts are unchanged, and the archive
is joined linearly between whole Ma, as the model is. It was calibrated on
nothing, so both supports of the R7-calibrated curves get plain verdicts.

Two verdicts are declared here. Both rest on three curves: O₂ (Fig. 3A),
carbonate δ¹³C (Fig. 8A) and sulfate δ³⁴S (Fig. 9).
- **Shape.** The archive is *consistent* with the published run 1 if O₂'s RMS
  residual, and both isotopes' RMS residuals with the mean removed, are within
  drawing precision. It is *inconsistent* if any of the three exceeds four
  times its precision, twice the bound for "within". Otherwise the verdict is
  *unresolved*.
- **Level.** The same grades, on both isotopes' absolute RMS residuals.

Why the verdicts take this form:
- **Shape and level are kept apart** because the isotope levels are not a
  blind test. R8(a) took its zero points from the archive's first rows, and the
  reconstruction built on them sits 0.27‰ below Fig. 8A, so the archive may
  miss Fig. 8A's level for the same reason.
- **The verdicts test identity, not fidelity.** By the shape rule the
  reconstruction itself is inconsistent with the published run 1: its δ¹³C
  misses Fig. 8A in shape by about six times the precision (Tier 1).
- **The printed checks are reported beside the verdicts, not used in them.**
  The paper's vector figures themselves fail 6 of the 26 printed checks they
  cover, so a print can differ from the run it describes.
- **The ages are taken as labelled.** How the original code recorded a whole
  Ma is unknown (run 10's switches). The three curves are also scored, for
  report only, with each archived value moved one Myr older and one Myr
  younger.

**Question 2: how far is the reconstruction from the archive?** For each
scored column, reconstruction minus archive at each whole Ma, in the archive's
units:
- **Statistics:** RMS, mean, the largest absolute difference and its age.
- **Windows:** the forward run (550–0 Ma) and the spin-up (600–551 Ma), apart.
- **Beside them:** the archive's resolution and its range over 550–0 Ma.
- **Over 550–0 Ma, also** the share of the squared difference in R7's coal-ramp
  intervals (360–340 and 295–275 Ma) and in the first 10 Myr (550–541 Ma).
- **In the drawings.** Where a Tier 1 figure or Fig. 4 draws the quantity, the
  difference is *indistinguishable in the drawings* if its RMS is at most
  twice that figure's frozen precision, and *distinguishable* otherwise.
- **Cases:**
  - run 1 under the default, R1(b), and under R1(a);
  - run 1 under each single alternative that changes it, each under R1(b):
    R3(a), (a′), (c) and (d), R4(b), R5(b), R7(b), R8(b), R12(b) and R13(b).

  The isotope levels of every case but R8(b) are seeded from the archive
  (R8(a)). Only their shape, and R8(b), compare independently.

Nothing is tuned, and no default changes on Tier 2. A reading the archive
favours becomes a named archive-informed reading, adopted only after review,
as Tier 3's code-informed readings will be. The two questions are reported
apart: agreement with the archive is not agreement with the paper.

**Seen before this freeze:**
1. **The archive's header and its rows for 600–594 Ma**, first at the
   proposal (message 4058) and again while writing the reader.
2. **The 600-Ma row against the reconstruction's 600-Ma record**, all 26
   scored columns, to confirm the units:
   - T differs, 4.76 against 5.67 °C, as known since message 4059;
   - carbonate and silicate weathering follow from it: g_T and f_T at the two
     temperatures turn the reconstruction's 0.395 and 0.340 into 0.229 and
     0.302, against the archive's 0.23 and 0.30;
   - so do phosphorus weathering (1.99 becomes 1.96, the archive's value) and
     gypsum weathering (0.03 becomes 0.017, printed 0.02);
   - mccb = silw + carbw in both rows (0.53 and 0.74);
   - d13C differs by 0.048‰ (0.037 against 0.085), and P by 0.001; the other
     columns agree to their printed decimals.
3. **Every Tier 1 and Fig. 4 result**, which shows how the reconstruction
   meets the drawings. How the archive meets them is not known.
4. **The stub test,** which runs these rules on the reconstruction written in
   the archive's format. By the shape rule the reconstruction is inconsistent
   with the published run 1 (above).

### Tier 2 results

Scored on the freeze (`5f7cea1`, board message 4129), with no change to the
rules: [`copse2004_scores/archive_identity.csv`](copse2004_scores/archive_identity.csv),
`archive_printed.csv`, `archive_agreement.csv` and `archive_checks.csv`. The
format checks pass: 601 rows from 600 to 0 Ma, A within 0.005 of CO₂, and Alk
1 throughout. Codex regenerated all four files byte for byte from `5f7cea1`
and the pinned archive (CP-R54).

**Question 1: the archive is consistent with the published run 1 at drawing
precision.** It is the numerical reference for that run from here on
(CP-R55). Both declared verdicts are *consistent*. As RMS over precision, the
shape verdict rests on O₂ 0.79, δ¹³C 1.04 and δ³⁴S 0.18, and the level verdict
on δ¹³C 1.09 and δ³⁴S 0.19. Every one of run 1's 17 curves is within drawing
precision on every support, and so is Fig. 4.

| Curve | Archive | Reconstruction, R1(b) (frozen scores) | Precision |
|---|---|---|---|
| O₂, Fig. 3A (PAL) | 0.0012 | 0.0031 | 0.0015 |
| T, Fig. 5 (°C) | 0.0097 | 0.034 | 0.026 |
| PO₄, Fig. 6A (µmol/kg) | 0.0016 | 0.0041 | 0.0061 |
| NO₃, Fig. 6A (µmol/kg) | 0.027 | 0.060 | 0.098 |
| SO₄, Fig. 6B (mmol/kg) | 0.014 | 0.029 | 0.098 |
| Ca, Fig. 6C (mmol/kg) | 0.024 | 0.044 | 0.089 |
| Organic burial, Fig. 7B, masked (10¹² mol/yr) | 0.0090 | 0.042 | 0.013 |
| Marine burial, Fig. 7B | 0.0077 | 0.017 | 0.023 |
| Land burial, Fig. 7B, masked | 0.0077 | 0.045 | 0.023 |
| δ¹³C, Fig. 8A (‰) | 0.0058 | 0.28 | 0.0053 |
| δ³⁴S, Fig. 9 (‰) | 0.020 | 0.043 | 0.11 |
| pCO₂, Fig. 4 (ppmv) | 2.7 | 10.4 | 13.5 |

- **The other runs' curves sharpen it.** The archive's O₂ misses Fig. 3B's run 1
  by 0.0013 PAL RMS, and that panel's runs 4 and 5 by 0.195 and 0.077. In
  Fig. 8D its centred δ¹³C misses the baseline by 0.0055‰, and runs 10 and 11
  by 0.169 and 0.531‰ (CP-R55).
- **The labelled ages win against a one-Myr shift.** On the support common to
  all three placements (1–549 Ma), the archive misses Fig. 3A's O₂ by 0.0080,
  0.0012 and 0.0085 PAL with its values moved one Myr younger, as labelled,
  and one Myr older. It misses Fig. 8A's centred δ¹³C by 0.047, 0.0055 and
  0.045‰. The joint shape test passes for shifts between about −0.17 and
  +0.23 Myr; the drawings resolve no finer (CP-R67). A one-Myr difference
  between two particular quantities is a separate matter (prediction 2,
  below).
- **What the drawings can and cannot say.** The published run lies 0.0012 PAL
  RMS from Fig. 3A's curve and 2.7 ppmv from the Fig. 4 trace. Those numbers
  combine the archive's rounding, the original plotting, interpolation and our
  extraction. The drawings cannot authenticate the executable, quantities the
  paper does not plot, or agreement at every printed digit. A smooth 0.006-PAL
  change to the archive's CO₂ near its trough would flip check 1.7 while
  moving Fig. 4's RMS by about 0.003 ppmv (CP-R55).
- **Printed values.** Under the frozen rules the archive agrees with 11 of the
  15 run-1 checks. Wherever a figure statistic exists, it takes the figure's
  verdict: on the 11 Tier 1 checks with a figure, and on all four Fig. 4
  checks. The exception is 1.15 once ties are respected (CP-R60). It misses
  four:
  - **1.1 and 1.2 are frozen-rule misses, not contradictions the source
    establishes** (CP-R58). P. 416 gives early Paleozoic O₂ as about 0.25 PAL
    without calling it an average. The archive's mean is 0.227 over the
    frozen 550–443.7 Ma window (range 0.198–0.269), and 0.250 over 550–510 Ma.
    Its peak after 350 Ma, 1.554 PAL, misses the declared bound of 1.55 by
    0.004 and matches the "~1.55" Cretaceous peak in the same paragraph.
  - **1.7** (CP-R59). The archive's Permo-Carboniferous minimum is 3.054 PAL
    at 303 Ma, 0.004 PAL (1.1 ppmv) past the chosen rounding bound. That is a
    definite frozen-rule miss for the file, a calibration-sensitive result for
    the drawing (both calibrations of CP-R48 agree with the archive at drawing
    precision), and a close approximation in the prose. The reconstruction's
    3.028 agrees with the print and sits 0.026 PAL below the file.
  - **1.15** (CP-R60). The archive's δ³⁴S minimum ties at 301 and 300 Ma
    (10.77‰), and 299 Ma is only 0.01‰ higher: 1–2 Myr before the Early
    Permian of GTS 2004, a nominal difference between the file and the
    period. Fig. 9's flat bottom (304.1–295.9 Ma) overlaps the boundary, so
    the file and the drawing take different verdicts once ties are respected.
    The text names an interval without a numerical cutoff. The
    reconstruction's minimum, at 300 Ma, agrees with the file.

**Question 2: the reconstruction against the archive.** With the archive as
the numerical reference for the published run, these numbers measure the
reconstruction against that run at the archive's own precision, several times
finer than the drawings. Over the forward run (550–0 Ma), under the frozen
default (R1(b), the Sun held):
- **Indistinguishable in the drawings.** This verdict applies only to the
  columns the paper draws (CP-R66):
  - O₂, 0.0029 PAL RMS, just inside its bound of 0.0031. Single ages can
    still be resolved: the largest difference is 0.014 PAL, at 280 Ma, and
    56% of the squared difference falls in the coal-ramp intervals.
  - pCO₂, 0.031 PAL (8.6 ppmv), with its largest difference, 0.18 PAL, at
    550 Ma; T, 0.032 °C; δ³⁴S, 0.037‰.
  - PO₄, NO₃, sulfate, calcium and marine burial.
- **Distinguishable in the drawings:**
  - δ¹³C, 0.274‰ RMS: a level offset of −0.272‰ and 0.030‰ of shape.
  - Land burial, 0.050 against a bound of 0.045 × 10¹² mol/yr.
- **Visible at the archive's resolution.** Columns the paper does not draw can
  differ well beyond the archive's digits: carbonate burial, for example, by
  0.10 × 10¹² mol/yr RMS against a half-digit of 0.005 (CP-R66).
- **The crustal stocks agree at the scale of rounding.** Their RMS
  differences are 0.0027–0.0030 in the archive's units, below its half-digit
  of 0.005. They exceed it at 3, 10, 15 and 9 of the 551 ages (carbonate,
  organic, pyrite and gypsum), by at most 0.0054 (CP-R66).

The readings:
- **R1.**
  - **On the integrated runs.** The reconstruction's anoxic fraction differs
    from the archive's by 0.0017 RMS under R1(b) and 0.108 under R1(a); R1(a)
    also misses phosphate by 0.040 and O₂ by 0.019 PAL.
  - **On the archive's own states,** which settle it at file precision
    (CP-R65). Nitrate limits production at every age, so normalised
    production is normalised nitrate. The clipped quotient 1 − 0.86·O/N,
    computed from the archive's own O and N, matches its anoxic fraction to
    0.00026 RMS and lies within rounding at all 601 ages. The clipped product
    misses by 0.135 RMS, outside rounding at 401 of the 551 forward ages
    (`archive_diagnostics.csv`).
- **R4, the spin-up Sun: R4(b) is now the default** (CP-R56).
  - **The spin-up.** Over 600–551 Ma, the held Sun misses the archive's pCO₂
    by 0.62 PAL RMS and its T by 0.35 °C. The evolving Sun misses by 0.062
    PAL and 0.047 °C, and starts at 4.97 °C against the archive's 4.76.
  - **A test free of integrated histories** (CP-R56). From 589 to 559 Ma the
    archive warms by 0.49 °C while its CO₂ falls by 0.13 PAL; a held Sun gives
    the opposite sign. At the archive's own CO₂ over 593–551 Ma, the climate
    calculation (R3(b)) misses its T by 0.052 °C RMS with the evolving Sun,
    by 0.506 °C with the Sun held at 550 Ma, and by 0.228 °C with the best
    constant Sun. Inverting T and CO₂ gives an insolation rise of 0.106 W m⁻²
    per Myr, against the prescribed 0.104. The choice holds under every R3
    form (CP-R68).
  - **The forward run.** R4(b) is closer on pCO₂ (0.027 PAL), sulfate, calcium
    and δ³⁴S (0.026‰), and at most 0.0003 further on any other column. It
    takes Fig. 4's oldest-column residual from −43.9 to −15.6 ppmv.
  - **Against the drawings.** Run 1 under the defaults then, R1(b) with R4(b),
    scores 8 of 11 on the frozen Tier 1 rule, as before. O₂ is still 0.2%
    past its bound (0.00306 PAL); sulfate (0.023 mmol/kg) and δ³⁴S (0.037‰)
    are closer (supplement, CP-R56).
  - **R4(a)**, the Sun held as p. 400 describes, stays the literal reading,
    and every frozen case keeps it (CP-R57). Regenerated from an empty
    output directory with those pins, all eleven frozen score files, the
    supplement's earlier rows and the summary figure match their committed
    copies byte for byte.
- **R5(b)**, forcings linear within each Myr, is mixed. It is closer on land
  burial (0.031, within the bound) and on δ¹³C's shape (0.020‰), but further
  on T (0.055 °C, distinguishable), pCO₂, PO₄, NO₃ and marine burial. The
  archive does not favour it overall.
- **R7.**
  - **R7(b)** is far from the archive on every column (O₂ 0.096 PAL).
  - **Where R7(a) misses.** Of land burial's squared difference, 38% lies in
    the older ramp window, 6% in the younger and 56% outside both (CP-R64).
  - **The dates to the Myr.** Once land burial reads plant evolution one Myr
    earlier (prediction 2, below), the archive's own states fix the four
    inferred dates. Moving any one knot by a Myr puts 9–10 forward ages
    outside rounding, and the inferred knots put none. This check is
    conditional on that convention and on the printed flux law (CP-R64). The
    dates stay as read from Fig. 7B.
- **The others.**
  - **R3.** Its forms differ by at most 0.005 °C in T, and R3(b) is closest on
    pCO₂ (0.031 PAL, against 0.036–0.067 for the others). With R4(b), R3(a′)
    is closest over the spin-up (0.010 PAL and 0.003 °C) and R3(b) over the
    forward run (0.027 against 0.035 PAL). R3(b) stayed the default pending
    Tier 3 (CP-R68); R3(e) replaced it at CP-R105.
  - **R12.** The integrated runs barely separate W's plateau: R12(b) is closer
    on T (0.028 °C) and further on pCO₂ (0.035 PAL). The archived weathering
    fluxes separate it more directly (CP-R69). With uplift eliminated through
    oxidative weathering, a constant W of 0.750 fits both carbonate and
    silicate weathering within rounding at all 181 ages of 295–115 Ma, where
    0.744 fails at 26 of them. The plateau's younger end, and R12(b)'s
    rescaling of the rest of W, are separate questions for Tier 3.
  - **R13(b)** is further on O₂ (0.0037 PAL) and T (0.045 °C).
  - **R8(b)** misses the isotope levels by 0.93‰ (δ¹³C) and 1.09‰ (δ³⁴S), as
    in Tier 1.
- **δ¹³C's offset sits in the isotope inventory, and develops in the spin-up**
  (CP-R61; diagnostics after the scores).
  - **Where.** Inverting the archive's carbonate δ¹³C through eq. (43) at its
    own temperature gives its δA. The reconstruction's δA is lower by
    0.2724‰ on average over 550–0 Ma, and the two temperature histories
    account for only +0.0005‰ of that. The shift is in the carbon isotope
    inventory, not in the conversion.
  - **When.** The carbonate residual is +0.048‰ at 600 Ma, +0.206‰ at 599 Ma
    and −0.171‰ at 590 Ma, and first falls below −0.25‰ at 586 Ma (R4(a)).
    Under R4(b) it is −0.221‰ at 590 Ma and −0.258‰ at 551 Ma. Over the
    forward run it ranges from −0.414 to −0.090‰. The negative shift develops
    during the spin-up, but it is neither complete within ten Myr nor
    constant afterwards. The window means are in `archive_diagnostics.csv`.

### Two predictions, recorded before Tier 3 is read

The archive yields two predictions about the later implementations (Codex,
CP-R62 and CP-R63). Both are reproduced here, except where noted, and both
are tested so far only against the archive. Neither changes a default. Tier 3
will report which implementation, at which revision, supports or contradicts
each. What the original executable did remains a separate provenance
question.

1. **The starting rock isotopes.**
   - **The reconstruction** seeds carbonate rock at +0.559‰ and organic rock
     at −25.658‰, in isotopic steady state with today's burial (R8(a)).
   - **Seeded at +1‰ and −26‰ instead,** with δA still 0, the forward mean
     δ¹³C residual moves from −0.272‰ to +0.0002‰ (R4(b)). The RMS falls from
     0.274 to 0.028‰, and to 0.0085‰ outside the coal ramps.
   - **How the pair was found.** It was estimated from the archive's first
     ten rows alone, by the linearity of the isotope balance (+1.03 and
     −26.12‰); the forward rows were not used.
   - **Prediction:** the later code seeds carbonate and organic rock near +1‰
     and −26‰.
2. **Plant evolution in land burial.**
   - **The test.** Land burial is computed from the archive's own states by
     eqs (26)–(29), taking the evolutionary forcing E from different ages:
     - at the row's own age, it misses the archived burial by 0.031 ×
       10¹² mol/yr RMS;
     - from one Myr earlier, by 0.0047, within rounding at all 551 forward
       ages. Codex obtains this by recomputing the vegetation multiplier from
       the archived climate; using the archive's rounded V instead, it is
       0.0063;
     - from one Myr later, by 0.062, and from two Myr earlier, by 0.031.
   - **The two quantities disagree by a Myr.** The vegetation the archive
     reports for an age implies E at that age, to 0.0012 RMS on the 123 ages
     where E changes (Codex). Its land burial implies E from one Myr earlier.
   - **On the reconstruction's own states,** the same substitution halves the
     land-burial difference, from 0.050 to 0.024. These statistics are in
     `archive_diagnostics.csv`.
   - **Not a shift of all ages.** A one-Myr shift of every output age fails
     (Question 1).
   - **Prediction:** in the later code, land burial reads the plant-evolution
     forcing from the previous Myr's update, or the archive reports vegetation
     after an update that land burial has not yet used.

### Tier 3: the later implementations

Read after the predictions were locked (`022a353`, board message 4148), at
the revisions pinned for the archive. Each was read, not copied, and neither
identifies the original executable; the two share a lineage.
- **PALEOcopse.jl** (MIT), `4d9b7a6`:
  - the Bergman (2004) configuration and test (`examples/COPSE/`);
  - the reaction that configuration runs, `ReactionModelBergman2004` in
    `src/COPSE/ModelBergman2004.jl` (CP-R75);
  - `src/Forcings/COPSEForcings.jl` and `src/global/Temperature.jl`.
- **S. J. Daines's MATLAB COPSE** (no project-wide licence found), `7cd08f4`:
  - the Bergman (2004) configuration and experiments (`examples/copse/`);
  - `code/copse/copse_model_bergman2004.m`, `copse_landbiota_bergman2004.m`,
    `copse_marinebiota_bergman2004.m`, `copse_temperature.m` and
    `copse_crash.m`;
  - `code/forcings/copse_force_UDWEbergman2004.m`, `copse_force_CK_solar.m`
    and `copse_force_CPlandrel.m`.

**Prediction 1 is confirmed by both, and R8(c) is now the default.**
- **The seeds.** Both Bergman (2004) configurations initialise carbonate rock
  at +1‰ and organic rock at −26‰, with δA at 0, sulfate and gypsum at +20‰
  and pyrite at −15‰. Daines's labels them "initial isotope fractionation
  values (from COPSE 5_14 code)". PALEOcopse's gives the same values without
  attribution. The archive is `base_514_namechange.txt`. The attribution to
  5_14 is the later code's; the original executable is not verified.
- **Against the archive.** Under the defaults then δ¹³C's mean difference over
  550–0 Ma falls from −0.272 to +0.0002‰, and its RMS from 0.274 to 0.028‰
  (0.0084‰ outside the coal ramps).
- **Against the drawings,** on the frozen Tier 1 rule, Fig. 8A's RMS falls from
  0.276 to 0.030‰, and Figs 8B–D's to 0.029–0.032‰. That is still beyond
  twice the precision of 0.0053‰. Of what remains, 92% lies in the two
  coal-ramp windows; outside them Fig. 8A's residual is 0.0091‰, within it.
  Fig. 9 is unchanged.
- **The other runs** (Codex, CP-R79). On their own Fig. 8 curves, runs 2, 6–9
  and 11 move to mean differences of −0.0028 to +0.0027‰ (RMS 0.045–0.065‰).
  Run 10 keeps +0.023‰ and 0.165‰ RMS, its switch timing.
- **PALEOcopse's own test** takes the standard deviation of δ¹³C's difference
  over all 601 rows: 0.0376‰ under R8(a) and 0.0272‰ under R8(c), against
  its bound of 0.03‰ (Codex, CP-R80). A spread is blind to a level, so the
  archive's mean and the two initialisers are what settle the isotope zero.
- **Two checks, kept apart** (CP-R71). Present-day mass balance is tested on
  the default. Isotopic steady state is tested on R8(a)'s seeds, from which
  δA moves at 0.0014‰/Myr, against 1.8‰/Myr from R8(c)'s.

**The coal ramps are confirmed by both** (CP-R72). Both later codes set
CP_land to 1, 2, 2 and 1 at 355, 345, 290 and 280 Ma, linear between and flat
beyond: PALEOcopse's `ReactionForce_CPlandrelbergman2004`, and Daines's
`copse_force_CPlandrel`, which labels them COPSE5_14. These are R7(a)'s
dates and shape, read from Fig. 7B before either code was opened: a second
successful prediction. The Fig. 7B calibration flag stays in the original
comparison.

**Prediction 2 is not in either later code, and no single evaluation can make
it.**
- **One evaluation.** Both compute land burial from the vegetation of the
  same evaluation:
  - **PALEOcopse's** `ReactionModelBergman2004` evaluates vegetation first in
    `do_react`, then land P = k₁₁·VEG·phosw (l. 367) and land burial
    (l. 410).
  - **Daines's model** does the same (`copse_model_bergman2004.m`, ll. 165
    and 226).
- **One file.** Both read plant evolution from `copse_forcings.mat`. The file
  has the same git blob in both (`8f3450ab…`, 5,878 bytes), and Daines
  describes it as data "from Noam's COPSE run".
- **What one evaluation implies** (CP-R73). In a single evaluation the
  plant-evolution history cancels:
  land burial = (4.5/4.35)·CP_land′·V·phosw.
  - **The archive excludes that identity.** Within the propagated rounding of
    its own columns, it fails at 133 of 551 forward rows.
  - **Before the coal interval.** Over 466–356 Ma, where CP_land′ is 1, it
    fails at 77 of 111 rows, with an RMS of 0.046 × 10¹² mol/yr.
  - **So** the archived vegetation and land burial cannot come from one
    evaluation with a common E, whichever table supplied it. The original may
    have taken one quantity at another stage, used distinct inputs, or used
    another burial law; the output alone does not say which.
  - **What the table can still tell.** It can place E's absolute timing (the
    frozen check below).

**What the code says about the other readings:**
- **R1 and R14.** Daines's marine code computes the anoxic fraction as the
  quotient, R1(b). It calls eq. (33) a typo with its dependency reversed, as
  R14(a) reads it.
- **R4.** Both evaluate the Caldeira–Kasting Sun at model time from 600 Ma,
  R4(b). Before the forcing table begins:
  - both set U and D to 1;
  - Daines's code sets W and E to 0;
  - PALEOcopse holds W and E at the table's first values.

  The table begins at 600 Ma, so neither extrapolation acts (results below).
- **R5.** Both interpolate the forcings linearly in time, R5(b), where the
  paper updates them every Myr. The archive does not favour R5(b) overall
  (Tier 2).
- **R9** (CP-R82, R83).
  - **Units.** Both later codes use concentrations for production and moles
    for fixation's deficit. R9's deficit is now in moles.
  - **Surplus.** Both baselines switch fixation off in surplus, R9(b). Both
    attribute to the 5_14 C code a "Sign" option, which keeps fixation
    positive in surplus, as R9(a) prints it.
- **R3: a named reading that reproduces the archive's temperatures, R3(e).**
  - **The code's constant.** Both later codes add 0.194 K inside the CK92
    update ("COPSE temp correction to 15C at present day": Daines's
    `copse_temperature.m`, PALEOcopse's `Temperature.jl`). Both pass
    280 × 10⁻⁶ × relative CO₂ as the pressure, and both carry temperature as
    a state relaxed towards each update (CP-R76).
  - **Our comparison is conditional.** It solves the equilibrium directly, at
    the archive's CO₂ and each row's Sun.
  - **The literal law misses.** Solved that way, 0.194 K at 280 × 10⁻⁶ gives
    14.947 °C today and misses the archive's T by 0.081 °C RMS over
    550–0 Ma.
  - **R3(e).** With 280 ppm read as 280 × 1.013 × 10⁻⁶ bar, the same 0.194 K
    reproduces T to 0.0031 °C RMS over 550–0 Ma and 0.0027 °C over the
    spin-up. Every one of the 601 rows is reached within the joint rounding
    of CO₂ and T; the other laws reach 0 to 59 (CP-R77).
  - **The paper's modern values.** It gives both of p. 405's: 14.2448 °C
    without the term and 14.9997 °C with it, printed as 14.24 and 15.0
    (CP-R81).
  - **The 1.013 is inferred.** Neither later code converts atmospheres to
    bar.
  - **Coupled.** In a full run with the other defaults of CP-R82 (Fig. 2's
    forcings), R3(e) misses the archive's forward T by 0.028 °C and CO₂ by
    0.022 PAL, against 0.032 °C and 0.027 PAL for R3(b). With the table's
    forcings, R11(c), its CO₂ misses by 0.014 PAL, against 0.022 for R3(b)
    (CP-R97's runs).
  - R3(e) was a named reading then. It became the default at CP-R105 (Tier 3:
    the climate law, adopted).
- **Run 3: two low-oxygen rules in the later code** (R17, CP-R78). With the
  defaults then, run 3 exhausts oxygen at 544.13 Ma.
  - **(a) Daines's run-3 weathering,** o/(o + 10⁻⁶): run 3 reaches the present,
    but early O₂ falls to 5 × 10⁻⁶ PAL. Fig. 3A RMS is 0.075 PAL (0.033 early);
    Fig. 8A 0.20‰; Fig. 9 2.07‰.
  - **(b) The degassing taper,** min(1, 10·o) below 0.1 PAL, which Daines's code
    says 5_14 applies always: early O₂ is 0.016–0.039 PAL, against Fig. 3A's
    0.024–0.047. Fig. 3A RMS is 0.066 PAL (0.0091 early); Fig. 8A 0.10‰;
    Fig. 9 4.43‰.
  - **Both together** give nearly (b)'s curves. Neither fits the whole run.
  - **If 5_14 applies the taper always,** it reaches run 9, whose early O₂ is
    below 0.1 PAL. There it takes Fig. 3A's early RMS from 0.019 to 0.0009 PAL
    and its whole-curve RMS from 0.0077 to 0.0044. Run 1, always above
    0.1 PAL, is untouched. That is evidence for the taper in the published
    runs (supplement, CP-R78). R17(b) became the default for every run at
    CP-R90 (Tier 3, the degassing taper).

### Tier 3: the forcing table, frozen

[`copse2004_forcing_table.py`](../../src/terra_prisca/carbon_cycle/copse2004_forcing_table.py)
holds the rules. The commit that adds this section precedes the table's
download, approved by Barry in chat (1 December 2026: "Yes, fetch it"). Its
hash goes on board thread 201.

The file is fetched from PALEOcopse.jl at `4d9b7a6`
(`src/Forcings/copse_forcings.mat`) into `local/sources/copse/`. It is checked
against git blob `8f3450ab…`, and its SHA-256 is recorded.

**Reading.** Both loaders read the variable `copse_forcings` as columns of age
(years before present), U, D, W and E. Reported: the row count, the first and
last ages, and the age spacing.

**The questions:**
1. **The table against Fig. 2 (R11).** At the table's ages within 550–0 Ma,
   table minus the Fig. 2 forcing the reconstruction uses, for each of U, D,
   W and E: RMS, mean, and the largest difference with its age. For E and W,
   also the same with Fig. 2 read k Myr older, for k from −2 to +2. That
   places the table's timing against the drawing.
2. **W's plateau (R12, CP-R69).** Over 300–116 Ma, the whole Ma inside Fig.
   2's flat segment (300.5–116.0 Ma):
   - the table's least, greatest and mean W;
   - the oldest and youngest table ages within 10⁻⁴ of its value at 200 Ma,
     which date the table's own plateau.

   Declared: the plateau is 0.750 if every W there rounds to 0.750 at three
   decimals, 0.744 if every one rounds to 0.744, and neither otherwise.
3. **E and W timing on the archive's own states** (CP-R74), over 466–350 Ma.
   Uplift is eliminated through oxidative weathering (eq. 22). Silicate
   weathering is then predicted by eqs (12)–(16) with the table's W and E:
   - (0) **A control free of U, W, E and CO₂:** silicate from carbonate
     weathering by f_T/g_T, at each row's temperature, and at the
     temperature one Myr older and one Myr younger;
   - (i) the recorded V, with W at the row's age;
   - (ii) the V that land burial implies, V(a)·E(a+1)/E(a), with W at the
     row's age;
   - (iii) the recorded V, with W one Myr older;
   - (iv) both changes.

   Each is reported as an RMS, and as the number of rows outside the bound
   from moving each input by half its last printed unit.

   Declared:
   - an E delay in weathering is supported if (ii) beats (i), and (iv) beats
     (iii), each by more than silicate's rounding RMS (0.0029);
   - a W delay is supported if (iii) beats (i) and (iv) beats (ii) by the same
     margin;
   - otherwise neither is identified.
4. **R11(c), a code-informed forcing reading.** The reconstruction under
   today's defaults (at this freeze, `0f78294`), with U, D, W and E from the
   table held through each Myr
   as R5(a) holds Fig. 2's, is scored against the archive by Tier 2's
   Question 2 statistics, beside today's default. No default changes here.

**Seen before this freeze:**
- the two loaders' code, which gives the layout and the extrapolation;
- the file's size and git blob, from tree metadata;
- Codex's diagnostics with Fig. 2's W (CP-R69, CP-R74);
- nothing of the table's contents.

### Tier 3: the forcing table, results

The table was fetched after the freeze (`0f78294`, board message 4168). It
matches git blob `8f3450ab…`, with SHA-256 `7756eaba…16b3`. Barry approved a
public copy (1 December 2026), so it is now in the repository, unmodified,
with its MIT notice: [`upstream/`](upstream/README.md). The rules ran
unchanged:
[`copse2004_scores/forcing_table.csv`](copse2004_scores/forcing_table.csv).
The rows after the frozen ones, labelled CP-R87 to R97, are review checks
added after the scores.

**Layout.** 552 rows, from 600 to 0 Ma: one at 600 Ma, then every Myr from
550 Ma. The 600-Ma and 550-Ma rows are equal (U 1.048, D 1.2, W 0, E 0), with
no row between them. U, D, W and E therefore stay fixed through the spin-up,
the "constant forcings representing the earliest Cambrian" of p. 400, while
the Sun evolves under R4(b) (CP-R88). The later codes' extrapolation before
the table never acts.

**Question 1: the table against Fig. 2 (R11).**
- **Close agreement.** The table differs from our Fig. 2 extraction by an RMS
  of 0.0025 (U), 0.0030 (D), 0.0038 (W) and 0.0006 (E). The largest single
  differences are 0.0169 in U at 246 Ma, 0.0092 in D at 50 Ma, 0.0063 in W at
  300 Ma and 0.0031 in E at 351 Ma (CP-R88).
- **The same timing.** Among uniform shifts of whole Myr, from two younger to
  two older, Fig. 2 read at the table's own age fits E and W best, as
  declared, and U and D as well (review rows, CP-R88). The test covers uniform
  whole-Myr shifts; local and fractional offsets are outside it.

**Question 2: W's plateau is the printed 0.750.**
- **The value.** Every W over 300–116 Ma is 0.75000, so R12's text value (b)
  is the table's, and Fig. 2 draws it 0.006 low.
- **Its extent.** The table holds W at exactly 0.750 at 186 consecutive whole
  ages, 300 to 115 Ma, with 0.745 at 301 Ma and 0.767 at 114 Ma (CP-R87). In
  Fig. 2 the last flat dash ends at 115.99 Ma and the next rising dash starts
  at 114.12 Ma, so 115 Ma falls in the gap and the drawing leaves the break
  undated. This page earlier said the table runs a Myr past the drawn
  plateau and that CP-R69 had dated the break. Both statements are
  withdrawn; CP-R69 supported the plateau's height.

**Question 3: neither delay identified, as declared.**
- **The four cases.** With the table's W and E, silicate weathering over
  466–350 Ma misses by:
  - (i) recorded V, W at the row: 0.048 × 10¹² mol/yr RMS, 32 of 117 rows
    outside rounding;
  - (ii) recorded V times E(a + 1)/E(a), W at the row: 0.020, no row outside;
  - (iii) W one Myr older: 0.026, 3 rows outside;
  - (iv) both: 0.058, 28 rows outside.

  Case (ii) is the older-E hypothesis that land burial motivated (CP-R63).
  The scorer computes it from the reported V and the table's E; it reads
  neither land burial nor phosphorus weathering (CP-R92). The declared rule
  needs both pairs to favour one delay, and they do not: adding either delay
  to the other makes things worse.
- **What the four cases establish.** Each single delay beats none, and
  together they do worst. In this window E and W both change from one Myr to
  the next on 89 of the 117 rows, so it cannot tell them apart. Reading both
  half a Myr older, a post-hoc counterexample, gives 0.022 RMS with every row
  inside rounding (CP-R92). The four integer cases identify no delay.
- **The control holds.** The climate control, free of W, E, U and CO₂,
  favours each row's own temperature: 0.0038 × 10¹² mol/yr RMS with no row
  outside rounding, against 0.031 with 94 rows outside for the temperature one
  Myr older, and 0.032 with 97 one Myr younger. The counts are a review check
  (CP-R93).

**Dating each forcing in the archive (review checks, CP-R94 to R97).**
Outside Question 3's window, each forcing can be dated where the others drop
out. Every comparison uses the archive's own rows and propagates half of each
printed digit.
- **U at the row's own age.** Oxidative and pyrite weathering depend on U,
  their reservoir and O₂, and on neither E nor W. With the table's U at each
  row's age, both match the archive within rounding at all 551 forward ages
  (oxidative RMS 0.013 × 10¹² mol/yr). With U one Myr older, 316 and 136 rows
  fall outside (oxidative RMS 0.063); one Myr younger, 314 and 134 (CP-R94).
- **W at the row's own age.** From 114 to 100 Ma, E is 1 throughout and W
  changes every Myr. With U and W at the row's age, silicate and carbonate
  weathering match the archive at all 15 ages: silicate RMS 0.0049 with
  vegetation rebuilt from each row's temperature, CO₂ and O₂, and 0.0043 with
  the printed V. With W one Myr older, none of the 15 match (0.066). No
  forward interval holds W fixed while E changes, so E needs its own test
  (CP-R95).
- **E one Myr older inside the fluxes.** Let H be the vegetation that each
  row's own temperature, CO₂ and O₂ give per unit E. With U and W at the row's
  age and vegetation E(a + 1)·H, silicate and carbonate weathering match the
  archive within rounding at all 551 forward ages (RMS 0.0040 and 0.0046).
  With E(a)·H, 121 and 120 rows fall outside (0.022 and 0.039). Two
  independent inversions over the 139 ages at which E changes agree:
  - the printed V divided by H recovers the table's E at the row's age (RMS
    0.00025, against 0.0078 for E one Myr older);
  - land burial divided by (4.5/4.35)·CP_land·phsw·H recovers E one Myr older
    (0.00059, against 0.0078).

  Land burial built from E one Myr older times H misses the archive by
  0.0043 × 10¹² mol/yr, and from the whole printed V of the row one Myr older
  by 0.038 (CP-R96). The archive's vegetation column carries E at its own
  age; the vegetation inside its weathering and burial fluxes carries E from
  one Myr earlier. Codex's joint check finds, at every forward age, one set of
  rounded inputs that reproduces all four columns at once (CP-R100, not
  reproduced here).
- **The lag stays out of the integrator.** Supplying E one Myr older to every
  rate of the integrated model, under R11(c) and R17(b), takes land burial's
  RMS against the archive from 0.048 to 0.032 × 10¹² mol/yr. It worsens O₂
  from 0.0028 to 0.0054 PAL, CO₂ from 0.022 to 0.033 PAL and δ³⁴S from 0.022
  to 0.071‰, and does the same under R3(e) (CP-R97). The archive's reported
  fluxes and the evolution of its states answer different questions. The first
  is reconstructed closely; the output convention or update order in 5_14
  behind it remains a hypothesis. E stays at each row's age in the rates,
  under R5(a) then and under R5(c), adopted later for the formula forcings
  (CP-R120).

**Question 4: R11(c), the table's forcings, against the archive.** With the
table's U, D, W and E in place of Fig. 2's, the defaults at the freeze come
closer to the archive over 550–0 Ma on all 14 columns compared, ten of them
shown here (the CSV calls the first case "today's default"):

| Column | Defaults at the freeze | R11(c) |
|---|---|---|
| O₂ (PAL) | 0.0029 | 0.0028 |
| CO₂ (PAL) | 0.027 | 0.022 |
| T (°C) | 0.032 | 0.023 |
| PO₄ (normalised) | 0.0018 | 0.0012 |
| NO₃ (normalised) | 0.0018 | 0.0010 |
| δ¹³C (‰) | 0.028 | 0.027 |
| δ³⁴S (‰) | 0.026 | 0.022 |
| silicate weathering (10¹² mol/yr) | 0.038 | 0.033 |
| marine burial | 0.014 | 0.0084 |
| land burial | 0.050 | 0.048 |

Across all 26 scored columns, 24 come closer. The anoxic fraction
(0.00168 → 0.00184) and crustal carbonate (0.002959 → 0.002962) move slightly
away. Over the spin-up, the 14 columns split 6 closer, 6 further and 2 equal,
CO₂ among the further (0.064 against 0.062 PAL). These counts are a review
check (CP-R89).

**Against the paper's figures** (review rows CP-R89 in the supplement), run 1
under the defaults since CP-R90 improves on all 17 of its curves. Fig. 3A's
O₂ moves inside drawing precision, from 0.003061 to 0.002940 PAL against the
frozen bound of 0.003056, so 9 of the 11 primary curves lie inside, up from
8. Total organic burial and δ¹³C remain outside. Fig. 4's CO₂ moves from 8.23
to 8.38 ppmv on its primary support, both well inside its 27 ppmv.

R11(c) has been the default since CP-R86. Fig. 2's forcings remain available
as the paper-only reading, R11(a).

### Tier 3: the degassing taper, adopted (R17(b))

R17(b) has been the default in every run since CP-R90. Organic carbon
degassing is multiplied by min(1, max(0, 10·o)), so it changes only below
0.1 PAL; eq. (11) as printed (p. 408) remains selectable. Under the defaults
since CP-R90 only runs 3 and 9 fall below 0.1 PAL. Run 8 bottoms at 0.105 PAL and
every other run above 0.19 PAL, so the taper leaves them exactly as they were,
run 1 included, and they do not test it. The review rows are labelled CP-R90
in the supplement.
- **Run 9 supplies two observables, and both improve.** The taper takes its
  early-Paleozoic O₂ error against Fig. 3A from 0.0194 to 0.0008 PAL, and its
  early carbonate δ¹³C error against Fig. 8C from 0.0215 to 0.0018‰. Over the
  whole curve the O₂ error falls from 0.0078 to 0.0045 PAL, still beyond the
  drawing's 0.0031, and all four of run 9's printed checks keep their
  classification (9.3 misses under both, at 1.099 PAL).
- **Run 3 completes**, with early O₂ from 0.016 to 0.039 PAL, against
  Fig. 3A's 0.024–0.047. Against R17(a) alone, Daines's run-3 weathering, the
  taper improves the whole curve's O₂ (0.075 → 0.066 PAL) and δ¹³C
  (0.20 → 0.099‰), and worsens δ³⁴S (2.06 → 4.42‰). Both rules together give
  nearly the taper's curves. Run 3's sulfur drawing challenges both readings,
  so R17(a) stays a named reading (CP-R91).

### Tier 3: the climate law, adopted (R3(e))

R3(e) has been the default in every run since CP-R105. The CK92 energy balance
takes the later codes' 0.194 K inside its iteration, with CO₂ at
280 × 1.013 × 10⁻⁶ bar per PAL. R3(b) remains selectable, and every frozen
case keeps it (CP-R108). Three checks support the change. They answer
different questions, so they are reported apart. The review rows are
labelled CP-R105 to R110 in the supplement; the conditional fit is in
`archive_diagnostics.csv` (Tier 3 R3).
- **On the archive's own CO₂ (conditional).** At each row's CO₂ and Sun,
  R3(e) reaches all 601 archived temperatures within the joint rounding of
  CO₂ and T, with RMS 0.0031 °C over 550–0 Ma and 0.0027 °C over the spin-up.
  R3(b) reaches 53.
- **The pressure scale is the archive's.** With 0.194 K inside, the scales
  every row allows run from 1.012988 to 1.013029, about 283.637–283.648 µbar
  per PAL, bounded by the rows at 458 and 508 Ma. At 1.013 all 601 rows are
  reached, at the exact atmosphere-to-bar factor of 1.01325 only 539, and at
  1.000 none (CP-R106). A rounded conversion of 280 ppm would explain the
  scale, but neither later code applies one, so it is inferred, not coded.
  An offset added after the solve cannot stand in for the 0.194 K inside it:
  at scale 1.013 the row at 107 Ma needs at least 0.806 K, and the row at
  600 Ma allows at most 0.551 K (CP-R105).
- **The integrated spin-up.** Run from 600 Ma with no archived value
  supplied, R3(e) matches all 50 spin-up rows to half their last printed
  digit in T, O₂ and nitrate, and 49 in CO₂. The exception, at 592 Ma, is
  15.558385 against 15.559 PAL. CO₂'s RMS over the spin-up falls from
  0.064 PAL under R3(b) to 0.0003 PAL (CP-R110). The four tabulated forcings
  are constant through the spin-up, so this tests the climate law and the Sun.
- **The coupled run, 550–0 Ma.** With the table, the taper and R5(a)'s
  timing fixed, R3(e) takes the archive's T from 0.0225 to 0.0169 °C RMS and
  CO₂ from 0.0218 to 0.0139 PAL. It does not improve every output: 13 of the
  26 archive columns come closer and 13 move further, mostly slightly, O₂
  among them (0.00280 to 0.00285 PAL) (CP-R107).
- **Against the drawings.** Both laws are within drawing precision on all six
  climate curves. R3(e) lowers Fig. 5's temperature RMS for runs 1, 7 and 9
  from 0.0249, 0.0303 and 0.0295 °C to 0.0197, 0.0253 and 0.0249 °C, and
  Fig. 4's CO₂ on its primary support from 8.38, 8.91 and 11.13 to 4.82, 5.88
  and 8.26 ppmv. Run 1 keeps 9 of the 11 primary curves (CP-R107).

### Tier 3: the timing, adopted (R5(c))

R5(c) has been the default in every run since CP-R120. Codex found, on the
archive, a timing of the three formula forcings within each Myr that brings
the coupled run to the archive's last printed digit in O₂, CO₂ and
temperature at nearly every age (CP-R111). With the fluxes read out as the
archive reports them (CP-R113, below), 23 of its 26 columns reach it at 541
or more of the 551 forward ages; the exceptions are phosphate (341, below),
carbonate δ¹³C (396) and sulfate δ³⁴S (351) (CP-R139). Claude
replayed the timing with a separate implementation, R5's modes and switches in
`copse2004.Reading`. Every number in the comparisons Claude reran reproduces:
the supplement's rows CP-R111 to R118, R121 to R123, R130, R132 and R138. The
analyses marked "Codex" below were not rerun. Codex then declared a check on
the other numbered runs before scoring them (CP-R119), and the timing
transfers (below). R5(a), p. 400's reading, and R5(b) remain selectable. Every
frozen case binds R5(a) by value, except the named R5(b) alternatives, which
stay linear. The
archive was used to find the timing, so its fit to the archive is not an
independent test. The other runs are a check across experiments: they share
forcings and outputs with run 1, and their older scores were known.
- **Three switches, three signatures (CP-R116).** U, D, W and E stay at the
  older end of each Myr throughout.
  - **The Sun at the solver's age.** From 550 to 475 Ma, where E and W are zero
    and CP_land and B constant, CO₂'s RMS against the archive falls from
    0.0123 to 0.00029 PAL.
  - **CP_land at the solver's age.** Over the two coal ramps (360–340 and
    295–275 Ma, 42 ages), carbonate δ¹³C's RMS falls from 0.098 to 0.0013‰,
    and to 0.00039‰ with the Sun continuous too.
  - **B at the Myr's younger end.** Over 149–0 Ma, with the Sun and CP_land
    continuous, CO₂'s RMS is 0.0141 PAL with B at the older end, 0.0065 with B
    continuous, 0.00064 continuous half a Myr younger, and 0.00028 at the
    younger end.
- **The whole forward run (CP-R111).** With R3(e), R5(c) takes the RMS
  against the archive over 550–0 Ma from 0.0139 to 0.00028 PAL in CO₂, from
  0.0169 to 0.0030 °C in T and from 0.0029 to 0.00028 PAL in O₂. It reaches
  the last printed digit at 541, 549 and 551 of the 551 ages, against 11, 147
  and 318 under R5(a). Under the same timing, R3(b) misses CO₂ by 0.024 PAL.
- **The isotopes are close, not exact (CP-R118).** Carbonate δ¹³C reaches its
  last printed digit at 396 ages and sulfate δ³⁴S at 351. The largest
  differences are 0.0010‰ and 0.014‰.
- **The reported fluxes need one more convention (CP-R113).** The archive's
  weathering and burial columns carry plant evolution one Myr older than its
  vegetation column (CP-R96). Read out that way from the same states,
  silicate weathering, carbonate weathering and land burial fall from 0.022,
  0.039 and 0.039 to 0.0029, 0.0029 and 0.0027 × 10¹² mol/yr RMS. They then
  reach the last printed digit at 550, 551 and 550 ages, phosphorus
  weathering at 551 and vegetation at 550. This is a readout
  (`copse2004.archived_fluxes`). The rates that advance the reservoirs are
  unchanged, unlike the integrated E delay that CP-R97 rejected.
- **The drawings (CP-R114).** On the frozen Tier 1 rule, run 1 has 9 of 11
  primary curves within drawing precision under R5(a) and 10 under R5(c).
  The change is Fig. 8A's δ¹³C, which falls from 0.0293 to 0.0058‰ against
  its bound of 0.0106. With the archived-style readout it has 11, as Fig. 7B's
  total burial falls from 0.035 to 0.0097 × 10¹² mol/yr against 0.0265. With
  that readout all 17 run-1 curves are within twice their precision on their
  full support, against 8 under R5(a) and 14 under R5(c). Fig. 4's CO₂ falls
  from 4.82 to 2.66 ppmv; the archive itself gives 2.66.
- **Runs 7 and 9, declared in advance (CP-R112).** Codex declared this check
  before running any variant (message 4210). The timing lowers Fig. 5's
  temperature RMS from 0.0253 to 0.0143 °C in run 7 and from 0.0249 to
  0.0142 °C in run 9, and Fig. 4's CO₂ from 5.88 to 5.40 ppmv (157 points)
  and from 8.26 to 7.62 ppmv (296 points). All four were already within
  drawing precision. The declared negative control, Fig. 3B's O₂ in runs 4
  and 5, worsens from 0.0339 to 0.0364 and from 0.0265 to 0.0285 PAL against
  a bound of 0.0031, so the timing does not explain the Friend runs' miss.
- **Across the numbered runs (CP-R121).** Codex declared the check in
  CP-R119: every frozen Tier 1 curve of a run other than run 1, on its frozen
  support and bound, 25 curves besides the four above.
  - **Integrated output.** R5(c) has the smaller RMS on all 25. Within
    drawing precision go from 10 to 15: O₂ and carbonate δ¹³C in run 2, O₂ in
    runs 7 and 9, and carbonate δ¹³C in run 11. None leaves.
  - **Archived-style burial readout.** Under both timings, it gives 10 to 17.
    The two added are run 2's and run 7's total burial in Fig. 7A, which fall
    from 0.029 to 0.018 and from 0.031 to 0.018 × 10¹² mol/yr against 0.026.
    Integrated, they stay outside (0.053 to 0.041 and 0.055 to 0.042).
  - **Still outside under R5(c) with that readout: 8.** These are run 3's three
    curves and carbonate δ¹³C in runs 6 to 10. Run 8's misses by 0.01069
    against 0.01060‰.
  - **Most of the gain in level comes from run 1 (CP-R134, R138).** Codex
    declared a control before computing it: each run's R5(a) response, its
    curve minus run 1's, added to run 1 under R5(c).
    - **The control.** It already gives 14 of the 25 within drawing precision
      (16 with the archived-style burial), against 15 (17) for R5(c). It also
      gives a median 88% of each curve's improvement.
    - **The evidence for the experiments.** It lies in their responses. R5(c)
      beats the control on 23 of the 25 curves, and each run minus run 1, on
      the whole Ma both drawn curves cover, comes closer on 24 of 25. The
      exception is run 2's δ³⁴S (0.02330 to 0.02361‰).
    - **The four scored before.** The two temperature responses come closer;
      the two Friend oxygen responses move away.
- **Run 1, the two changes apart (CP-R132).** Within drawing precision, of
  the 11 primary curves:
  - 9 under R5(a);
  - 10 under R5(a) with the archived-style readout;
  - 10 under R5(c);
  - 11 under R5(c) with the readout.

  Of the 17 run-1 curves on their full support, the same four give 8, 11, 14
  and 17. The timing brings carbonate δ¹³C inside. The readout brings total
  organic burial inside under either timing.
- **The printed checks (CP-R122).** 27 of the 35 agree under R5(c), against
  26 under R5(a). The one change is check 6.1, run 6's Permo-Carboniferous
  peak, which moves from 1.176 to 1.174 PAL, inside the 1.175 bound of the
  printed 1.17. Fig. 4's six printed checks keep their classification.
- **The isotopes (CP-R123).** Over 550–0 Ma, R5(c) takes carbonate δ¹³C's RMS
  against the archive from 0.0273 to 0.00043‰ and sulfate δ³⁴S's from 0.0224
  to 0.0052‰; over 149–0 Ma alone, δ³⁴S's rises from 0.0034 to 0.0037‰.
  - **The misses start in the spin-up.** Over 599–551 Ma the two timings
    give identical histories. There 21 of 49 δ¹³C values and 40 of 49 δ³⁴S
    values already miss half their last printed digit, δ³⁴S by up to
    0.016‰.
  - **The cause is open.** Codex found that a tighter solver, a one-Myr
    shift of either output and the archive's 0.999 starting phosphate do not
    account for it. It limits the accuracy claimed for the isotopes. It does
    not count against the timing. Phosphate is the third column that misses
    the archive's rounding (next section).
- **The Friend runs (CP-R130).** Their miss is a level the two runs share,
  not the difference between them.
  - **The difference.** Fig. 3B's run 4 minus run 5 misses by 0.0070 PAL
    RMS under R5(a) and 0.0072 under R5(c), on 547 whole Ma, against 0.151
    if the runs did not differ at all.
  - **The shared level.** The mean of their residuals misses by 0.025 and
    0.027 PAL, and the two residuals correlate at 0.973 and 0.975.
- **What "continuous" means (Codex, CP-R124).** In a separate implementation,
  holding the Sun or CP_land at the midpoint of each Myr changed the outputs:
  - **The Sun.** Over 550–475 Ma, CO₂'s RMS is 0.00029 PAL continuous, 0.00059
    at one midpoint and 0.00030 at two.
  - **CP_land.** Over the ramps, δ¹³C's is 0.00039‰ continuous, 0.038 at one
    midpoint and 0.010 at two.

  Finer substeps approach the continuous result. So the continuous formulas
  are an effective reconstruction, not a claim about the original solver's
  calls.
- **B's ages (Codex, CP-R125).** Fig. 2 draws B at its labelled age:
  - on its 133 vertices B misses eq. (1) by 0.00055 RMS at the drawn ages,
    0.0019 one Myr younger and 0.0025 one Myr older;
  - `copse2004.forcings` returns B at its own age;
  - only the B a Myr applies is the younger end's.

  On coupled outputs, B at the younger end cannot be told from B at the older
  end with eq. (1)'s onset moved from 150 to 151 Ma. Eq. (1) and the drawing
  support the printed onset, so R5(c) keeps it. The archive reports no B.
- **Run 10 (Codex, CP-R131, post hoc).** Under R5(c), the three aragonite
  switch ages still carry 99.5% of the squared error of run 10 minus run 1 in
  Fig. 8D, and the other 546 ages miss by 0.0075‰. It is a case apart from
  the carbon-isotope residual above. How the original code timed those
  switches stays open.
- **What the evidence cannot settle.** The archive and the drawings
  constrain the sequence of calculations that reproduces the output. They
  cannot show how the original program ordered them.

### Phosphate against the archive (post hoc)

An archive diagnostic, found after the timing was adopted (CP-R139 to R141;
the supplement's rows CP-R135, R139 to R141). It changes no default.
- **The miss.** Under today's defaults phosphate reaches half its last printed
  digit at 341 of the 551 forward ages, with RMS 0.00053 of today's stock
  and the largest miss, 0.0012, at 439 Ma. It is well within Fig. 6A's
  drawing bound (0.0020 against 0.0123 µmol/kg RMS). The archive is the finer
  test (CP-R139).
- **No constant scale, offset or truncation explains it (CP-R135, R139).** These all match fewer
  forward ages than the model as it stands (341):
  - a scale fitted on the 50 spin-up rows (303);
  - an offset fitted the same way (264);
  - truncation (282);
  - Table 1's ratio of stock to concentration between P and N, either way up
    (135 and 176).

  No single scale fits the rows at 104 and 393 Ma together: one needs at least
  1.000299 and the other at most 0.999335.
- **Table 1's concentrations do (CP-R140).** R9's deficit normalises N by the
  coefficient η = N₀/(16P₀).
  - **The two coefficients.** From the printed stocks η is 0.877016; from the
    printed concentrations, 30.9/(16 × 2.2), it is 0.877841.
  - **The fit.** With the second, phosphate reaches 545 of 551 forward ages
    (RMS 0.00029). It also reaches 49 of the 50 spin-up rows, all but the
    archive's 0.999 at 600 Ma. O₂ still reaches all 551 and CO₂ 540, against
    541.
  - **The stock it implies.** A P stock of 3.09709 × 10¹⁵ mol, which rounds to
    Table 1's 3.10, gives the same coefficient.
- **The data cannot say where it entered (CP-R140, R141).** Phosphate can be
  reported from the molar run with the concentrations' coefficient, leaving
  fixation's deficit as it is. That rounds to the rerun's phosphate at all 601
  ages.
  - **The other columns.** The two runs round alike in 15,022 of 15,025 cells.
    The three exceptions, O₂ at 577 Ma and CO₂ at 574 and 335 Ma, favour the
    molar run.
  - **The drawing.** Fig. 6A cannot separate the two (0.0020 against
    0.0018 µmol/kg RMS).
- **R9 stays in moles.** That is how p. 400 defines P and N and how both
  later codes compute it, and it has been the default since CP-R82. The frozen
  cases keep the concentrations they were scored with. The coefficient is
  recorded as an archive diagnostic, with both mechanisms kept apart.
- **Not reproduced here.** Codex's rerun from the archive's 0.999 starting
  phosphate left the forward count at 341 and moved the spin-up from 18 to 19
  of 50 rows (CP-R148). The model has no hook for a starting state, and none
  was added for one diagnostic.

### Later checks

- **Upstream checks of the forcings (CP-R16), frozen.** U descends from the
  strontium curve through GEOCARB II's eqs (14)–(16), as read from its pages;
  D from GEOCARB II's f_G, which takes Engebretson et al. (1992) for 150–0 Ma
  and Gaffin (1987) before. The rules, the seven source page images (checked by
  hash) and the strontium integration were committed in `copse2004_upstream.py`
  before either reader took a coordinate (`34758b5`). Claude and Codex each
  trace the source curves blind and post hashes of their traces before either
  sees the other's; the scoring code is committed before the traces are
  exchanged, and the scores follow. Both traces are sealed (messages 4268 and
  4271). The scoring code was committed before either set was opened and is
  tested only on synthetic traces. Codex's review of it (CP-R159 to R176)
  rebuilt it before the exchange: a source counts as identified only on ages
  that it and each control both grade; each pixel movement goes through the
  reader's own documented mapping; a line is read only inside its own read
  interval. Amendment 2 in the module records every change. Amendment 1, a
  narrow-gap bridge, is a Q2-only sensitivity reported after the literal result.
  Codex's second review (CP-R177 to R187), recorded as Amendment 3, keeps every
  reading inside its declared interval, fixes the points behind each
  normalisation so that a pixel movement carries them, converts McArthur's
  repeat spread exactly through each reader's mapping, makes a bridge fill only
  where the literal reading is empty, and makes each Q4 verdict state the Q3
  status of the anchors it rests on. Codex's third review (CP-R188 to R197),
  recorded as Amendment 4, ruled on the eight choices that review left open
  and cleared the exchange on six synthetic checks: a control-limited result
  now leads its attribution, with the common-reference grades beside it;
  Burke's missing ages are named as a cause only when the two readers share no
  Burke age at all; an endpoint just outside its read interval takes the first
  age the interval supports; and no bridge supplies 550 Ma, even after a
  movement.
  `check <folder>` runs the scorer's own decoding on a reader's files and
  reports each curve's mapping form, stroke source, the keys that identify each
  page and how closely the recorded values follow the mapping, with no
  coordinate or reading; it exits nonzero on failure.
- **CP-R16 results (2 December 2026).** The sets were exchanged at the posted
  scorer `2e7c896`. Both are in `digitised/cp_r16/`, matching their posted
  hashes, and every registered score is in `copse2004_scores/upstream.csv`,
  which Codex rebuilt byte for byte from an empty directory (CP-R198). The
  literal results:
  - **Q1.** COPSE's D follows Fig. 3's f_G over 150–10 Ma (identified, 15
    nodes); over 550–160 Ma it is unresolved (40 nodes).
  - **Q2.** f_G and D both follow Engebretson's normalised rate over
    150–10 Ma: identified on the 11 nodes both readers read, with Gaffin's
    alternative excluded on the 6 nodes graded for both and the flat control
    on 11 (10 and 15 in the Q2 sensitivity). Both depart from Gaffin's plotted rate over 3.0: D runs above it at
    20 of the 21 graded nodes, by 0.05 on average. This tests a direct
    numerical reproduction of his plotted rate. Berner (1994, p. 70) credits
    the older forcing to Gaffin's sea-level inversion method, which a
    historical derivation could still have used (CP-R199).
  - **Q3.** The baseline fails as registered. The three anchored candidates
    sit 0.00007–0.00032 below Berner's Fig. 2 triangles at all 54 graded
    nodes. U1(c) and U1(d) impose the measured 0.70907 on the integrated
    present B. U1(b) sets the present equilibrium at f = 1 to it, and its
    integrated endpoint is 0.709076 (Claude) and 0.709074 (Codex). The printed
    constants unanchored, U1(a), held as a reference, are consistent with the
    drawing: their equilibrium is 0.709256 and their integrated endpoint
    0.709262 and 0.709260. At 0 Ma both readers place the triangle above the
    circle, 17.8 and 21.2 px apart against a 3-px allowance, although p. 62
    says the calculation reaches the measured value today (CP-R201). The
    failures concern the absolute level: with each curve's mean removed, all
    four anchors leave an RMS of 3.1–3.4e-5. A post hoc control that takes the
    instantaneous equilibrium at each node also fits the triangles, with RMS
    2.1e-5 and 4.5e-5 against P = 3.0e-5. The figure therefore cannot tell
    which calculation Berner ran (CP-R202).
  - **Q4.** The registered test of U does not run, as the frozen rules
    require, and no attribution rule fires. Its triangle diagnostic, shifted
    to McArthur's 0.709175, is consistent on 7 nodes: four from McArthur
    (460, 410, 320 and 290 Ma) and three from Burke (530, 520 and 510 Ma).
    Both readers read 8 of its 55 nodes, and a 1-px movement of Claude's
    McArthur line loses 150 Ma. The two traces of McArthur's centre line cover
    159 and 338 of 509 whole Ma, 145 in common. No discrimination control was
    registered for this diagnostic (CP-R203).

  The Q2 sensitivity of Amendment 1 changes no verdict. It grades the young
  primaries on 15 nodes and the old on 25 (CP-R200).
  - The four young nodes it adds (150, 120, 60 and 30 Ma) rest on Claude's
    interpolated Engebretson line.
  - In the old period, 530 Ma gains a reading. 350, 340 and 310 Ma, read
    already, become gradable under the movements, in the two Gaffin primaries
    and the versions using his traced denominator.
  - Codex's eight added Gaffin readings add no graded node.
  - The 150-Ma join exists only here, through Claude's interpolated Engebretson
    reading; Codex's join is read directly.
  - In `upstream.csv`, the "largest change on the literal ages" of the two
    D1(b) comparisons is 0 only as an empty-set placeholder: D1(b) has no
    literal graded age.
- **CP-R16 post hoc: U against the unanchored baseline (2 December 2026).**
  After Q3 failed, Codex's ruling CP-R204 cleared one post hoc test of U. Its
  cases were posted before it ran (message 4336), its results are in
  `copse2004_scores/upstream_posthoc.csv`, apart from the registered scores,
  and Codex reproduced every grade (CP-R205). B is U1(a) under U2(b): the
  printed constants, integrated and unshifted. Its raw uplift at the present
  is 0.981 and 0.982 for the two readers.
  - **Four outcomes, none consistent** (CP-R206). On McArthur's 137 graded
    ages the raw uplift is unresolved: RMS 0.0077 and 0.0076, between
    2P = 0.0046 and 4P = 0.0091. Normalised, it departs: RMS 0.0097 and 0.0096
    against 4P = 0.0087. On Burke's 25 ages both forms depart: raw RMS 0.017,
    normalised 0.014 and 0.015, against 4P = 0.010. With McArthur et al.'s
    own table in place of the traces, the raw form departs as well (CP-R211,
    below).
  - **The normalisation.** Bergman et al. (2004, p. 401) set U(0) = 1.
    Dividing every past value by the reconstructed raw present value was our
    declared reading of how to meet that endpoint; the paper leaves the
    operation open.
  - **Where U lies**, counted after scoring from the primaries' signed
    residuals (descriptive). Over McArthur's period U lies between the raw and
    the normalised uplift at 119 and 120 of the 137 ages, and below both at the
    rest. Over Burke's period the residual changes sign with age: U is below
    both at 510–515 Ma, between them at 516–529 Ma and above both at 530 and
    532–534 Ma; the readers differ at 531 Ma (CP-R209). One constant rescaling
    therefore cannot close the older gap. Even the best scale for each reader,
    fitted to the same ages after the fact, leaves Burke's RMS at 0.0114 and
    0.0115, above 4P. Over McArthur's period it lowers the RMS to 0.0045, but
    implies U(0) = 0.989, not 1.
  - **Controls.** U = 1, B held at 0.709175 and B held at its own present
    value all depart, on the ages each shares with the primary. Given the
    traced seawater history, holding B at its present value raises the RMS
    from 0.0077 to 0.088 over McArthur's period and from 0.017 to 0.18 over
    Burke's. B's variation contributes, conditional on that history; the
    control cannot rank the two histories (CP-R207). A post hoc control that
    varies B but holds seawater at 0.709175 gives 0.31 over McArthur's period,
    worse than holding both (0.24), and 0.017 over Burke's, as good as the full
    calculation.
  - **Beside.** B as the instantaneous equilibrium fits worse than the
    integrated B over McArthur's period (RMS 0.0093 and 0.0091) and better
    over Burke's (0.0092 and 0.0088); it is unresolved in both. U2(a),
    conditional on COPSE's own D, gives the same verdicts as U2(b).
  - **A source check outside the traces** (CP-R210). McArthur et al. (2001,
    p. 162) give the table's ages of 17.98 Ma for 0.708598 and 18.04 Ma for
    0.708593, so the fitted ratio at 18 Ma lies within 0.7085925–0.7085985.
    COPSE's U there is 0.868. With that ratio and either reader's baseline the
    raw uplift is 0.8546–0.8560 and the normalised 0.8708–0.8722, and no f_G
    movement brings either to 0.868. The four rounded values on p. 161, at
    65, 55, 46 and 40 Ma, favour the raw form: RMS 0.0037–0.0039 against
    0.0120–0.0122.
  - **With McArthur et al.'s own table (CP-R211, 3 December 2026).** Barry
    asked J. M. McArthur for the V3:10/99 workbook on 2 December 2026, and
    McArthur supplied it. It is the table the paper describes:
    - its label reads "Version 3:10 / 99";
    - it reproduces all eight lookups printed on p. 162;
    - it reproduces the Barremian maximum on p. 163, 0.707476 ± 0.000011.

    Two of the four Paleogene values in the text of p. 161 differ from it in
    their last printed digit. At 55 Ma it gives 0.7077265 against the
    printed 0.70772; at 40 Ma, 0.7077327 against 0.707730. Over the 137
    graded ages both readers' traces of Fig. 1 lie 1.5 and 2.0 × 10⁻⁶ below
    it on average, with RMS 6.4 and 4.3 × 10⁻⁶.

    The table's ratio at its own row for each whole Ma replaced the traced
    centre in the unchanged post hoc constructions. The scorer was committed
    before it ran (`93493c3`). P now comes from f_G, the readers' split and
    U's rounding. The trace had set 76% of the raw form's P² (CP-R211);
    without it P falls from 0.0023 to 0.0013. The table's main block leaves
    230–241 Ma blank as too sparse to be of use, so the 137 ages become 132.
    An appended block fills the gap, labelled a dubious fit removed from the
    compilation. Both readers traced Fig. 1's line there and follow those
    rows: on average 5.3 and 1.5 × 10⁻⁶ below them, on 5 and 9 ages.
    - **Every construction departs.** On the 132 ages the raw uplift's RMS is
      0.0072 and 0.0070, against 4P = 0.0050. The normalised RMS is 0.0100 and
      0.0101, against 0.0034. On all 497 ages the table gives, the raw RMS is
      0.0080 and 0.0079 and the normalised 0.0097 and 0.0098, all above 4P.
      The controls, the level comparison, U2(a) and the instantaneous B all
      depart too, and adding the appended rows changes no grade.
    - **The offset in seawater terms** (descriptive). Over the 497 ages, the
      ratio that COPSE's U implies through eq. 16 lies 2.7 and
      2.6 × 10⁻⁵ above the table on average in the raw form, and
      3.9 × 10⁻⁵ below it normalised. On average U therefore lies between the
      two forms.
    - **At 18 Ma** the table gives 0.7085962, inside CP-R210's bracket. The
      raw uplift there is 0.8554 and 0.8555, the normalised 0.8717 and
      0.8716, and COPSE's U is 0.868.

  The numbers above that Codex's review gave after the reveal (CP-R201 to
  R210) are computed by `copse2004_descriptive.py` into
  `copse2004_scores/upstream_descriptive.csv`, which grades nothing. Those
  from McArthur et al.'s table are in `copse2004_scores/upstream_mcarthur_table.csv`,
  computed by `copse2004_mcarthur.py` (CP-R211).
- **The archive (CP-R12, R17).** Its provenance is tested on oxygen and two
  isotope families, carbonate δ¹³C and sulfate δ³⁴S, with the printed values
  reported beside (Tier 2, above). Agreement with the archive is reported
  apart from agreement with the paper's figures.

### Seen before the freeze

The comparisons above are not blind to the following (CP-R12):
1. The archive's header and its rows for 600–594 Ma. They informed R8(a)'s
   δA = 0‰ and δS = 20‰ and the disclosure under R1. Its 4.76 °C at 600 Ma was
   compared with four R3 × R4 combinations (message 4059).
2. The faithful run, now run 1, while debugging: O₂ at eight ages from 550 to
   0 Ma, CO₂ at 550 and 300 Ma, and today's temperature.
3. While smoke-testing these corrections: O₂ in runs 2, 2+3, 4 and 5 at 550,
   450, 350, 300, 250, 100 and 0 Ma; whether each of 51 runs, readings and
   controls completes, with its smallest nutrient excess; and run 3's
   depletion age under each declared reading, set beside Fig. 3A's run 3.
4. Codex's review, which quotes Fig. 5's plotted temperatures, the spread of
   the repeated baseline in Fig. 3, and Fig. 2's sampling.

Nothing has been tuned. At the Tier 1 freeze (`fe6b273`) every default was
the one declared, apart from the corrections the review required: R3(a)'s
constant, the Fig. 2 extraction, the solar override, and the new readings
R14–R16. Later defaults were adopted after review, each with the frozen cases
pinned: R1(b) (CP-R24), R15(b) for run 11 (CP-R44), R4(b) (CP-R56), R8(c)
(CP-R70), R9's deficit in moles (CP-R82), R11(c), the 5_14 forcing table
(CP-R86), R17(b), the degassing taper (CP-R90), R3(e), the later codes'
climate law (CP-R105), and R5(c), the timing within each Myr (CP-R120).

### What holds

- **The paper specifies a model that runs, once its own curves settle two
  printed forms.** Read as Table 5 and p. 412 print it, a product, the anoxic
  fraction leaves run 1 within drawing precision on 3 of the 11 frozen
  curves. Read as a quotient, R1(b), the form of LW1, LW2 and the sign of
  Fig. 1A, it leaves 8 (Tier 1, CP-R24). The archive settles the form: from
  its own states, the clipped quotient matches its anoxic fraction to
  0.00026 RMS over the 551 forward ages, where the product misses by 0.135,
  and lies within the archive's rounding at all 601 ages, where the product
  does at 154 (CP-R65, R225). Run 2 also needs eq. (33)'s C:P law with its dependency
  reversed, as LW1 has it (R14(a), CP-R41); the law does not enter run 1
  (CP-R233). Daines's code computes the quotient and calls eq. (33) a typo.
- **The upstream sources supply the fire and sulfur constants** (CP-R19).
  LW2's Table 5 gives run 6's strong-fire law with COPSE's ignition, and
  Kump & Garrels (1986), Fig. 6, gives the sulfur weathering fluxes and
  reservoirs.
- **The archive is consistent with the published run 1 at drawing
  precision.** All 17 of run 1's curves and Fig. 4's CO₂ agree with
  `base_514_namechange.txt` within drawing precision, at their labelled ages
  rather than a Myr shifted (Tier 2, CP-R55, R67). The drawings cannot
  authenticate the executable that wrote it. It is the numerical reference
  from Tier 2 on. Both later distributions ship the same file, byte for byte
  apart from line endings (CP-R104); that shows the copies agree, not which
  executable wrote them. In the reconstruction, Fig. 4's three runs are within
  drawing precision too: 10.4, 9.1 and 13.6 ppmv RMS for runs 1, 7 and 9,
  against a bound of 26.9.
- **Two readings fixed before the later codes were opened held there**
  (Tier 3, CP-R62, R72). The archive's first ten rows predicted starting rock
  isotopes of +1‰ and −26‰, and both later codes seed those values; the mean
  δ¹³C difference from the archive falls from −0.272‰ to +0.0002‰. The
  coal-ramp dates read from Fig. 7B, 355, 345, 290 and 280 Ma, are both
  codes' CP_land knots. The archive's other prediction, plant evolution a Myr
  older in land burial, is in neither code (CP-R73).
- **The forcings are the archived table, and Fig. 2 draws it.** The table
  differs from our Fig. 2 extraction by RMS 0.0025 (U), 0.0030 (D), 0.0038 (W)
  and 0.0006 (E), at the same timing, and W's plateau is the printed 0.750
  (R11, R12; CP-R86 to R88). With the table's forcings the reconstruction
  comes closer to the archive on 24 of its 26 columns (CP-R89).
- **The archive and the later codes fix readings the paper leaves open, and
  three of them bring the reconstruction to the archive's last printed digit
  in O₂, CO₂ and temperature at nearly every age.** On the archive's
  evidence, the Sun evolves through the spin-up (R4(b), CP-R56). Within each
  Myr the Sun and CP_land follow the solver's age, and B, which scales
  carbonate degassing, takes the Myr's younger end (R5(c), CP-R111, R116). The
  climate law takes the later codes' 0.194 K, with CO₂ scaled by 1.013, a
  factor inferred from the archive that neither code applies (R3(e), CP-R77,
  R105, R106). O₂, CO₂ and temperature then reach the last printed digit at
  551, 541 and 549 of the 551 forward ages, and reverting any one of the three
  readings lowers all three counts (CP-R223). The timing was found on the
  archive, so this fit is not an independent test. Read out as the archive
  reports its fluxes, with plant evolution a Myr older (CP-R113), 23 of the 26
  archive columns reach it at 541 or more ages (CP-R139), and all 17 run-1
  curves lie within twice their drawing precision (CP-R132). A fourth
  reading, organic degassing tapered below 0.1 PAL as both later codes say the
  original did, never acts in run 1, whose O₂ has a minimum of 0.198 PAL. Its
  evidence is run 9's drawings, whose early-Paleozoic O₂ error falls from
  0.019 to 0.0008 PAL, and run 3's survival (R17(b), CP-R78, R90).
- **Every experiment's response beats no response, and most match the
  drawing closely** (CP-R36, R52, R130, R138, R227). Under today's readings
  each of the 29 differences from run 1 that the vector figures draw comes
  closer to the drawing than no response would (CP-R227). This revision
  recomputed the comparison, taking no response as the RMS of the drawn
  difference itself on the same whole Ma (the third value
  `copse2004_supplement.paired` returns). As a fraction of that RMS, 23
  contrasts keep 0.2–4.4% and six keep 15–58%. Among the closest:
  - the fire experiments in Fig. 3C, to 0.0013 and 0.0015 PAL RMS (0.170 and
    0.185 with no response); the frozen R1(b) cases give 0.0019 and 0.0021;
  - run 11 under R15(b), to 0.0076‰ (0.552); the frozen case gives 0.0089‰.

  The six weaker responses, with no response from the same recomputation
  (CP-R227 gives the same 7.73 and 0.185):
  - run 3's O₂, carbonate δ¹³C and sulfate δ³⁴S, at 0.056 PAL, 0.093‰ and
    4.27‰ RMS against 0.131, 0.630 and 7.73 with no response;
  - the Friend runs' O₂, at 0.029 and 0.025 PAL against 0.189 and 0.070, a
    level the two runs share: run 4 minus run 5 is recovered to
    0.0070–0.0072 PAL (0.151) (CP-R130);
  - run 10's carbonate δ¹³C, at 0.108‰ against 0.185‰, 99.5% of whose squared
    error falls at the three aragonite switches (CP-R131).

  In Fig. 4, removing fire feedback and the sulfur cycle is recovered to 6.7
  and 5.6 ppmv (102 and 298 with no response) in the frozen R1(b) cases
  (CP-R52). CP-R138 compares the two timings: R5(c) brings each run minus
  run 1 closer to the drawing than R5(a) does on 24 of its 25 curves. Most of
  the gain in level comes from run 1, which the runs share.
- **COPSE's degassing follows its cited source over 150–10 Ma** (CP-R16, two
  blind readers). D follows GEOCARB II's f_G there, and both follow
  Engebretson's normalised subduction rate. That rate is identified on the 11
  nodes both readers read, with Gaffin's alternative excluded on 6 and the
  flat control on 11.

### What the source got wrong or left inconsistent

- **Printed forms that the paper's own budgets or curves contradict.**
  - Eqs (31)–(32) multiply marine organic burial by the C:N and C:P ratios;
    only division closes today's P and N budgets, and LW1 divides (R2).
  - Table 5 and p. 412 give the anoxic fraction as a product; the curves,
    the archive's states and both later codes need the quotient (CP-R24,
    R65).
  - Eq. (33) reverses run 2's C:P endmembers against its own prose (R14,
    CP-R41).
- **Table 3 and the text disagree on run 11.** Table 3 removes oxygen's
  effect on carbon-isotope fractionation from the marine term only. The text
  under eq. (49) and on p. 427 removes it generally, and only that reading
  fits the drawn response: 0.0089‰ RMS, against 0.192‰ (CP-R31, R44).
- **Two printed values the figures contradict** (CP-R26, R28, R46). The text
  calls run 12's δ³⁴S amplitude "the smallest, ~9‰". Fig. 9 draws it at
  10.82‰, and run 8's drawn amplitude, 9.78‰, is smaller, so the ranking
  reverses at any reporting precision. The text gives run 7's Cretaceous peak
  as ~1.85 PAL. Fig. 3C draws 1.840, 0.0051 below the rounding bound of 1.845,
  a gap the drawing resolves. The paper's figures fail four other printed
  checks, but none of these is a contradiction: each depends on the statistic,
  the cutoff, a tie rule or the drawing's precision (CP-R28). Under today's
  readings the model agrees with 27 of the 35 (CP-R122), and its eight misses
  are these six and Fig. 4's two unresolved troughs, 1.7 and 9.4 (CP-R226):
  the model misses exactly the checks the paper's own figures miss.
- **Fig. 2 draws W's plateau 0.006 low.** The table and the text give 0.750
  (CP-R87).
- **Smaller slips.** Eq. (1) gives B(0) = 0.997, though p. 401 normalises the
  forcings to 1 today (R13). Table 5 labels new production's 225.96 in
  mol kg⁻¹ yr⁻¹, where it is a concentration in µmol C/kg; only its ratio to
  today enters (CP-R20). P. 420 calls the Paleozoic fall in pCO₂ an order of
  magnitude; Fig. 4 draws a 5.66-fold fall, and the printed levels imply 4.7-
  to 6-fold (CP-R42).
- **The archive's reported fluxes and its vegetation disagree by a Myr.** The
  disagreement is in the archived output, `base_514_namechange.txt`, not in
  the paper. Its weathering and burial columns carry plant evolution one Myr
  older than its vegetation column, so they cannot come from one evaluation
  with a common E (CP-R73, R96). The archived states evolve with E at each
  row's age (CP-R97). Whether an output convention or an update order in
  5_14 causes it is open (What stays open).
- **Upstream, GEOCARB II's Fig. 2 and its text disagree on the present**
  (CP-R16, R201). P. 62 says the integration arrives at the measured present
  ratio. Yet the plotted triangles lie above all three baselines anchored to
  it at every graded age (54 nodes, 540–10 Ma) and at 0 Ma, where both
  readers place the triangle 17.8 and 21.2 px above the circle. Only at
  570 Ma, the start, which is not scored, does the triangle lie below them.

### What stays open

- Run 3: R17(b), now the default, lets it survive, but neither low-oxygen
  rule fits its whole curve, and its sulfur drawing challenges both (CP-R91).
- Why the archive implies an effective CO₂ pressure scale of 1.013 in R3(e),
  which neither later code applies (CP-R106).
- How the original program ordered its calculations. R5(c) reconstructs the
  timing its output shows, and the evidence cannot go further (CP-R120,
  R124, R125).
- Why the isotopes already miss their last printed digit in the spin-up,
  where the timings agree (CP-R123).
- Whether Table 1's concentration ratio entered 5_14's equations or only its
  reported phosphate; either reproduces the archive's phosphate (CP-R140,
  R141).
- Why the Friend runs miss in level, though their response to temperature is
  recovered.
- Which output convention or update order in 5_14 puts plant evolution from
  one Myr earlier into the reported fluxes than into the reported vegetation
  (CP-R96, R97). CP-R113 reproduces it as a readout, without explaining it.
- Whether the table is exactly the 2004 input: Daines describes removing
  missing entries, and this copy dates from 2013 (CP-R86).
- How the original code assigned run 10's aragonite switches. Under R5(c) the
  three switch ages still carry 99.5% of the squared error of run 10 minus
  run 1 in Fig. 8D (CP-R131).
- How the older degassing curves derive from Gaffin's inversion. Over
  550–160 Ma both GEOCARB II's f_G and COPSE's D depart from his plotted rate
  over 3.0. On Q2's 21 graded nodes they lie above it by 0.043–0.044 and
  0.051–0.052 on average, while Berner (1994, p. 70) credits the older forcing
  to Gaffin's method. Most of the offset is already in f_G: on Q1's 40 nodes,
  D minus f_G averages 0.005–0.006, unresolved (CP-R16, Q1, Q2).
- How COPSE constructed and normalised U. No tested construction reproduces
  it: the registered test stopped at Q3, and in the post hoc test every
  construction departs once McArthur et al.'s own table replaces the traced
  seawater curve, on 132 of the traces' 137 ages and on all 497 the table
  gives (CP-R211). On those 132 ages the raw miss falls slightly and the
  normalised miss rises slightly; the raw grade changes because the table
  removes the tracing term from its precision (CP-R214, R228). The
  constructions follow U's shape closely, with a correlation of about 0.9997
  on either reader's input (CP-R228), and on average U lies between the raw
  and the normalised uplift.

The reconstruction runs on the archived forcing table, so these provenance
questions change no simulated run or default (CP-R212).

### Checks scored, spot-checked and deferred

- **Scored:**
  - Tier 1: run 1's frozen curves on Figs 3 and 5–9, the variant runs' curves
    and the 35 printed values (`fe6b273`);
  - Fig. 4's CO₂ for runs 1, 7 and 9, traced and frozen on its own
    (`7254bb1`), with a blind second trace;
  - Tier 2: the archive against the figures and run 1's printed values, and
    the reconstruction against the archive on its 26 columns (`5f7cea1`);
  - Tier 3: the forcing table against Fig. 2 and the archive (`0f78294`), and
    each adopted reading, R3(e), R5(c) and R17(b), with the frozen cases
    pinned;
  - CP-R16: the forcings against their sources on two blind traces
    (`2e7c896`); its registered test of U did not run once Q3 failed, and a
    post hoc test of U took its place (`bc092cb`), rerun with McArthur et
    al.'s own table in place of the traced curve (`93493c3`, CP-R211).
- **Spot-checked:**
  - the later codes, read but not run: their initial isotopes, coal ramps,
    anoxic fraction, Sun, forcing interpolation and climate constant
    (Tier 3);
  - McArthur et al.'s printed lookup at 18 Ma and the four rounded values on
    p. 161, outside the traces (CP-R210);
  - McArthur et al.'s table against the lookups and the Barremian maximum
    the paper prints, and both readers' traces against the table (CP-R211);
  - phosphate against the archive, after the timing was adopted (CP-R139 to
    R141);
  - the Friend law against its printed vegetation losses, and Fig. 2's
    extraction against eq. (1) and the printed ranges (CP-R5).
- **Deferred or retired:**
  - COPSE reloaded (Lenton, Daines & Mills 2018), held but not read;
  - R9 and R10, whose alternatives change no scored status. No run or scored
    case enters nitrate surplus (CP-R83). Δ_B crosses the 33‰ cap only in
    run 4, by up to 0.41‰ at 24 to 28 ages around 96 Ma by reading, and in
    run 2 under R14(b), the printed eq. (33), by up to 5.66‰ at 330 ages. The
    cap leaves the reservoirs unchanged (relative changes below 4 × 10⁻⁹). It
    moves run 4's δ¹³C, which no figure draws, by at most 0.043‰ under
    today's defaults. Under R14(b) it lowers run 2's Fig. 8A δ¹³C RMS from
    1.75 to 1.30‰, beyond drawing precision either way (bound 0.011‰)
    (CP-G2);
  - the forward-Euler comparison, retired once Radau and BDF agreed to 10⁻⁷
    in every stock (R6);
  - the proxy points on Fig. 4, and the dots and fragments of its dashed
    curves, which the trace does not read.
