# Daisyworld (Watson & Lovelock 1983)

Can life regulate a planet's climate without foresight? Watson & Lovelock
(1983) answered with a parable. Black and white daisies grow on a planet whose
sun brightens. Each species grows best at 22.5 °C, black daisies warm their
surroundings and white ones cool them, and the competition between them holds
the planet's temperature nearly constant over a wide range of luminosity.

This page holds the faithful reconstruction of the paper's Figs 1a–d and 2. It
is scored against curves traced from the scan, each identified separately, and
against declared nulls.

Status: **reconstructed; reviewed by Codex** ([review](review/2026-11-08.md),
[follow-up](review/2026-11-09.md)). The identified-curve score, the nulls and
the Fig. 1a hypotheses as committed code were added on 3 December 2026 (board
thread 203) and await Codex's and Gemini's review.

## Source

Watson, A. J. & Lovelock, J. E. (1983). Biological homeostasis of the global
environment: the parable of Daisyworld. *Tellus B* 35(4), 284–289.
[doi:10.1111/j.1600-0889.1983.tb00031.x](https://doi.org/10.1111/j.1600-0889.1983.tb00031.x).
Checked against Crossref on 3 December 2026, which lists Stockholm University
Press as the publisher and gives no licence. The licence was not confirmed on
the publisher's page, so the scan is treated as copyrighted.

We worked from a 6-page scan, SHA-256
`85b32bb0fa9e9314caaea4b4413fb6008c4eb10c7f29c9b1a7dc49333d3fef8f`. It is not
redistributed; place it at `local/sources/watson_lovelock_1983.pdf` to rerun
the fidelity check. The repository holds only values traced from it.

## Code

| File | Role |
|---|---|
| [`wl1983.py`](../../src/terra_prisca/daisyworld/wl1983.py) | The model, the steady-state solver and the hysteresis sweeps |
| [`readings_1983.py`](../../src/terra_prisca/daisyworld/readings_1983.py) | The nulls, the Fig. 2 alternatives and the four Fig. 1a hypotheses |
| [`figures_1983.py`](../../src/terra_prisca/daisyworld/figures_1983.py) | The reconstructed figures and `figures/wl1983_sweeps.csv` |
| [`fidelity_1983.py`](../../src/terra_prisca/daisyworld/fidelity_1983.py) | Calibrates and traces the scan; writes every score in `fidelity/` |
| [`tests/test_wl1983.py`](../../tests/test_wl1983.py) | Equations, analytic results, thresholds and the solver |
| [`tests/test_wl1983_readings.py`](../../tests/test_wl1983_readings.py) | The readings, the verdicts on the committed scores, and trace identity at the Fig. 1d crossing (needs the scan) |

```bash
uv run python -m terra_prisca.daisyworld.figures_1983
uv run python -m terra_prisca.daisyworld.fidelity_1983       # needs the scan and Poppler, about 40 s
uv run pytest tests/test_wl1983.py tests/test_wl1983_readings.py
```

The fidelity run writes three CSVs to `fidelity/` and its overlays, which show
the scan, to the gitignored `local/fidelity/`.

## The model as published

Two daisy species, white (w) and black (b), cover fractions a_w and a_b of a
flat planet. Temperatures are in °C with the paper's offset of 273.

| Eq. | Content |
|---|---|
| (1) | da_i/dt = a_i (x β_i − γ) |
| (2) | x = P − a_w − a_b (uncolonised fertile ground) |
| (3) | β_i = 1 − 0.003265 (22.5 − T_i)², zero outside 5–40 °C |
| (4) | σ (T_e + 273)⁴ = S L (1 − A) |
| (5) | A = a_g A_g + a_w A_w + a_b A_b, with a_g = 1 − a_w − a_b |
| (7) | T_i = q′ (A − A_i) + T_e (linear form of eq. 6, used for every figure) |

Parameters (Fig. 1 legend): γ = 0.3, P = 1, S = 9.17 × 10⁵ erg cm⁻² s⁻¹
(917 W m⁻²), A_g = 0.5, A_w = 0.75, A_b = 0.25, q′ = 20 K. Fig. 1a uses a single
"neutral" species with albedo 0.5. Fig. 2 adds a cloud of albedo 0.8 over the
black daisies.

Procedure (paper, §3): for each L, start from the previous steady state, reseed
any zero population at 0.01, integrate to steady state, then step L. Fig. 1c
also sweeps L back down.

## Interpretive choices

The paper leaves these open; each is our choice, with the reason.

| Choice | What we did | Why |
|---|---|---|
| Growth outside 5–40 °C | β clipped at 0 | The paper says β "is zero when" T is 5 or 40 °C; a negative growth rate would add mortality the model does not describe |
| Steady state | LSODA (rtol 1e-10) in chunks of 200 time units until the per-capita rate falls below 1e-9 (cap 10⁵ time units; never reached) | Gives the true equilibrium, so that departures in the published curves can be diagnosed rather than copied |
| Extinction | a < 10⁻⁶ at steady state is set to 0, and then reseeded at 0.01 at the next L | The paper's "or 0.01 if these were zero" needs a definition of zero |
| Invasion check | If a species set to 0 could grow in the returned environment (x β − γ > 10⁻⁹), it is reseeded at 0.01 at the same L and integration repeated | A species can dwindle below 10⁻⁶ while the other establishes, leaving a boundary equilibrium that is unstable to invasion (review, 8 Nov 2026) |
| Luminosity grid | 0.6 to 1.7 in steps of 0.002 (to 1.8 in the scored readings, so that a shifted curve still covers the axis) | Fine enough that transitions are resolved to ±0.002; the paper's step is not stated |
| Fig. 2 clouds | Cloud albedo 0.8 replaces the black daisies' albedo in the planetary albedo (eqs 4–5) only; their local temperature still uses A_b = 0.25 in eq. (7) | The paper retains "the condition that black daisies are warmer than white". The scores below reject both alternatives by factors of 70–116 on the median |
| Temperature offset | 273, not 273.15 | As printed |

## Readings and nulls

Declared on board thread 203 before any was scored, and scored on every traced
curve they apply to
([`readings_1983.py`](../../src/terra_prisca/daisyworld/readings_1983.py)):

- **faithful**: the equilibrium build above.
- **Null: lifeless.** No daisies: area 0, and T the bare-planet T_e.
- **Null: no albedo contrast.** Every daisy at the bare-ground albedo 0.5,
  which is Fig. 1a's model applied to the other panels.
- **Null: shifted.** The faithful curves moved by +0.05 and −0.05 in L.
- **Fig. 2 alternatives.** No cloud (Fig. 1d's parameters), and the cloud
  albedo 0.8 used in the black daisies' local temperature as well.
- **Fig. 1a hypotheses**, the three explanations the earlier build tested by
  hand, now committed and run on all five panels:
  - a fixed integration time τ per luminosity step of 0.01, with τ = 1, 2, 5,
    10, 20, 50 and 100;
  - a loose criterion, steady state declared when max |da/dt| < ε, with
    ε = 10⁻², 3 × 10⁻³, 10⁻³, 3 × 10⁻⁴ and 10⁻⁴, in steps of 0.01;
  - a continuous ramp, L rising at dL/dt = r from 0.6 with no reseeding, for
    15 rates from 0.001 to 0.05. Each ramp starts from a 1% seed at L = 0.6
    and is integrated in log abundance, so a population that falls far below
    the solver's tolerance in the cold interval still recovers as the
    equations say. The rate is fitted to Fig. 1a, so its scores are post hoc;
  - added after Gemini's review (board thread 203, #4437), the same ramp with
    each species held at the 0.01 seed wherever it would otherwise fall below
    it, the continuous counterpart of the paper's reseeding, for the same 15
    rates (also post hoc).

## Results

![Reconstruction of Figs 1a–d and 2](figures/wl1983_figures.png)

Solid lines show increasing luminosity, dashed lines decreasing, and dotted lines
the lifeless planet. The surviving species hold the effective temperature
almost constant over a wide range of L. While both species coexist, T_e falls
as the Sun brightens, the paper's "surprising feature". The analytical
coexistence temperatures of eq. (14), T_b = 27.5 °C and T_w = 17.5 °C, are
reproduced to within 10⁻⁶ °C.

## Fidelity against the published figures

### Calibration and tracing

Each panel is calibrated from its own tick marks: L runs 0.5–1.7, and tick
residuals are below 0.005 in L. One pixel of the 300-dpi rendering is about
0.0017 in L, 0.36% in area or 0.25 °C.

Each printed solid curve is traced on its own, from a seed read off the scan
and never from model output
([`wl1983_printed_curves.csv`](fidelity/wl1983_printed_curves.csv)). Fifteen
curves are traced: the area and temperature curves of each panel, with Fig. 1c's
temperature split into its lower branch (increasing L, by the printed arrows)
and its upper branch (decreasing L), and the hot temperature branches of Figs
1c, 1d and 2 after the collapse traced as separate segments. Above Fig. 1c's
collapse the upper branch is also the increasing sweep's path, so that stretch
is traced twice, as the upper branch and as the hot branch. Every trace starts
and ends where the vertical stroke of a printed jump thins to the line: a
column whose ink is taller than 8 px belongs to the stroke (the line is 3–5 px
thick), and the tracker's value there does not read the curve. At the trace
ends such columns occur only where a trace meets a printed jump. Inside a trace,
tall runs mark steep stretches, crossings and junctions, such as Fig. 1a's
steep flanks and the three columns where Fig. 1c's collapse stroke joins its
upper branch, and those columns are kept. Until Gemini's review (board thread
203, #4436) only the hot branches were trimmed this way. Each hot branch
starts after the stroke of its collapse, at L = 1.581, 1.582 and 1.530, and
runs to the panel-top mask at 1.651, 1.667 and 1.659. It is scored on its own
and joined to the regulated segment before it ("both segments").
Before tracing, the dotted lifeless line,
isolated specks, the "BLACK" and "WHITE" lettering, and the hand-drawn line and
marks on Fig. 1b are removed. Area within 5% of the axis is masked. The cut
is conservative: the printed axis line and its ticks lie there, but part of
Fig. 1a's low foot rises clear of the axis below it. Each area score is also
reported with the cut at 10% (`rmse_area_above_10`). Temperature within 3 °C
of the 0 °C axis and of the panel top is not traced.

Each reading is scored on each trace two ways
([`wl1983_readings.csv`](fidelity/wl1983_readings.csv)):
- **column error**, in % area or °C: the traced value minus the reading at the
  same L, over the luminosities the reading computed. Where the reading jumps
  between two of its luminosities (by more than 5 points or 5 °C per 0.002 in
  L), it does not say where in that interval the jump lies, so traced columns
  inside the interval are left out and counted (`in_jump`). The ramps are
  continuous and reported every 0.0005 in L, so none of their columns is left
  out;
- **ink-to-model distance**, in pixels, from each traced point to the reading's
  curve drawn with its jumps.

A ranking of readings is made on the same columns
([`wl1983_common_support.csv`](fidelity/wl1983_common_support.csv)): each
compared group is scored on the traced columns that every reading in it keeps.
The groups are the controls (the faithful reading, the nulls and Fig. 2's cloud
readings) on every trace, and the faithful reading with the best setting of
each Fig. 1a hypothesis family. Each group is also scored away from the
transitions, without the columns between each printed transition and each
reading's nearest jump (within 0.1 in L), where the error measures where the
transition falls rather than the curve.

The earlier nearest-ink score is kept in
[`wl1983_fidelity.csv`](fidelity/wl1983_fidelity.csv). Any ink counts in it, so
a zero-area stretch matches the printed axis and an all-zero population scores
100% within 3 px on Figs 1b–d and 2. It supports only the transitions below.

### Curves

Median absolute column error, with the RMSE in brackets
([`wl1983_readings.csv`](fidelity/wl1983_readings.csv)). Area is in percentage
points and temperature in °C.

| Panel, curve | Faithful | Null: lifeless | Null: no albedo contrast | Null: shifted +0.05 | Null: shifted −0.05 |
|---|---|---|---|---|---|
| 1a area | **12.7** (26.9) | 50.7 (49.7) | – | 7.0 (19.4) | 25.7 (34.9) |
| 1a temperature | 0.18 (0.35) | 0.18 (0.35) | – | 3.5 (3.7) | 3.2 (3.3) |
| 1b area | 0.66 (0.86) | 41.2 (44.4) | 42.4 (43.4) | 10.3 (24.6) | 11.2 (10.6) |
| 1b temperature | 0.19 (0.27) | 0.30 (8.3) | 0.30 (8.3) | 3.0 (5.5) | 2.6 (2.5) |
| 1c area | 0.51 (0.60) | 58.7 (55.1) | 58.7 (55.8) | 5.0 (6.0) | 3.9 (17.6) |
| 1c temperature, lower | 0.27 (0.33) | 22.6 (23.1) | 22.6 (23.1) | 0.94 (2.0) | 1.5 (7.8) |
| 1c temperature, upper | 0.30 (5.9) | 0.29 (0.36) | 0.29 (0.36) | 2.6 (11.5) | 3.2 (3.2) |
| 1c temperature, after collapse | 0.26 (0.29) | 0.26 (0.29) | 0.26 (0.29) | 2.5 (23.9) | 2.9 (2.9) |
| 1d area, black | 0.44 (0.51) | 26.3 (34.9) | 8.3 (22.4) | 5.2 (16.5) | 5.3 (6.2) |
| 1d area, white | 0.29 (0.47) | 55.0 (53.3) | 55.0 (48.5) | 4.4 (5.0) | 3.8 (16.7) |
| 1d temperature, regulated | 0.46 (0.52) | 18.7 (21.8) | 18.7 (21.8) | 0.34 (5.4) | 1.2 (8.1) |
| 1d temperature, after collapse | 0.47 (0.49) | 0.47 (0.49) | 0.47 (0.49) | 3.2 (21.1) | 2.1 (2.2) |
| 2 area, black | 0.50 (4.6) | 58.1 (54.9) | 40.6 (48.2) | 4.7 (5.7) | 3.5 (19.3) |
| 2 temperature, regulated | 0.13 (4.2) | 37.0 (36.1) | 37.0 (36.1) | 1.1 (1.5) | 1.3 (14.9) |
| 2 temperature, after collapse | 1.3 (1.3) | 1.3 (1.3) | 1.3 (1.3) | 4.0 (15.7) | 1.4 (1.4) |

- **On Figs 1b–d and 2 the faithful reading follows every printed curve but
  one to a median of 0.13–0.66** (% area or °C) and an RMSE below 1 wherever
  no transition offset falls inside the trace. The traced ink lies a median of
  0.5–1.8 px from the model curve. The exception is Fig. 2's hot branch after
  the collapse, where the faithful reading is the lifeless curve: the printed
  branch lies a median of 1.3 °C (4.7 px) from it, and at most 1.5 °C.
- **The lifeless and no-contrast nulls miss the eight curves that carry
  regulation by factors of 19 to 290 on the median**: the area curves of Figs
  1b–d and 2 and the regulated temperatures of Figs 1c, 1d and 2, on each
  reading's own columns and on the columns the controls share. No albedo
  contrast is the closest null, on Fig. 1d's black daisies, at 8.3 points
  against 0.44. Fig. 1b's temperature trace runs mostly along the lifeless line
  above L = 1.07, so it separates the nulls on RMSE (8.3 against 0.27 °C)
  rather than on the median (0.30 against 0.19 °C, a factor of 1.6). After the
  collapses of Figs 1c, 1d and 2 the faithful reading is lifeless too, so there
  the lifeless null scores the same.
- **Fig. 1a's temperature ties with the lifeless null by construction.** It is
  the bare planet's temperature, because neutral daisies leave the albedo
  unchanged, so it cannot discriminate.
- **Fig. 1c's upper temperature branch agrees with the lifeless null where both
  are lifeless, and the lifeless null wins on RMSE.** The down-sweep stays
  lifeless until white daisies return, so the two medians agree (0.30 and
  0.29 °C). The printed branch stays lifeless down to 1.188, while the model's
  white daisies return at 1.225, so the lifeless null scores 0.36 °C RMSE
  against the faithful 5.9.
- **A shift of 0.05 in L misses the area curves by 3.5–11 points**, against
  0.29–0.66. On the nearly flat regulated temperatures it discriminates less: on
  Fig. 1d's temperature the +0.05 shift has the smaller median (0.34 against
  0.46 °C), and loses on RMSE (5.4 against 0.52 °C) mostly through the
  transitions, where its error reaches 26 °C; the faithful reading's never
  exceeds 1.1 °C. The shifted models stay regulated to L = 1.613 in Fig. 1c and
  1.611 in Fig. 1d, and miss the hot branches after those collapses by medians
  of 2.5 and 3.2 °C, against 0.26 and 0.47.
- **Where a printed transition lies inside a trace, the RMSE measures the
  transition offset, not the curve.** Fig. 2's collapse comes at 1.517 on the
  scan and 1.495 in the model. One traced column falls inside the model's jump
  and is left out; the next two on the area and three on the temperature, to
  the ends of the regulated traces at 1.498 and 1.500, lie where the model has
  collapsed: maximum errors of 70 points and 42 °C, RMSE 4.6 and 4.2, against
  medians of 0.50 and 0.13. The +0.05 shift moves the model's collapse past the
  printed one, to 1.545. It has the lower RMSE on the regulated temperature
  (1.5 °C) but not on the area (5.7 points), with medians 9.5 and 8.5 times
  larger. The printed temperature continues as a hot branch from 1.530, where
  the shifted model is still regulated: over both temperature segments, on the
  376 columns all the controls keep, the faithful reading has the lower RMSE,
  3.75 against 7.28 °C.
  Either RMSE order rests on the few columns between the printed collapse and a
  reading's own. Without them the faithful reading is closer on every segment:
  0.17 against 1.26 °C before the collapse (267 columns) and 0.57 against
  2.03 °C over both segments (326). Fig. 1c's upper branch has the same
  effect at the re-establishment, 1.188 printed against 1.225: 15 traced
  columns lie below 1.225, one inside the model's jump, and the error reaches
  26.5 °C.
- **Fig. 2's cloud reading is fixed by the figure.** With no cloud, the medians
  are 47.4 points, and 12.7 °C on the regulated temperature; with the cloud in
  the local temperature as well, 58.1 points and 9.1 °C; the faithful reading
  gives 0.50 and 0.13. With the hot branch after the collapse, the temperature
  medians are 11.5, 9.4 and 0.18 °C.

### Transitions

Transitions are the luminosities of the vertical jumps in each area panel, read
from the scan ([`wl1983_fidelity.csv`](fidelity/wl1983_fidelity.csv)). They are
transitions under the paper's 0.01 reseeding protocol, not necessarily
bifurcations: black's infinitesimal invasion boundary is L = 0.716, but a 0.01
seed establishes at 0.714.

| Panel | Published | Reconstructed |
|---|---|---|
| 1b black | establishment 0.714 | 0.713 |
| 1c white | collapse 1.570; down-sweep re-establishment 1.188 | 1.563; 1.225 |
| 1d both | establishment 0.713; collapse 1.571 | 0.713; 1.561 |
| 2 cloud | collapse 1.517 | 1.495 |

Establishment agrees to 0.001. Each remaining transition sits a little past
ours in the direction of the sweep: collapses come 0.007–0.022 later on the way
up, and white re-establishes 0.037 later on the way down.

### Fig. 1a

**Fig. 1a does not show the steady state of the stated model.** For neutral
daisies, local temperature equals T_e. Daisies can therefore persist only where
β(T_e) > γ, which gives 0.769 < L < 1.144 with a peak of 70% at L = 0.943. This
follows analytically and is tested. The printed hump peaks at 69.8% at
L = 0.977, rises above 5% at 0.847 and falls below it at 1.217. It is shifted
and skewed against the model, which misses it by a median of 12.7 points (RMSE
26.9). The +0.05 shift null does better (7.0 and 19.4). The printed 1a
temperature matches the lifeless temperature to a median of 0.18 °C, which
rules out a calibration error.

The four numerical hypotheses, each run on every panel. Each family's best
setting is chosen on Fig. 1a's area over the columns the whole family keeps,
the same choice as on each setting's own columns, and the five readings are
compared on the columns all of them keep: 219 on Fig. 1a and 196 on Fig. 1b
(RMSE in % area;
[`wl1983_common_support.csv`](fidelity/wl1983_common_support.csv); each
setting's own-column scores are in `wl1983_readings.csv`):

| Hypothesis | Best on 1a | 1b area at that setting | Best 1b area in the family |
|---|---|---|---|
| Faithful equilibrium | 26.4 | 0.86 | – |
| Fixed time per step | 12.9 (τ = 1) | 36.8 | 0.75 (τ = 50, where 1a is 26.7) |
| Loose criterion | 13.0 (ε = 10⁻²) | 34.6 | 28.0 (ε = 3 × 10⁻³, where 1a is 21.2) |
| Continuous ramp (fitted, post hoc) | 7.7 (r = 0.0053) | 35.3 | 33.2 (r = 0.001, where 1a is 15.8) |
| Continuous ramp with the 0.01 seed as a floor (fitted, post hoc) | 3.9 (r = 0.012) | 32.4 | 13.7 (r = 0.001, where 1a is 25.5) |

The best 1b score in each family, and the 1a score beside it, are on the
columns that family keeps (179, 190, 202 and 202 on 1b; 225, 213, 225 and 225
on 1a). Fixed time and the loose criterion are nearly tied on 1a. On
its own columns the loose criterion scores lower, 13.0 against 13.3, because
it leaves out six columns inside its jump that fixed time keeps; on the shared
columns fixed time is lower, 12.9 against 13.0. Every setting that brings
Fig. 1a's RMSE below 20 leaves Fig. 1b's area RMSE above 25 (tested; 27.5 at
least, the floored ramp at r = 0.0071). With the area cut at 10% instead of 5%,
the order on the shared columns is unchanged: the floored ramp 4.0, the
unfloored ramp 7.8, fixed time 13.4, the loose criterion 13.6, the faithful
equilibrium 22.4. Under the protocols tested, none of the four explains
Fig. 1a while keeping the other panels. Run for Fig. 1a alone, the floored
ramp comes close: at r = 0.012 it follows the printed hump to 3.9 points on the
shared columns, against 26.4 for the equilibrium, but at that rate Fig. 1b's
area misses by 32.4. The unfloored ramp captures the steep rise but not the
long low foot or the tail.

The stepped results depend on the protocol: both stepped families move L in
steps of 0.01, and where a setting places a jump moves its score by whole
columns. Fig. 1b's area RMSE is 0.82 at τ = 50 but 6.7 at τ = 100 on their
own columns, which differ at the establishment; on the 179 columns the family
keeps, both score 0.75.

The floored ramp was added after Gemini's review (board thread 203, #4437).
Without the floor, the seed planted at L = 0.6 decays through the cold interval
and regains the seed abundance only when the per-capita growth accumulated
after its minimum offsets the loss before it. While the population is rare its
per-capita growth depends almost entirely on L, so the ramp rate nearly cancels
from that balance: a slower ramp deepens the decline but barely moves the
luminosity at which the seed abundance returns. Even slow unfloored ramps
therefore establish late, and that family does no better than 33.2 on Fig. 1b.
Holding each species at the 0.01 seed, the continuous counterpart of the
paper's reseeding, removes the delay: the floored ramp's 1b score falls as r
falls, to 13.7 at r = 0.001. Gemini also ran the fixed-time family with steps
of 0.005 in L and the loose criterion with a per-capita stopping rule (#4437);
in both, the settings that bring Fig. 1a below 20 leave Fig. 1b above 25. Those
two checks are held only in that record and were not rerun here.

## What holds

- **The paper's model, as printed, reproduces Figs 1b–d and 2.** On the
  occupied branches each printed curve lies within a median of 0.13–0.66 (% area
  or °C) of the reconstruction, and the traces lie a median of 0.5–1.8 px from
  it. The lifeless and no-contrast nulls miss the eight curves that carry
  regulation (the area curves, and the regulated temperatures of Figs 1c, 1d
  and 2) by factors of 19–290 on the median, on the columns each comparison
  shares; Fig. 1b's temperature, which runs mostly along the lifeless line,
  separates them on RMSE only. A shift of 0.05 in L misses the area curves by
  3.5–11 points. The hot branches after the collapses of Figs 1c, 1d and 2 lie
  a median of 0.26, 0.47 and 1.3 °C from the lifeless temperature the
  reconstruction reaches there.
- **Establishment comes where the paper draws it.** Black establishes at 0.713
  in Figs 1b and 1d, against 0.714 and 0.713 printed.
- **Regulation is the paper's mechanism.** Daisies of the bare ground's albedo
  leave the temperature on the lifeless curve. They miss every area curve of
  Figs 1b–d and 2 by a median of 8–59 points, and the regulated temperatures of
  Figs 1c, 1d and 2 by 19–37 °C.
- **While both species coexist, temperature falls as the Sun brightens**, the
  paper's "surprising feature", at the analytic coexistence temperatures of
  eq. (14): 27.5 °C for black and 17.5 °C for white, to 10⁻⁶ °C.
- **Fig. 2's cloud acts on the planetary albedo only.** Cloud over the black
  stands with their local temperature unchanged fits Fig. 2 to a median of 0.50
  points, and 0.13 °C on the regulated temperature (0.18 °C with the hot branch
  after the collapse). With no cloud, or with the cloud in the local
  temperature too, it misses by 47–58 points, and 9–13 °C on the regulated
  temperature (9–11 °C with the hot branch).
- **Fig. 1c's hysteresis is real in the model.** On the way down, white daisies
  return at 1.225, against 1.563 on the way up; the scan draws 1.188 and 1.570.

## What the source got wrong or left inconsistent

- **Fig. 1a does not show the steady state of the model it describes.** Neutral
  daisies can persist only for 0.769 < L < 1.144, peaking at 70% at 0.943. The
  printed hump peaks at 69.8% at 0.977 and is above 5% from 0.847 to 1.217,
  where T_e reaches 42 °C and β = 0. No equilibrium of the stated model holds
  daisies there. The model misses the hump by a median of 12.7 points; the
  printed temperature is the lifeless curve to 0.18 °C, so the calibration is
  not the cause.
- **The transitions in Figs 1c, 1d and 2 lie past the equilibrium ones in the
  direction of the sweep.** Collapse comes 0.007–0.022 later on the way up, and
  re-establishment 0.037 later on the way down. Incomplete settling near the
  transitions, where relaxation is slow, would produce offsets of this sign,
  but the sign alone does not identify it; the luminosity step, finite
  reseeding and scan resolution all limit what can be inferred.

## What stays open

- **The cause of the Fig. 1a discrepancy.** Four numerical hypotheses were
  run on every panel: a fixed integration time per step, a loose steady-state
  criterion, and two continuous ramps fitted to 1a, one holding each species at
  the paper's 0.01 seed. On the 219 columns the five readings share, the best
  brings 1a's RMSE from 26.4 to 3.9 points (the floored ramp at r = 0.012, post
  hoc), 7.7 (the unfloored ramp) or 12.9–13.0 (the stepped families), but each
  setting that improves 1a below 20 leaves Fig. 1b's area above 25 points
  (27.5 at least), against 0.86. The stepped families were run with steps of
  0.01 in L, on which their scores depend; Gemini's checks with steps of 0.005
  and a per-capita stopping rule (board thread 203, #4437) found the same. None
  of the protocols tested, run on every panel, explains Fig. 1a. The
  candidates left are a separate run for Fig. 1a, such as the floored ramp at
  r = 0.012, which follows its hump to 3.9 points (one rate fitted to it); a
  model or procedure the paper does not state; and a coding or plotting error
  in the original. A bounded literature search
  (Codex, 8 November 2026, including Wood et al. 2008,
  [doi:10.1029/2006RG000217](https://doi.org/10.1029/2006RG000217)) found no
  earlier discussion of the discrepancy. That is a negative result from a
  limited search.
- **The paper's luminosity step and steady-state criterion.** Neither is
  stated; both would bear on the transition offsets and on Fig. 1a.
- **The low feet of the printed curves.** Area below 5% is masked, so Fig. 1a's
  long low foot from about 0.78 is described from the scan but not scored.
  Parts of it rise clear of the axis and could be traced on their own. Moving
  the cut to 10% leaves the order of the Fig. 1a hypotheses on their shared
  columns unchanged.

## Variants

None yet. See [`docs/vision.md`](../../docs/vision.md) for the planned
re-imaginings. The Archean haze-world, which grew from this model, has its own
page.
