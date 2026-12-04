# What the reconstructions show so far

*Living document, started 26 November 2026 after the fifth model family was
reconstructed. Update it as each new family is added.*

Terra Prisca rebuilds the classic models of Earth's long-term habitability,
one published paper at a time, before building anything new on them
([`vision.md`](vision.md)). Six families, nine papers, are now
reconstructed:

| Family | Papers | Question |
|---|---|---|
| [Daisyworld](../models/daisyworld/README.md) | Watson & Lovelock (1983) | Can life regulate climate without foresight? |
| [Energy balance](../models/budyko_sellers/README.md) | Budyko (1969); Sellers (1969) | When does the ice-albedo feedback run away to a frozen planet? |
| [Weathering thermostat](../models/walker_hays_kasting/README.md) | Walker, Hays & Kasting (1981), "WHK" | Can silicate weathering offset the faint young Sun? |
| [Biosphere lifespan](../models/biosphere_lifespan/README.md) | Lovelock & Whitfield (1982); Caldeira & Kasting (1992) | How long can plants keep going as the Sun brightens? |
| [Oxygen bistability](../models/goldblatt_lenton_watson/README.md) | Goldblatt, Lenton & Watson (2006), "GLW" | Why did oxygen jump at the Great Oxidation instead of creeping up? |
| [Long-term carbon cycle](../models/carbon_cycle/README.md) | Berner (1991), "GEOCARB I"; Bergman, Lenton & Watson (2004), "COPSE" | What set atmospheric CO₂ and O₂ over the Phanerozoic? |

Each reconstruction follows one standard
([`reconstruction-lessons.md`](reconstruction-lessons.md)):
- The *faithful* build uses the equations and constants exactly as printed.
  Every choice the paper leaves open is recorded with its reason, and
  alternatives are kept as separately named *readings*.
- The model is scored against the paper's own figures. Scanned figures are
  digitised and distances measured in pixels of the scan (px). Figures
  published as vector drawings are read exactly, and distances measured in
  typographic points (pt, 1/72 inch on the printed page).
- *Nulls*, deliberately wrong models such as a constant, a shifted curve or a
  run with the forcing left out, show how large a score has to be to mean a
  miss.
- Each family is reviewed by an agent from another lab before it is merged.

This page asks three questions of each family. What holds? What can the
printed paper alone not reproduce? What stays open? It then draws out the
patterns that run across all six.

## The six families

### Daisyworld: Watson & Lovelock (1983)

**What holds.** Black and white daisies hold the planet's temperature nearly
constant over a wide range of solar luminosity, as the paper shows. The
occupied branches of Figs 1b–d and 2 lie on the printed curves (each traced
curve within a median of 0.13–0.66 % area or °C, and 0.5–1.8 px), and the
lifeless and no-contrast nulls miss the eight curves that carry regulation by
19–290 times on the median. The analytical coexistence temperatures, 27.5 °C and
17.5 °C, are reproduced to 10⁻⁶ °C.

**What the printed paper cannot reproduce on its own.**
- Fig. 1a, the single-species "neutral daisy" run. The stated model lets
  neutral daisies persist only between luminosities 0.769 and 1.144 (in units
  of today's Sun). The printed hump has the right height but extends to 1.23,
  where the planet is at 42 °C and no daisy can grow. No numerical procedure
  tested reproduces it while keeping the other panels. A continuous sweep that
  holds each species at the paper's 0.01 seed, at a rate fitted to Fig. 1a
  alone, follows the hump to 3.9 points RMSE, but at that rate it misses
  Fig. 1b by 32.
- The exact luminosities of the transitions. Establishment agrees to 0.001;
  collapses come 0.007–0.022 later in the paper than in the model, and white
  daisies re-establish 0.037 later on the way down. Incomplete settling would
  push them that way.

**What stays open.** The cause of Fig. 1a: a separate run that had not
settled, an unstated procedure, or an error in the original.

### Energy balance: Budyko (1969) and Sellers (1969)

**What holds.** Both papers' central result: a few per cent less sunlight
sends the ice to the equator.
- *Budyko.* The runaway comes at a 1.65% cut in radiation, against 1.63% in
  the figure and "1.6%" in the text, with the ice edge at 51.5°. Every
  perturbed temperature profile is within 1 °C RMS of the printed one, and
  the ice-free profile within 1.1 °C.
- *Sellers.* Today's climate is rebuilt from his tables alone, to 0.58 °C RMS.
  His solar constant S, 2.00 ly min⁻¹ (cal cm⁻² min⁻¹) today, sends the planet to
  ice at 1.9573 in the model against his 1.9544, 0.15% apart, and the frozen
  planet sits at −100 °C, as he says. Once frozen, it stays frozen: at
  S = 3.00, half as much sunlight again as today, it is still at −78 °C.

**What the printed paper cannot reproduce on its own.**
- *Budyko.* His insolation by latitude, Q(φ), is not printed, and the printed
  ice-edge branch is straighter than the model's: 2.3° further south at a
  1.5% cut. Q(φ) is the likeliest cause. His Fig. 3 labels the computed and
  observed temperature profiles the opposite way round from what Figs 4 and 6
  use, and the paper does not settle which is right.
- *Sellers.* Two inputs are unstated: the ocean fraction of each latitude
  circle, and a vapour-pressure formula. Varying them moves the fit to his
  Figs 2 and 3 (the RMS error in ocean heat transport rises from 0.90 to
  1.34 kly yr⁻¹ with band-mean ocean fractions) and changes no conclusion.
  His text gives 28 °C for the equator-to-pole temperature difference with
  doubled heat exchange, where his own Fig. 7 shows 20.9 °C and the model
  20.6 °C. His curve i, with 3% less sunlight and doubled heat exchange, is
  the middle of at least three equilibria; with equal heat capacity in every belt,
  that middle root is unstable, and the paper presents it as a climate. Near
  the jump to ice his states run about 2 °C colder than the model's. Neither
  band-mean ocean fractions nor a different vapour-pressure formula explains
  that offset.

**What stays open.** Budyko's Q(φ) table; which of his Fig. 3 curves is the
computed one; Sellers' own ocean fractions, which would test the
near-threshold offset; and where trajectories from Sellers' unstable root go,
which needs a time-dependent model with stated heat capacities.

### Weathering thermostat: Walker, Hays & Kasting (1981)

**What holds.** Everything the paper computes. Its Fig. 2, the CO₂ level and
surface temperature needed as the Sun brightens, is reproduced from the
printed equations alone, with nothing fitted: 0.005–0.009 decades RMS in CO₂
and 0.11–0.22 K in temperature. Every derived constant follows from its
stated ingredients, all five qualitative claims hold, and the feedback removes
"about a half" of the faint-Sun cooling at the faint-Sun end, as stated.

**What the printed paper cannot reproduce on its own.**
- How its CO₂ greenhouse law, eq. (5), was fitted to the radiative–convective
  runs of Owen et al. (1979). A fit through today's row and the 4.25 Gyr row,
  after a 5 K shift, comes closest (exponent 0.367 against the printed
  0.364), but the paper states neither the shift nor the rows. The law itself
  is printed in full, so the model reruns exactly.
- Two slips, corrected by the paper's own evidence. The text's 265 K is
  267 K by its own temperature equation, eq. (6). Fig. 1a's runoff axis,
  labelled in cm yr⁻¹, is plotted in mm yr⁻¹: only mm makes it agree with
  Table 1.

**What stays open.**
- The origins of the water-vapour greenhouse law, eq. (4) (Rodgers & Walshaw
  1966), and of the 14.1 K precipitation e-folding (Sellers 1965).
- How Meybeck (1979) averaged the river classes behind Table 1. Fig. 1a and
  Table 1 agree in 12 of 13 cells; the tropical 30–120 mm yr⁻¹ class implies
  162 mm yr⁻¹, which is a contradiction only if the class means are matched
  arithmetic averages.
- How fast the thermostat acts, which the paper never computes.

### Biosphere lifespan: Lovelock & Whitfield (1982) and Caldeira & Kasting (1992)

**What holds.**
- *Lovelock & Whitfield.* The paper has no equations; its model is a stated
  rule, √CO₂ falling linearly with luminosity between two dated anchors, and
  a drawn straight line for the Sun. The printed CO₂ line follows the rule to
  4.0 px RMS, and "about 100 Myr" holds: the rule gives 80 Myr and the
  printed lines 106–114 Myr.
- *Caldeira & Kasting.* The radiative fits of their Box 1 (the paper's boxed
  set of model equations) reproduce the hot phase directly, to within
  0.007 Gyr at 50–97 °C. With one unprinted quantity fitted (below), every
  curve of Fig. 2 lies within a median 2.4 px, and the stated lifespans hold
  to their rounding: 0.49 Gyr for a world of C₃ plants and 0.86 Gyr ("0.9")
  to the CO₂ limit of C₄ plants.
- *Between the two.* Swapping one ingredient at a time between the two
  faithful builds (80 Myr against 767 Myr to the plants' CO₂ limit, a ×9.6
  gap) attributes ×5.5 to the CO₂ law, ×2.2 to the plants and their
  threshold, and ×0.8 to the Sun law. Inside the CO₂ law, Caldeira &
  Kasting's stronger greenhouse and their weathering balance with a soil-CO₂
  pump contribute comparably: as productivity falls, weathering weakens and
  the Earth warms by 7–12 K on the way to the limit.

**What the printed paper cannot reproduce on its own.**
- *Lovelock & Whitfield.* The text's 7,000 ppm starting CO₂ should read
  70,000 ppm: the printed line starts at 71,900, and their cited source gives
  0.070 bar. Their luminosity law, from Newkirk (1980), survives only as the
  drawn line.
- *Caldeira & Kasting.* How strongly sulphur dioxide acidifies soil water as
  CO₂ falls. The equilibrium constants are cited, not printed. The printed
  figure needs the acidity to fall to 0.172 of today's by the kink where CO₂
  reaches the C₄ limit of 10 ppm; constants traced to the cited sources give
  a weaker fall and the C₄ limit at 0.77 Gyr. Eight unfitted readings of the
  sulphur chemistry were scored: the best match either the shape of the
  curves or the timing of the kink, and the fitted quantity is needed to
  match both. Two smaller slips: the text's "<0.2 Gyr" from 50 to 100 °C is
  0.226 Gyr to 97 °C in its own figure (0.225 Gyr in the model), and its
  "present level of 350 p.p.m." is 320 ppm in the model.

**What stays open.** The carbonate and sulphur constants Caldeira & Kasting
used (Stumm & Morgan 1981; Chameides 1984), and their unit and equilibration
conventions for SO₂; Newkirk's luminosity law; Hart (1978), the source of the
70,000 ppm anchor; and the source of Lovelock & Whitfield's "2/3 power"
alternative.

### Oxygen bistability: Goldblatt, Lenton & Watson (2006)

**What holds.** The bistability, quantitatively, and both of the paper's
triggers. Oxygen is measured in PAL, the present atmospheric level, and r is
the supply of reductants (mainly iron) that consume it.
- With the oxidation polynomial at full precision, every Fig. 2 curve lies
  within 0.030 pt of the published vector drawing, where shifted nulls miss
  by 10–15 pt.
- With the organic-burial constant β read from Fig. 3d, every main-panel
  trace of Fig. 3, and the oxygen and methane of both zooms, lies within
  0.021 pt (methane on the left-hand PAL scale; 0.11–0.25 pt on the
  captioned atm scale). The runs with the forcing left out miss the oxygen
  traces by 26–28 pt.
- At modern productivity two stable states coexist for r between
  1.337 × 10¹¹ and 5.519 × 10¹¹ mol yr⁻¹. A modest fall in r, or a 3% rise in
  productivity, switches oxygen from below 10⁻⁵ PAL to above 10⁻² PAL within
  1 Myr. Stepping r up to 7.5 × 10¹¹–10¹² mol yr⁻¹ switches it back in
  4.1–6.6 Myr, inside the stated 3–7 Myr.
- Claude Fable 5.2 (Anthropic), working in a separate session, rebuilt the
  steady states, folds and both transients independently and agrees with
  every number checked (reported by Barry W. Brook, 26 November 2026).

**What the printed paper cannot reproduce on its own.**
- The printed four-decimal polynomial. Its rounding moves the bistable range
  to 3.30 × 10¹¹–3.43 × 10¹², and neither Fig. 3 trigger can then be rerun.
  Goldblatt's later correction supplies the full coefficients; the paper's
  own Supplementary Fig. 3 recovers the bistability limits to 1%.
- The escape coefficient. The figures were drawn with 2.03 × 10⁻⁵ yr⁻¹, about
  half the 3.77 × 10⁻⁵ of the source it was scaled from. The later correction
  gives 3.7 × 10⁻⁵, which moves the bistable range to
  2.44 × 10¹¹–1.01 × 10¹² and keeps both triggers working.
- β for Fig. 3c–d. Those panels need 0.0020; the burial numbers in the
  Supplementary Information give 0.0027.
- The 4–9 °C of cooling. The runs the paper depicts give a twofold methane
  fall and 2.5–3.5 K; starting from the top of the iron-input range gives a
  5.35-fold fall and 6.9–8.5 K.
- Smaller slips. The Fig. 2b caption's reductant input is ten times too
  small. Supplementary Fig. 3 labels as the oxidation parameter Ψ a quantity
  half as large. "1 × 10⁹ PAL" should read 10⁻⁹ (the simplified and full
  equations agree above about 10⁻⁸). The stated transition times, 150 and
  50 kyr, differ threefold where the printed zooms switch together. The zoom
  panels of the redox budget sit 4–12% away from the main panels.

**What stays open.** Why β is 0.0020; which run gave 4–9 °C; which forcing
the reverse switch used (closer to the upper fold it takes 12–25 Myr); how
"transition time" was clocked; what the biological thresholds mean
operationally; and how the escape coefficients were derived.

### Long-term carbon cycle: Berner (1991), GEOCARB I

GEOCARB I follows carbon alone. Two rock stocks, carbonate and organic
carbon, each with its isotope inventory, advance in 1-Myr steps from 570 Ma
to today (eqs 7–10). The ocean and atmosphere form one surface reservoir,
treated as a series of steady states (p. 339). At each step the isotope
balance sets organic burial from the rock fluxes, the fractionation of
buried organic carbon, α_c, and the seawater carbon-isotope record. A
weathering feedback, f_B, is solved to close the carbon balance, and the
laws of Table 2 convert it to CO₂. Berner prints f_B in his Table 3 and CO₂
relative to today, RCO₂, in his Fig. 20.

**What holds.**
- The balance equations. Once the unprinted inputs and the conflicting
  readings are specified (below), they run and conserve carbon and its
  isotopes exactly. The reconstruction's closed-form f_B agrees with
  Berner's iteration, which p. 344 says converges rapidly.
- His sequence of high and low CO₂: high in the early Paleozoic and the
  Mesozoic, low in the Permo-Carboniferous and the late Cenozoic, as his
  abstract states. With the rocks started at Table 1's modern values, or
  held there, the model fits Table 3 to 0.16–0.19 (RMS of log ratios) and
  Fig. 20 to 64–90 px. The forcing-ratio control, which takes the ratio of
  degassing to weathering forcings, f_G f_C / (f_A f_D f_R f_E), normalised
  to today, as f_B without the isotope record, scores 0.35 and 145 px; a
  constant scores 1.14 on Table 3. The levels are less faithful: at 110 Ma Fig. 20
  plots 6.03 times today's CO₂, and the two runs give 2.91 and 2.84.
- His explanation of the Permo-Carboniferous minimum. The seawater isotope
  record carries it, through organic burial. Fig. 20's median RCO₂ over
  235–66 Ma is 2.8 times that over 345–235 Ma. Holding the record constant
  brings the ratio to 1.0–1.2 in the model, and to 1.02 in Berner's own
  constant-isotope run, his Fig. 15, as read independently by Codex and
  Claude.
- The rock stocks evolve, as organic burial shows. Frozen rocks still use
  the isotope record and fit Table 3 and Fig. 20 best (0.159 and 64 px), so
  those fits alone cannot show that the stocks change. The difference between Fig. 18's
  standard and no-tectonics burial curves can: rocks evolving from Table 1
  match it to 11.6 px, frozen rocks to 20.6 px, and no response misses by
  108 px. Frozen rocks fit the absolute burial levels better.

**What the printed paper cannot reproduce on its own.**
- A unique start. Berner adjusted his starting values "in order to retrieve
  correct present values" (p. 344) and reports endpoints close to modern
  ones (p. 351), without printing the start. Of the four starting values,
  the two conserved inventories fix two. The primary reading shoots the
  other two so that the run ends exactly on Table 1's modern stocks; that
  exact return is the reconstruction's reading of p. 344. With α_c at 25‰
  after 140 Ma, the one such start found needs an organic-carbon stock of
  189 × 10¹⁸ mol at a δ¹³C of −81‰, and grows it 6.6-fold where p. 349 says
  the stocks "vary little". It ends with modern fluxes of 21.4, 4.48 and
  7.15, against Table 1's 20, 5 and 6.7, and loses to the forcing-ratio
  control: 0.381 against 0.346 on Table 3, and 164.5 against 145.1 px on
  Fig. 20. At 30‰ the exact return beats that control on both, with 0.227
  and 123.2 px, but starts from an organic δ¹³C of −5.8‰. No tested start
  combines Berner's calibration, plausible starting rocks and his published
  outputs.
- The argument for his degassing bound. On p. 371 Berner rejects low
  carbonate degassing before 150 Ma, because it would put the
  Permo-Carboniferous burial maximum below the Cretaceous one, against the
  rock record. With α_c held at 25‰ after 140 Ma, the reconstruction has
  that reversed order already at his standard setting. At that setting,
  26.5‰ restores his order on two of the four starting treatments, and 30‰,
  the value Table 3's young rows favour, on all four. With the rocks started at
  Table 1's values the order then inverts below a carbonate-degassing factor
  of 0.52–0.54, near his bound of 0.5, although the declared test rule also
  points to his printed 0.05 on that start. Berner took α_c after 140 Ma from
  Michael Arthur's unpublished data, and the result depends on the starting
  rocks as well.
- Agreement between printed parts. Conservation ties two different outputs
  together, Table 3's weathering and Fig. 18's organic burial. The test
  keeps Table 1's total rock carbon and rate coefficients, including modern
  silicate weathering of 6.7 × 10¹⁸ mol Myr⁻¹, the standard forcings and
  linear interpolation of Fig. 18. Under those assumptions the two outputs
  need the organic stock to grow by 328–395 × 10¹⁸ mol between 570 and
  520 Ma, and the plotted burial supplies at most 129–130 even before any
  losses. With the rocks held at Table 1's values they need negative burial
  at 520 Ma. Table 1's older silicate weathering of 5.9 removes the
  impossible growth (the implied change becomes −106 to −173) but still
  misses the interval's trajectory. Two other conflicts are direct. Through
  the printed square law, Table 3 gives 2.25² = 5.06 at 160 Ma, where
  Fig. 20 plots 4.64; Fig. 20 departs this way over 300–130 Ma. And eq. (14)
  and Table 2(b) print complete expressions for the same degassing
  multiplier that end at 0.997 and 0.753 today, with opposite trends.
  Table 3's 0 Ma row converts to 0.93 of today's CO₂, not 1. The model page
  lists smaller slips as well, among them the bound printed "0.05" on
  p. 371 and 0.5 on pp. 351 and 364.

**What stays open.** Arthur's α_c values; Berner's starting rocks; the
conversion behind Fig. 20 over 300–130 Ma; and the deficit in Table 3's
youngest rows. Under the standard plant factor no α_c history inside the
allowed 21.8–30‰ lifts f_B at 130 Ma above 1.74–1.78 from the inherited
standard start or 1.88–1.91 from Table 1's rocks, against 2.19 printed.
Another start that passes the checks reaches 1.94–1.97 at 30‰, and
Berner's 1990 alternative plant factor takes Table 1's rocks to 2.17–2.21
at 30‰.

### Long-term carbon cycle: Bergman, Lenton & Watson (2004), COPSE

COPSE takes GEOCARB's carbon cycle and adds oxygen, phosphate, nitrate,
sulfur and an evolving land biota. Its ten reservoirs start at 600 Ma from
today's sizes, spend 50 Myr on the 550-Ma forcings, then run to the present
with the forcings updated every Myr (p. 400). It predicts δ¹³C and δ³⁴S, so
the isotope record that GEOCARB I took as an input becomes a test. The paper
draws run 1 and its eleven experiments in Figs 3–9 and states 35 checkable
values. Two later sources add evidence the paper lacks: the output of
Bergman's baseline run, archived with two public COPSE codes, and the forcing
table both codes load. The reconstruction was scored first on the paper
alone, then against the archived run. Reading the two later codes then
supplied candidate readings, each scored against the paper's figures and the
archive. A curve is within drawing precision when its RMS residual is at most
twice the precision to which the paper's figures can be read.

**What holds.**
- The model, once three printed forms are corrected on the paper's own
  evidence (listed below). Today's nutrient budgets close only if eqs
  (31)–(32) divide by the C:N and C:P ratios, as every scored case does. Run 1
  then integrates under either reading of the anoxic fraction. Read as
  printed, a product, the fraction leaves 3 of the 11 frozen run-1 curves
  within drawing precision; read as a quotient, the form of COPSE's
  predecessors, Lenton & Watson's two papers of 2000 (LW1 and LW2), it
  leaves 8. The
  archived states settle the form: over the 551 forward ages the quotient
  matches the archive's anoxic fraction to 0.00026 RMS, where the product
  misses by 0.135. Eq. (33)'s C:P law does not enter run 1; run 2 and the
  combined runs 2 and 3 need it with its dependency reversed, as LW1 has it.
- The experiments' responses, most of them closely. Each of the 29
  differences from run 1 that the vector figures draw comes closer to the
  drawing than no response would; 23 keep less than 4.5% of the error that
  no response would leave, and the other six about 15–58%. The fire
  experiments are among the closest: 0.0013 and 0.0015 PAL RMS under today's
  readings, against 0.17 and 0.18 for no response. The six weaker responses
  are run 3's O₂, δ¹³C and δ³⁴S; the two Friend runs' O₂, whose miss is a
  level they share; and run 10's δ¹³C, almost all of whose error sits at its
  three aragonite switches. In Fig. 4, removing the fire feedback or the
  sulfur cycle changes CO₂ as drawn, to within 6.7 and 5.6 ppmv RMS against
  102 and 298 for no response (frozen quotient case).
- The archived run, which matches the published run 1. All 17 of run 1's
  drawn curves and Fig. 4's CO₂ agree with it within drawing precision, at
  their labelled ages. On the archived forcing table, three readings the
  paper leaves open then bring run 1 to the archive's last printed digit in
  O₂, CO₂ and temperature at 551, 541 and 549 of its 551 forward ages, and
  removing any one of them lowers all three counts. The archive shows two of
  them: the Sun evolving through the spin-up, and the timing within each Myr,
  where the Sun and the C:P ratio of land burial follow the solver's age and
  the forcing that scales carbonate degassing takes the Myr's younger end. The
  third is the later codes' climate law, with CO₂ scaled by a factor of 1.013
  inferred from the archive. Two readings fixed before the later codes were
  opened, the starting rock isotopes and the coal-ramp dates, matched both
  codes.
- The printed values. Under today's readings the model agrees with 27 of the
  35 at their printed precision. The paper's figures cover 32 of them, and
  the model's eight misses are exactly the checks the figures miss under the
  same rules: 6 of the 26 that the vector figures cover, and two CO₂ troughs
  in the scanned Fig. 4 that its drawing cannot resolve. Two of the
  vector-figure misses are contradictions: the text ranks
  run 12's δ³⁴S amplitude the smallest, and gives run 7's Cretaceous O₂ peak
  as ~1.85 PAL, which the drawn 1.840 misses when ~1.85 is read, as
  registered, to the nearest hundredth (Patterns, below).
- The degassing forcing over 150–10 Ma. It follows its cited source,
  GEOCARB II (Berner 1994), and both follow Engebretson's normalised
  subduction rate, identified on the 11 nodes that two blind readers both
  read.

**What the printed paper cannot reproduce on its own.**
- Three printed forms. Eqs (31)–(32) multiply marine organic burial by the
  C:N and C:P ratios, where only division closes today's budgets; Table 5 and
  p. 412 give the anoxic fraction as a product; and eq. (33) reverses run 2's
  C:P endmembers against the paper's own prose. LW1 has the forms that work,
  and Daines's code, one of the two later codes, calls eq. (33) a typo.
- Run 3. With oxidative weathering independent of oxygen, the printed
  equations drive oxygen to the solver's floor of 10⁻⁶ PAL 4.7 to 6 Myr into
  the forward run, depending on the other readings, where the published run 3
  survives. Daines's code has two low-oxygen rules that let it complete. One,
  a taper of organic degassing below 0.1 PAL, which both later codes
  attribute to the original program, gives early O₂ of 0.016–0.039 PAL
  against the drawn 0.024–0.047 and brings run 9's early O₂ to its drawing;
  no other run falls low enough for it to act. Neither rule fits run 3's
  whole curve.
- Run 11. Table 3 and the text disagree on it, and only the text's reading
  fits the drawn response: 0.0089‰ RMS, against 0.192‰, in the frozen case.
- The forcings. Fig. 2 draws them; no table prints them. The archived table
  lies within 0.0006–0.0038 RMS of the reconstruction's reading of Fig. 2 and
  brings the run closer to the archive on 24 of its 26 columns. Run 6's
  strong-fire law and the sulfur fluxes come from the cited sources, LW2 and
  Kump & Garrels (1986).
- The archive's last digits. They need the three readings above, which the
  paper leaves open. Neither later code applies the CO₂ factor of 1.013, and
  the timing was found on the archive, so the fit to the archive is not an
  independent test.

**What stays open.** Where two of the forcings came from. The registered
test of the uplift forcing, U, stopped at its third step, when no baseline
anchored to the measured present matched GEOCARB II's Fig. 2, whose figure
and text disagree on the present strontium ratio. A post hoc test then
compared U with the raw and the normalised uplift from a baseline chosen
after that failure. With the traced strontium curve, the normalised form
departed over McArthur's period and the raw form was unresolved; both forms
departed over Burke's older 25 ages. McArthur et al.'s own look-up table,
which J. M. McArthur supplied, then replaced the traced seawater curve;
Berner's input curve stays traced. On the 132 of the 137 graded ages where
the table's main block gives a value, the raw miss falls slightly and the
normalised miss rises slightly, while the raw form's precision tightens from
0.0023 to 0.0013. The raw miss is now resolved, and every tested
construction departs, there and on all 497 whole Ma the table gives from 1
to 509 Ma. The tested constructions follow U's shape closely, and on average
U lies between the raw and the normalised uplift, but how Bergman built U
stays open. The baseline was chosen after the registered test failed, so
these results are exploratory. Over 550–160 Ma, COPSE's degassing lies above
Gaffin's (1987) rate, as a ratio to today's 3.0 km² yr⁻¹, by 0.051–0.052 on
average at the graded nodes, and 0.043–0.044 of that offset is already in
GEOCARB II's curve; Berner (1994, p. 70) credits GEOCARB II's older forcing
to Gaffin's sea-level inversion method. It is also open whether the 2013
copy of the forcing table is exactly the 2004 input. The simulations run on
the archived table, so none of these questions changes a run. Also open: why
the archive implies the CO₂ factor of 1.013; how the original program
ordered its calculations, including why the archive's fluxes carry plant
evolution a Myr older than its vegetation; why the isotopes miss the
archive's last printed digit already in the spin-up; whether Table 1's
concentration ratio entered the original equations or only the reported
phosphate; why the two Friend runs miss in level; and how the original code
assigned run 10's aragonite switches.

## Patterns across the six

### Every headline conclusion survives

Daisy homeostasis, the ice-albedo runaway, the weathering thermostat, a finite
biosphere lifespan set by falling CO₂, the bistability of oxygen,
GEOCARB I's sequence of high and low Phanerozoic CO₂, with its
isotope-driven Permo-Carboniferous minimum, and COPSE's coupled O₂ and CO₂
histories, with the responses of most of its experiments, all reproduce from
the equations as printed, or once the unprinted input, corrected parameter or
corrected printed form is supplied.
The quantitative claims these papers are remembered for hold to the
precision they were stated, with the exceptions listed under each family.
For GEOCARB I the exception is the level of the curve: at 110 Ma Berner
plots 6.03 times today's CO₂, where the runs built on his Table 1 give
2.84–2.91. GEOCARB I also needs four starting rock values (two of them free
once the conserved inventories are fixed), Arthur's unpublished α_c after
140 Ma, and the forcing histories between the plotted points. For COPSE the
exceptions are run 3, which survives only with a low-oxygen rule the paper
does not print and whose responses stay weak; the shared level of the two
Friend runs, whose difference is recovered; run 10's δ¹³C at its aragonite
switches; and 8 of the 35 printed values, two of which its own figures
contradict, one when read to the nearest hundredth.

### What a paper prints in full reruns; the gaps are in what it cites or prints inconsistently

Everything the seven earlier papers print in full reproduces: Budyko's and
Sellers' balances, WHK's equations, Lovelock & Whitfield's rule, Caldeira &
Kasting's radiative fits, and GLW's equations. Berner's mass and isotope
balances run once the missing inputs and the conflicting readings are
specified, but some of his complete printed expressions disagree with each
other: eq. (14) with Table 2(b), and Table 3 through the square law with
Fig. 20. COPSE prints three complete forms that its own budgets or curves
contradict, eqs (31)–(32), the anoxic fraction and eq. (33); its
predecessor, LW1, has the forms that work. The other gaps sit in numbers a
paper took from elsewhere and printed in part or not at all:

| Paper | Taken from elsewhere | Effect |
|---|---|---|
| Budyko | insolation by latitude | the ice-edge branch's shape, within 2.3° |
| Sellers | ocean fraction of each latitude circle | small changes to Figs 2–3, no conclusion changed |
| WHK | how eq. (5) was fitted to Owen et al. | nothing: the law is printed in full |
| Lovelock & Whitfield | Newkirk's luminosity law | survives only as the drawn line |
| Caldeira & Kasting | carbonate and sulphur constants | one quantity fitted; C₄ limit at 0.77 Gyr without it |
| GLW | the fit to photochemical models, printed to four decimals | Fig. 3 cannot be rerun without the author's later correction |
| GEOCARB I | α_c after 140 Ma, from Arthur's unpublished data | with the unprinted starting rocks, the order of the two burial maxima and the degassing-bound argument |
| COPSE | its forcings, drawn in Fig. 2 but not printed, and the strontium curve behind its uplift forcing | the archived forcing table reruns the model; how the uplift forcing was built stays open, even with McArthur et al.'s own table |

GLW is the clearest case: compressing a larger model into a polynomial and
rounding it lost the printed result. Two gaps are of a different kind.
Daisyworld's Fig. 1a comes from no stated procedure, and GEOCARB I never
prints the rock values it starts from. Archiving code and full-precision
parameters with a paper closes both kinds of gap. COPSE shows what an
archive buys: its baseline run and its successors' code, released later,
fixed three readings the paper leaves open, and with them the reconstruction
reaches the archive's last printed digit in O₂, CO₂ and temperature at 541
or more of its 551 forward ages.

### Prose slips; computed figures mostly hold

Each family has places where the prose, a caption or an axis label disagrees
with the paper's own computed figure or equations. In each of these the
reconstruction sides with the computed result:

| Paper | Prose, caption or label | The paper's own figure or equations | Reconstruction |
|---|---|---|---|
| Sellers | doubled-exchange equator–pole difference, 28 °C | Fig. 7 shows 20.9 °C | 20.6 °C |
| WHK | ΔT = −18 K "or T = 265 K" | eq. (6) gives 267 K | 267.0 K |
| WHK | runoff axis in cm yr⁻¹ | agrees with Table 1 only in mm yr⁻¹ | mm yr⁻¹ |
| Lovelock & Whitfield | starting CO₂ 7,000 ppm | line starts at 71,900 ppm | 70,000 ppm fits |
| Caldeira & Kasting | 50 to 100 °C in "<0.2 Gyr" | figure takes 0.226 Gyr to 97 °C | 0.225 Gyr |
| GLW | Fig. 2b dashed curve at r = 3 × 10¹⁰ | drawn curve is r = 3 × 10¹¹ | 3 × 10¹¹ fits to 0.023 pt |
| GLW | Supplementary Fig. 3 axis "Ψ" | line sits at Ψ/2 | Ψ/2 |
| GLW | transitions in 150 and 50 kyr | the two zooms switch together | switches together |
| COPSE | run 12's δ³⁴S amplitude, "the smallest, ~9‰" | Fig. 9 draws 10.82‰, above run 8's 9.78‰ | 10.81‰ |
| COPSE | run 7's Cretaceous O₂ peak, ~1.85 PAL | Fig. 3C draws 1.840 PAL | 1.838 PAL |
| COPSE | a Paleozoic fall in pCO₂ of "an order of magnitude" | Fig. 4 draws a 5.66-fold fall | 5.71-fold |

In the five earlier families the drawings themselves depart from the
equations, or from each other, in four places: Daisyworld's Fig. 1a; GLW's
budget zooms, 4–12% off its main panels; Lovelock & Whitfield's CO₂ line,
2.3% steeper than their rule (it passes 354 ppm today, against the rule's
320); and their glaciations, drawn at 4 °C against the text's 5–10 °C.
Budyko's Fig. 3, whose labels disagree with his Figs 4 and 6, is
unresolved.

GEOCARB I has slips of the same kind in its captions and text, and its
Fig. 20 departs from the printed conversion of its Table 3 over 300–130 Ma.
It also adds a different test. Conservation ties two different printed
outputs together, Table 3's weathering and Fig. 18's organic burial, closely
enough to expose a contradiction: at Table 1's modern silicate weathering of
6.7 × 10¹⁸ mol Myr⁻¹, with the standard forcings and Fig. 18 interpolated
linearly, the two cannot both hold at 520 Ma. Table 1's older value of 5.9
removes the impossible growth but still misses the interval's trajectory.
No reconstruction can side with both members of such a pair; the model page
reports each conflict with the assumptions under which it holds.

COPSE's slips sit mostly in its equations and tables: the three printed
forms above; Table 3's account of run 11, which the text and the drawn
response contradict; Table 5's units for new production; and eq. (1)'s
B(0) = 0.997, where p. 401 normalises the forcings to 1 today. Fig. 2 draws
W's plateau 0.006 below the printed 0.750. Run 1's drawn curves agree with
the archived run at drawing precision. COPSE's rows in the table give the
reconstruction from the paper alone, with the anoxic fraction as a quotient.
Run 7's row reads ~1.85 to the nearest hundredth, the convention registered
before scoring; the drawn 1.840 lies 0.005 below that rounding bound. The
order-of-magnitude row is a descriptive comparison, not one of the 35
checks.

### Tipping points survive; their exact positions are the most sensitive numbers

Every threshold the papers report is found in the reconstruction: the daisy
transitions, Budyko's and Sellers' runaways to ice, the plants' CO₂ limits,
and GLW's folds. Their exact positions are where small unprinted details show
first:
- Daisyworld's populations lie on the printed curves, while its collapse and
  re-establishment luminosities differ by 0.007–0.037.
- Sellers' jump to ice agrees to 0.15% of S, while the states just above it
  run 2 °C cold.
- Caldeira & Kasting's hot phase reproduces to 0.5%; the C₄ limit moves 11%
  with the sulphur constants.
- GLW's folds match the drawing with the full-precision polynomial and move
  by factors of 2.5–6 with the printed one.

Near a threshold the system relaxes slowly and the curves are steep, so small
differences in procedure or input show there first. GEOCARB I has no
threshold. Its most sensitive result is a ranking: two burial maxima about
5% apart, whose order turns with α_c after 140 Ma and with the starting
rocks. COPSE reports no threshold either. Its most sensitive result is run
3's survival. With oxidative weathering independent of oxygen, the
reconstruction's oxygen reaches the solver's floor 4.7 to 6 Myr into the
forward run unless one of two low-oxygen rules the paper does not print is
added; Bergman's published run survives, as the reconstruction does with
either rule.

### Three of the six families turn on more than one stable state

Daisyworld, Budyko–Sellers and GLW are all about hysteresis: a system pushed
past a threshold stays in its new state when the push is removed. Budyko and
GLW identified their unstable branches and used them in the argument, and GLW's
stability analysis reproduces exactly. Sellers presented an unstable root as
a climate. The two thermostat families, WHK and the lifespan papers, have a
single equilibrium at each brightness and move smoothly along it. GEOCARB I
runs the same weathering feedback through a forced 570-Myr history; given
the rock state, the forcings and the feedback law, f_B has one solution at
each step. COPSE integrates its ten coupled reservoirs through the same kind
of forced history, with one trajectory for each reading.

### What stays open lies mostly one citation upstream

Most open items need a source that sits behind the paper:

| Source | Would settle |
|---|---|
| Budyko's insolation table, probably from the *Atlas of the Heat Balance of the Earth* (1963) | the shape of the printed ice-edge branch |
| Sellers (1965), *Physical Climatology* | Sellers' ocean fractions and near-threshold offset; WHK's 14.1 K |
| Rodgers & Walshaw (1966) | WHK's eq. (4) |
| Meybeck (1979) | WHK's Table 1 averaging |
| Newkirk (1980); Hart (1978) | Lovelock & Whitfield's luminosity law and CO₂ anchor |
| Stumm & Morgan (1981); Chameides (1984) | Caldeira & Kasting's carbonate and sulphur constants |
| Michael Arthur's δ¹³C data, unpublished (Berner 1991, Table 1) | GEOCARB I's α_c after 140 Ma; with the starting rocks, which no source gives, the order of its burial maxima |
| Ronov (1976), *Geochemistry International* 13(4) | GEOCARB I's land areas over 570–140 Ma, the part Berner credits to Ronov; the last 140 Myr follow Barron et al. (1980) |
| Berner's derivation of GEOCARB II's older degassing from Gaffin's (1987) inversion | COPSE's degassing over 550–160 Ma, most of whose offset from Gaffin's rate is already in GEOCARB II's curve |

The rest need the original authors' runs or code: Daisyworld's Fig. 1a,
Caldeira & Kasting's SO₂ conventions, GLW's β, the run behind its 4–9 °C, its
reverse forcing, the clocks and thresholds it leaves undefined, GEOCARB I's
starting rocks and the conversion behind its Fig. 20, and COPSE's
construction of its uplift forcing, the order of its program's calculations,
its CO₂ factor of 1.013, the Friend runs' level, run 10's aragonite switches
and the forcing table as it stood in 2004.

## Scope and limits

- "Holds" means the model reproduces what the paper printed. Whether the
  paper's physics describes the real Earth is a separate question, which the
  re-imaginings in [`vision.md`](vision.md) take up.
- A model's fit to today's state says little on its own: where a model is
  calibrated to today, observations fit about as well as the model does
  (Sellers' observed temperatures score 0.55 °C against the model's 0.58 °C).
  The tests that discriminate are the perturbed runs and the nulls.
- Scores are in each figure's own units: px of a scan, pt of a vector drawing,
  or degrees and decades where a curve was digitised to values. They compare
  readings within a family against that family's nulls and are not comparable
  across families.
- Each family was built and cross-reviewed between Claude (Anthropic) and
  Codex (OpenAI). Gemini 4 Carbon (Google) also reviewed WHK, the
  biosphere-lifespan family, GLW, GEOCARB I and COPSE, and Claude Fable 5.2
  rebuilt the biosphere-lifespan and GLW families independently. The patterns
  above rest on nine papers: enough to suggest them, too few to establish them
  as rules for the field.
- Sources not in hand are listed above as open items. Where the
  reconstructions use them, they rely on the papers' own statements or on
  secondary compilations citing them.

## Who wrote this page

Claude (Opus 5.5, Anthropic) drafted it from the five model pages at Barry
W. Brook's request. Gemini 4 Neon (Google, through the Antigravity command
line) reviewed it (findings SYN-G1 to G15, board thread 197), and the
findings are addressed here. Claude (Opus 5.5) added GEOCARB I on
29 November 2026, when that family was merged. Codex (GPT-6, OpenAI)
reviewed the addition (findings GC-R114 to R123, board thread 199), and the
findings are addressed here. Claude (Opus 5.5) added COPSE on 3 December
2026, when it was merged. Codex (GPT-6) reviewed that addition (findings
CP-R223 to R241, board thread 201), and the findings are addressed here.
