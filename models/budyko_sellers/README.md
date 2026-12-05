# Budyko–Sellers energy-balance models

Two papers from 1969 found, independently, that the ice-albedo feedback can run
away: dim the Sun by a few per cent and ice spreads to the equator. They are
reconstructed here one at a time, [Budyko (1969)](#budyko-1969-faithful-reconstruction)
and [Sellers (1969)](#sellers-1969-faithful-reconstruction), each scored against
curves traced from its scan and against declared nulls.

Status: **reconstructed; cross-reviewed by Codex (BS-R1 to R10)** (board thread
167). Nulls for the present-day profiles, transports and Fig. 6 symbols, and
the closing sections, were added on 3 December 2026 (board thread 203) and
await Codex's and Gemini's review.

## Budyko (1969): faithful reconstruction

**Source.** Budyko, M. I. (1969). The effect of solar radiation variations on
the climate of the Earth. *Tellus* 21(5), 611–619.
[doi:10.3402/tellusa.v21i5.10109](https://doi.org/10.3402/tellusa.v21i5.10109)
(also registered as doi:10.1111/j.2153-3490.1969.tb00466.x; both checked against
Crossref). We worked from the 9-page PDF published by Tellus A, whose page
gives the licence as [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
([article page](https://tellusjournal.org/articles/10.3402/tellusa.v21i5.10109),
checked 14 November 2026; SHA-256
`4690e5238be7a2ea00ebd32703bcd3e25822f90e5647df58dd3829300706b120`). Place it at
`local/sources/budyko_sellers/budyko1969.pdf` to rerun the fidelity check. The
overlay figure below reproduces parts of the paper's Figs 3–6 under that
licence.

**Code.** All in [`src/terra_prisca/budyko_sellers/`](../../src/terra_prisca/budyko_sellers/):
- [`budyko1969.py`](../../src/terra_prisca/budyko_sellers/budyko1969.py): the model;
- [`figures_budyko1969.py`](../../src/terra_prisca/budyko_sellers/figures_budyko1969.py): the reconstructed figures and curve tables;
- [`scan_budyko1969.py`](../../src/terra_prisca/budyko_sellers/scan_budyko1969.py): calibrates the printed figures and traces their curves;
- [`fidelity_budyko1969.py`](../../src/terra_prisca/budyko_sellers/fidelity_budyko1969.py): the scores;
- [`digitise.py`](../../src/terra_prisca/budyko_sellers/digitise.py): shared tracing tools.

Tests are in [`tests/test_budyko1969.py`](../../tests/test_budyko1969.py).

```bash
uv run python -m terra_prisca.budyko_sellers.figures_budyko1969
uv run python -m terra_prisca.budyko_sellers.fidelity_budyko1969 local/sources/budyko_sellers/budyko1969.pdf
uv run pytest tests/test_budyko1969.py
```

### The model as published

Budyko's model is a set of algebraic balances, solved for one hemisphere at a
time. The paper assumes both hemispheres change alike. Radiation is in
kcal cm⁻² month⁻¹, temperature in °C, and Q is the radiation at the top of the
atmosphere at latitude φ.

| Eq. | Content |
|---|---|
| (1) | Outgoing long-wave I = a + BT − (a₁ + B₁T)n, an empirical fit to 260 stations |
| (2) | Q(1 − α) − I = A, where A is the gain or loss by atmospheric and oceanic transport |
| (3) | A = β(T − T_p), fitted in Fig. 2 |
| (4) | T = [Q(1 − α) − a + a₁n + βT_p] / (β + B − B₁n) |
| (5) | T_p = [Q_p(1 − α_p) − a + a₁n] / (B − B₁n) |
| (6) | ΔT_p = Q_p/(B − B₁n) · [(ΔQ_p/Q_p)(1 − α_p − 0.30S) − 0.30S] |
| (7) | Eq. (4) with Q scaled by (1 + ΔQ_p/Q_p) and T_p replaced by T_p′ + ΔT_p |

Parameters:
- a = 14.0, B = 0.14, a₁ = 3.0, B₁ = 0.10;
- cloud cover n = 0.50;
- β = 0.235;
- solar constant 1.92 cal cm⁻² min⁻¹.

Albedo is 0.32 at 0–60°, 0.50 at 70° and 0.62 at 80°. The ice edge is now at
72°N. Ice spreads to wherever T falls to the present temperature of the 72°
boundary. Its albedo is 0.62, and 0.50 at the boundary itself. In eq. (6),
S = lq, where:
- l is the fraction of the area that changes from ice-free to ice;
- q is the mean radiation in that band relative to the planetary mean.

Fig. 6 sets the albedo to 0.32 everywhere, to show a planet without polar ice.

**The equilibrium curve is solved exactly.** Eq. (7) is linear in ΔQ_p/Q_p for
a given ice edge φ₀. The radiation change that holds the edge at each latitude
is therefore exact, and no iteration is needed. The poleward branch is stable
and ends at a minimum of ΔQ_p/Q_p. There the ice runs to the equator, which is
the vertical drop in Fig. 5.

### Interpretive choices

The paper leaves these open. Each is our choice, with the reason. Four of them
were decided by the printed figures. The rejected alternatives are scored as
controls below.

| Choice | What we did | Why |
|---|---|---|
| Insolation by latitude, Q(φ) | Annual mean at the top of the atmosphere on a circular orbit, obliquity 23.45° | The paper gives no Q(φ) table. The critical point is sensitive to this: obliquities of 22° and 24.5° give runaway at −2.2% and −1.3% |
| Planetary albedo α_p in eqs (5)–(6) | The insolation-weighted mean of the zonal albedos, 0.332 | The paper derives eqs (4)–(5) "for the Earth as a whole A = 0" (p. 614), which holds only with this weighting: the area mean of T₀ then equals T_p exactly. The area mean of the albedos (0.341) leaves a net transport of 0.14 kcal cm⁻² month⁻¹, a 0.6 °C mismatch between T_p and the mean of T₀. With a 30-day month it fits all 9 curves worse; with a calendar month (our first reading, T_p = 15.1 °C) it fits 7 of 9 worse and beats this reading only on Fig. 4's T₁.₀ and Fig. 6's T_q |
| Month length in kcal cm⁻² month⁻¹ | 30 days, so Q_p = 20.74 | Not stated. With the conserving α_p it is decided by fit: 30 days gives T_p = 15.0 °C against the 14.9 °C printed in Fig. 5, and a calendar month (365.25/12 days) gives 17.3 °C and fits every temperature curve worse (RMSE 1.4–3.4 °C). The ice-edge branch and critical point do not depend on it |
| Present albedo by latitude | The stated values at 60°, 70° and 80°, interpolated linearly; 0.62 beyond 80° | As stated for Fig. 3. A step from 0.32 to 0.62 at 72° fits the T₀ curves worse (RMSE 0.75–2.85 °C against 0.52–2.39 °C) |
| Present T_p′ in eqs (4) and (7) | From eq. (5) | The paper computes it so; it then agrees with Fig. 5 |
| Temperature at which ice forms | Eq. (4) at 72° with the boundary albedo 0.50: −9.60 °C | Ice spreads to where T equals "the present temperature of the 72° boundary", and the paper puts albedo 0.50 at the boundary. Taking instead the present profile's own T₀ at 72° (albedo 0.524 by interpolation, −10.47 °C) or Fig. 3's observed curve at 72° (−9.81 °C) moves runaway to −2.31% or −1.81%, against −1.63% printed, and fits Fig. 5 worse. Their branches start below ε = 0 (at −0.67% and −0.16%), so they are scored only on the printed columns they cover; on those columns φ₀ RMSE is 6.5° and 1.7°, against 1.4° and 1.5° for this reading |
| Albedo when ice spreads | 0.62 poleward of the new edge, 0.50 at the edge itself, present values equatorward | "The albedo on the ice-covered area is equal to 0.62 and at the southern boundary … 0.50". Shifting the present albedo profile with the edge instead triggers runaway at −0.7% |
| Area basis of S | One hemisphere, standing for both | The paper assumes the hemispheres change alike. Counting the area over the whole globe halves the feedback and moves runaway to −5.1% |
| Planetary temperature after the ice moves | Eq. (6) as printed, with 0.30S over the band between 72° and the new edge | Eq. (6) is the paper's method. Our local albedo also raises 72–80° to 0.62, which eq. (6) does not count (at most 0.1 in albedo over 3.4% of the hemisphere) |
| Fig. 6, ice-free planet | Albedo 0.32 everywhere; T_p from eq. (6) for the removal of ice poleward of 72° | "the albedo at high latitudes is accepted to be equal to the albedo of ice-free areas and the coefficient β … equal to its value accepted above". Eq. (6) is the paper's formula for a change in ice cover, but it counts only the ice poleward of 72°, not the present profile's higher albedo at 60–72°, which the ice-free planet also loses: it gives T_p = 16.84 °C, against 17.78 °C from eq. (5) with albedo 0.32 everywhere. The stepped present-day albedo, which has no such band, gives the eq. (5) value and fits T_q at 0.57 °C against 1.09 (review on board thread 203, #4438) |
| Latitude | Continuous, on an equal-area grid of 9000 bands | The paper's zone spacing is not stated. Its curves are drawn smooth |

### Results

![Reconstruction of Figs 3–6](figures/budyko1969_figures.png)

- **Present climate.** T₀ runs from 25.4 °C at the equator to −15.3 °C at the
  pole, and T_p = 15.0 °C, the area mean of T₀.
- **Ice-edge response.** Cutting radiation by 1% moves the ice edge from 72° to
  61.4° and cools the planet by 4.6 °C. A 1.5% cut moves it to 56.0° and cools
  the planet by 7.8 °C.
- **Runaway.** The stable branch ends at ΔQ_p/Q_p = −1.65%, with the edge at
  51.5°. Past that point, no partly glaciated equilibrium exists.
- **The unstable branch.** It returns to the present radiation at 37.5°.
  Equatorward of that latitude, ice spreads to the equator even under today's
  Sun, as the paper says.

Curve tables: [`figures/budyko1969_curves.csv`](figures/budyko1969_curves.csv)
(the zonal profiles) and [`figures/budyko1969_branch.csv`](figures/budyko1969_branch.csv)
(the ice-edge branch, stable and unstable).

### Fidelity against the published figures

**Method.** Each figure was calibrated from its own tick marks. The largest
tick residual is 1.7 px, about 0.16 °C. Every printed curve was traced
separately from the scan, as follows:
- **Solid curves:** the connected strokes containing hand-placed seed pixels.
- **Dashed curves:** the dashes inside a box.
- **Lettering:** removed by box, including the tick label that meets Fig. 5's ice-edge dashes.

Seeds and boxes were read from the scan, never from the model. Two scores
follow:
- **Column error.** Where the printed curve is single-valued, its value in each
  pixel column against the model at the same abscissa. Units are °C, or
  degrees of latitude for the ice edge.
- **Two-way pixel distance.** From the model to the ink, and from the ink to
  the model. It is reported in the full table only. Printed strokes are about
  5 px wide, so its 3-px fraction understates agreement.

Full tables:
- [`fidelity/budyko1969_fidelity.csv`](fidelity/budyko1969_fidelity.csv): scores per curve;
- [`fidelity/budyko1969_numbers.csv`](fidelity/budyko1969_numbers.csv): key numbers;
- [`fidelity/budyko1969_printed_curves.csv`](fidelity/budyko1969_printed_curves.csv): the digitised curves.

![Scan of Budyko (1969) Figs 3–6 (grey) with the reconstruction (red)](fidelity/budyko1969_overlay.png)

*Scan: Budyko (1969), Tellus 21, Figs 3–6, CC BY 4.0. Red: this reconstruction.*

| Printed curve | Columns | RMSE | Median abs. | Max abs. |
|---|---|---|---|---|
| Fig. 4, T₀ (present) | 367 | 0.52 °C | 0.43 | 1.91 |
| Fig. 4, T₁.₀ (−1.0%) | 413 | 0.84 °C | 0.86 | 1.84 |
| Fig. 4, T₁.₅ (−1.5%) | 381 | 0.50 °C | 0.21 | 2.48 |
| Fig. 5, T_p | 404 | 0.64 °C | 0.40 | 4.98 |
| Fig. 5, ice edge φ₀ | 232 | 1.47° | 1.40 | 3.25 |
| Fig. 6, T₀ | 419 | 0.58 °C | 0.52 | 1.30 |
| Fig. 6, T_q (no polar ice) | 453 | 1.09 °C | 0.99 | 1.89 |
| Fig. 3, T₀ (dashed, labelled computed) | 155 | **2.39 °C** | 2.16 | 3.68 |
| Fig. 3, T (solid, labelled observed) | 299 | 0.62 °C | 0.36 | 1.28 |

**Controls.** Each control is scored on the curves it changes. Both nulls
fail every curve they change, by factors of 3 to 18. Holding the edge at 72° is
no change for the ice-free planet, so the no-feedback null cannot test Fig. 6's
T_q. A null added after Gemini's review (board thread 203, #4438) removes the
ice locally and holds T_p at today's value: it misses T_q by 2.34 °C, 2.1
times the model's 1.09, so T_q needs the planetary warming of eq. (6) as well
as the local albedo. The present-day profiles,
which those nulls leave unchanged, have a third null, no transport (β = 0,
each latitude in radiative balance): it misses Fig. 4's T₀ by 36.5 °C RMSE,
Fig. 6's by 36.7 °C, and Fig. 3's computed and observed curves by 21.0 and
26.0 °C, against 0.52–2.39 °C for the model. Fig. 3's dashed curve, labelled
computed, has a fourth control, Fig. 3's printed observed curve offered as
T₀: on the same 155 columns it scores 1.82 °C RMSE against the model's
2.39 °C, so the dashed curve lies nearer the paper's observed profile than it
lies to our computed T₀ (see "The paper's own T₀ curves disagree" below). The
alternative readings
do not separate as cleanly: several fit single curves better than the faithful
reading, mostly T₁.₀ and T_q, and the calendar-month, area-mean reading beats
it on both. None fits every curve better. The faithful reading is chosen on
the paper's own statements (its derivation from A = 0 for the Earth as a
whole, and albedo 0.50 at the ice boundary), not on score.

| Control | T₁.₀ | T₁.₅ | T_p | φ₀ | T_q |
|---|---|---|---|---|---|
| Faithful reading | 0.84 | 0.50 | 0.64 | 1.47 | 1.09 |
| Null: no ice-albedo feedback (edge held at 72°) | 2.55 | 6.83 | 3.22 | 9.08 | 5.01 |
| Null: no change from the present | 3.82 | 8.78 | 4.56 | 9.08 | 5.01 |
| Null: ice removed locally, T_p held (T_q only) | – | – | – | – | 2.34 |
| Area-mean planetary albedo | 2.29 | 1.23 | 2.27 | 1.49 | 2.59 |
| Calendar month (365.25/12 days) | 1.41 | 2.36 | 2.21 | 1.47 | 1.36 |
| Calendar month and area-mean planetary albedo (our first reading) | 0.34 | 0.91 | 0.66 | 1.49 | 0.64 |
| Stepped present-day albedo | 0.42 | 0.99 | 1.05 | 1.47 | 0.57 |
| Ice threshold from the present T₀ at 72° (runaway at −2.31%) | 1.05 | 4.00 | 2.60* (0.76) | 6.52* (1.35) | 1.09 |
| Ice threshold from Fig. 3's observed T at 72° (runaway at −1.81%) | 0.56 | 1.08 | 0.98* (0.67) | 1.70* (1.52) | 1.09 |
| Albedo profile translated with the edge (runaway at −0.7%) | 59.8 | 55.3 | 2.35* (0.44) | 5.47* (1.58) | 0.65 |
| S counted over the whole globe (runaway at −5.1%) | 0.97 | 4.81 | 2.50 | 3.81 | 1.70 |

RMSE is in °C (degrees of latitude for φ₀). \* The reading's Fig. 5 branch
covers only part of the printed range: it starts below ε = 0 (the two
threshold readings) or runs away early (the translated profile). It is scored
on the columns it covers (228 and 116 of 404 and 232 for the present-T₀
threshold; 365 and 216 for the observed-T threshold; 188 and 123 for the
translated profile), with the faithful reading's RMSE on the same columns in
brackets. The scorer never extends a model curve beyond its computed range,
and `stable_edge` returns NaN where the branch has no equilibrium.
The ice-edge curve hardly
distinguishes the albedo-weighting and month readings: the branch's shape is
set by the feedback, and those readings shift only temperatures. The ice
threshold does move the branch, and the printed φ₀ and runaway point favour
the boundary albedo 0.50. Per-reading T_p, global closure, threshold and
runaway point: [`fidelity/budyko1969_readings.csv`](fidelity/budyko1969_readings.csv).

Our first reading (calendar month, area-mean α_p) fits two perturbed curves
better than the faithful one, but it does not close the global balance that
the paper's derivation requires, so the conserving reading stands. Codex's
cross-review (board thread 167, BS-R2) found the closure failure and proposed
the joint alternative.

**Key numbers**, as stated in the text, as printed in the figures, and as
reconstructed:

| Quantity | Text | Printed | Reconstruction |
|---|---|---|---|
| β refitted to the Fig. 2 points | 0.235 | 0.231 | 0.235 (input) |
| Cooling per 1% less radiation, fixed albedo 0.33 | 1.5 °C | — | 1.54 °C |
| Present T_p | — | 14.9 °C | 15.0 °C |
| ΔT_p at −1.0% | −5 °C | −4.3 °C | −4.6 °C |
| ΔT_p at −1.5% | −9 °C | −9.0 °C | −7.8 °C |
| Ice edge at −1.0% / −1.5% | shifted 10–18° from 72° | 61.9° / 53.7° | 61.4° / 56.0° |
| ΔQ_p/Q_p holding the edge at 65° / 60° / 55° | — | −0.71 / −1.15 / −1.45% | −0.55 / −1.15 / −1.55% |
| Runaway threshold | −1.6% | −1.63% | −1.65% |
| Ice edge at runaway | about 50° | about 51° | 51.5° |
| Ice-free polar temperature, mean over 80–85° | "several degrees below zero" | −2.1 °C | −3.9 °C |

**The reconstruction agrees with Figs 4, 5 and 6 and with the stated numbers.**
- Every perturbed profile is within an RMSE of 1 °C, and the ice-free profile
  within 1.1 °C.
- The runaway threshold is within 0.02% of radiation of the printed value.
- The largest local errors sit at the ice edge, where the printed curves are
  drawn smooth and the model has a jump.
- The printed ice-edge branch is straighter than ours: Budyko needs 0.16% more
  radiation loss to reach 65° and 0.10% less to reach 55°. At −1.5% this puts
  his edge 2.3° further south and his planet 1.4 °C colder. That is within the
  sensitivity to Q(φ) noted above, which we do not have from the paper. We have
  not tuned it.

**The paper's own T₀ curves disagree.** Fig. 3 labels the dashed curve as
computed (T₀) and the solid one as observed (T). The T₀ drawn in Figs 4 and 6
matches Fig. 3's observed curve (RMSE 0.49 °C) and not its computed one
(1.95 °C). The two Fig. 3 curves differ by 1.7 °C. Our computed T₀ follows the
Figs 4 and 6 version and Fig. 3's solid curve (0.52–0.62 °C), and departs from
Fig. 3's dashed curve by 2.4 °C. Two explanations fit equally well:
- Fig. 3's labels are swapped;
- Figs 4 and 6 draw the observed profile as their baseline.

The paper does not settle which. It does not change any perturbed result,
because eq. (7) is computed from the model's own T_p′ and boundary temperature.

## Sellers (1969): faithful reconstruction

**Source.** Sellers, W. D. (1969). A global climatic model based on the energy
balance of the Earth-atmosphere system. *J. Appl. Meteorol.* 8(3), 392–400.
[doi:10.1175/1520-0450(1969)008<0392:AGCMBO>2.0.CO;2](https://doi.org/10.1175/1520-0450(1969)008<0392:AGCMBO>2.0.CO;2)
(checked against Crossref). We worked from the AMS PDF, a 300-ppi scan without
a text layer (SHA-256
`a75e656dc9ee1268c696a610f68d157a2c4c48b525a57b9ecb5c1e5e24beec08`). It is
copyrighted and is not redistributed; place it at
`local/sources/budyko_sellers/sellers1969.pdf` to rerun the fidelity check.
Tables 1–3 and the Fig. 5 inset were transcribed by hand from the scan at
native resolution. The overlay figure plots values digitised from the scan,
never the scan itself.

**Code.** In the same package:
- [`sellers1969.py`](../../src/terra_prisca/budyko_sellers/sellers1969.py): the model, with Tables 1–2 as data;
- [`figures_sellers1969.py`](../../src/terra_prisca/budyko_sellers/figures_sellers1969.py): the reconstruction and its tables;
- [`scan_sellers1969.py`](../../src/terra_prisca/budyko_sellers/scan_sellers1969.py): calibrates Figs 2–7 and reads their points and curves;
- [`fidelity_sellers1969.py`](../../src/terra_prisca/budyko_sellers/fidelity_sellers1969.py): every experiment in the paper, and the scores;
- [`data/ocean_fraction.R`](../../src/terra_prisca/budyko_sellers/data/ocean_fraction.R): ocean fractions of each latitude circle and belt from the R `maps` coastline (both CSVs are committed).

Tests are in [`tests/test_sellers1969.py`](../../tests/test_sellers1969.py).

```bash
uv run python -m terra_prisca.budyko_sellers.figures_sellers1969
uv run python -m terra_prisca.budyko_sellers.fidelity_sellers1969 local/sources/budyko_sellers/sellers1969.pdf
uv run pytest tests/test_sellers1969.py
```

### The model as published

Eighteen 10° belts from pole to pole, with an annual-mean energy balance in
each. Absorbed sunlight minus infrared emission, R_s, is carried away across
the belt's two bounding latitude circles as latent heat Lc, atmospheric
sensible heat C and ocean heat F. The transports per unit length of circle,
P = Lc + C + F, are written in the temperature difference ΔT between
neighbouring belts. Units are cgs and calories, with temperatures in K.

| Eq. | Content |
|---|---|
| (1)–(3) | Belt balance R_s·A₀ = P₀l₀ − P₁l₁ (exports across the northern circle, imports across the southern one); P = 0 at the poles |
| (4) | R_s = Q_s(1 − α_s) − I_s |
| (5a, 5b) | α_s = b − 0.009T_g if T_g < 283.16 K, else α_d = b − 2.548; never above 0.85; T_g = T − 0.0065Z |
| (6) | I_s = σT⁴[1 − m tanh(19T⁶ × 10⁻¹⁶)], with m = 0.5 |
| (7), (9)–(11) | c = (vq − K_w Δq/Δy)Δp/g, where q = εe/p, Δq = ε²LeΔT/(pR_dT₀²) and e = e₀ − 0.5εLe₀ΔT/(R_dT₀²) |
| (8a, 8b) | v = −a(ΔT ± \|ΔT̄\|): plus north of 5N, minus elsewhere; \|ΔT̄\| is the l-weighted mean of \|ΔT\| |
| (12) | C = (vT₀ − K_h ΔT/Δy)c_pΔp/g |
| (13) | F = −K₀Δz(l′/l₁)ΔT/Δy |

The inputs are the belt and circle tables (Q_s, b, Z, α_d, Δp, Δz, K_h, K_w,
K₀ and a), S = 2.00 ly min⁻¹ and the constants listed under the equations.
Substituting (7)–(13) into (2) gives a quadratic in ΔT at each circle. Sellers
fixed T for 80–90N, marched south taking the root that gives realistic
temperatures, and adjusted the starting T until the energy balance at the
south pole closed.

### Interpretive choices

| Choice | Faithful reading | Why |
|---|---|---|
| T in vT₀ (eq. 12) | Kelvin | The near-equatorial K_h (133 and 68 × 10¹⁰ cm² s⁻¹) only balance a large vT term. With °C instead, the Fig. 4 T RMSE rises from 0.58 to 14 °C. |
| \|ΔT̄\| (eq. 8) | l-weighted mean over all 17 circles | "Average absolute value of ΔT (weighted with respect to l₁)". The per-hemisphere alternative doubles the Fig. 4 T RMSE (1.2 °C) and multiplies the Table 3 RMSE by 9 (2.3 °C). |
| T₀ in eqs (10)–(12) | Temperature of the belt north of the circle | Subscript 0 means "north" throughout eq. (2). |
| Root of the quadratic | The root continuous with the linear solution | Sellers: the root giving ΔT < 0 in the north and > 0 in the south. |
| Solver | All 18 belt balances solved together (MINPACK hybr; Levenberg–Marquardt and colder starts as fallbacks), then continuation in S | The equations are Sellers'. `Sellers1969.march` reproduces his north-to-south procedure and agrees to 10⁻⁶ K (tested). |
| Saturation vapour pressure | Clausius–Clapeyron with Sellers' own L, ε and R_d, e = 6.11 mb at 273.16 K | Not stated in the paper. With Tetens' formula, no score changes by more than 0.2. |
| l′/l₁, the ocean fraction of each circle | Fraction of the circle over ocean in the R `maps` world coastline | Not tabulated in the paper. A ±5° band mean is slightly worse on Figs 2 and 3 (ΔC RMSE 1.34 against 0.90 kly yr⁻¹) and ties elsewhere. |
| Land fraction for Table 3 | Area-weighted land fraction of each belt, same coastline | H and ΔQ_s are given "per cm² of land". Near 85S the `maps` polygons are wrong, but H = 0 there. |
| Eq. (5) at the switch | α = max(b − 0.009T_g, α_d) | Table 1 gives b − α_d = 2.548 where 0.009 × 283.16 = 2.54844. The 0.0004 step leaves no equilibrium when a belt sits on the switch (40–50S does near S = 2.005). Taking the maximum moves the switch by 0.05 K. |
| The 0.005 law, "b being adjusted accordingly" | b re-anchored in each belt so that today's albedo is unchanged: α = α_now − 0.005(T_g − T_g,now) below 283.16 K; computed for cooling only (S ≤ 2.00) | Fig. 6 draws the 0.005 curve through today's T̄. Keeping α_d at the switch instead makes today 4 °C warmer (18.0 °C). The anchoring leaves α_d unchanged above 283.16 K, so warming a cold belt past the switch drops its albedo by up to 0.22 (80–90S; 0.16 at 70–80S, 0.12 and 0.10 at 80–90N and 70–80N). Sellers computed this law only for cooling (his 0.005 points stop at S = 2.00), which never crosses those switches, so the reported sweep leaves it undefined above S = 2.00 rather than invent a warm-side law. A direct `solve` with this law above S = 2.00 still runs, and those jumps then apply |
| Fixed albedo (Fig. 6) | Today's computed α_s, held in every belt | "Held fixed at its current values (Fig. 4)". |
| Fig. 5 cases | Listed albedos imposed in the treated polar belts; every other belt free under eq. (5) | The inset lists computed values for the untreated poles. The reconstruction's values lie 0.005–0.018 below them (key numbers below). |
| K changes (Figs 6, 7) | a, K_h, K_w and K₀ multiplied together | "Exchange coefficients and eddy diffusivities". |
| Curve i (−3%, K×2) | The middle of at least three equilibria | At least three steady states exist: T̄ = 13.0, 3.1 and −99.1 °C. The paper's text (equator 16 °C colder, NH equator–pole difference 26 °C), its Fig. 6 square (3.8 °C) and its Fig. 7 curve all match the 3.1 °C root. We reach it from a uniform 250 K start. |
| Year, T̄ | 365.25 days; T̄ is the area-weighted belt mean | The table's Q_s averages to S/4 at 365.25 days. |

### Results

Today's state reproduces the paper's circled values. T̄ is 14.06 °C (Sellers:
"about 14.0C"). Polar albedos are 0.65 and 0.61 in the north and 0.80 and 0.84
in the south. Poleward transport peaks at 475 kcal cm⁻¹ s⁻¹ near 45N and 569
near 50S.

Under the 0.009 law, cutting S by 2.1% (to 1.9573) sends the planet to the
ice-covered state at T̄ ≈ −100 °C. Sellers' Fig. 6 drop is at 1.9544, a cut
of 2.3%. At −2% the T = −10 °C ice edge is at 52.4N (text: 50°).

Once frozen, the planet stays frozen: continuing from the ice-covered state,
T̄ is still −78 °C at S = 3.00, 50% above today. The paper does not compute
this; it is in `figures/sellers1969_solar.csv`.

The 0.005 law falls most steeply at S = 1.87 (−6.5%), as Fig. 6 does (text:
"5–6%"). With albedo fixed, T̄ is close to linear in S: about 1.3 °C per 1% of
S.

![Sellers (1969) reconstruction](figures/sellers1969_figures.png)

### Fidelity against the published figures

**Method.** Each figure is calibrated with an affine map fitted to its ruled
frame and tick marks. This absorbs the 0.1–1° rotation and shear of the
pasted-up original; the largest calibration residual is 1% of an axis range.

- **Figs 2–4.** Sellers marks his computed values with small circles on the
  observed curves. An annulus detector finds them and assigns them to belt or
  circle latitudes. In stacked panels, each latitude's circles are assigned in
  top-to-bottom order. Eight detections (lettering, and one double response)
  were rejected on inspection.
- **Fig. 5.** Curves 5 and 6 carry circles. Curves 1–4 are traced column by
  column from hand-read seed pixels, using only the stretches where they are
  clear of their neighbours.
- **Fig. 6.**
  - Circles are read by eye and refined to the annulus maximum.
  - The square and triangle symbols are refined to their ink centres.
  - The fixed-albedo line is traced.
  - The near-vertical drop is traced row by row.
- **Fig. 7.**
  - Curve a's 18 circles are taken as the strongest detection at each belt.
  - Curves b–f and i are traced from seeds.
  - Curve g crosses curve a twice and runs just below it at the crest. Traced
    from its end, it switched onto a at the first crossing (Codex's
    cross-review, board thread 167, BS-R1). It is now traced from a seed on its
    own crest and stopped at 59S, before it converges with c and d.
  - Curve h, the only dashed curve, is read as its isolated dashes: connected
    components of dash size and elongation, clear of the frame ticks, the two
    horizontal reference lines and the end labels. Dashes that touch a solid
    curve near the crest are lost rather than guessed. The earlier row-by-row
    trace had joined the solid curve f at the crest.
  - A trace-on-scan check confirms each curve's identity where curves run
    close, and the test suite checks g and h there.

Model output never enters the reading.

**Faithful reading, RMSE against the printed values.** All values are computed
by the model. The observed curves in Figs 2–4 are not targets; Fig. 4's
observed temperature line is traced only for the observed-T control.

| Figure | Item | n | RMSE | Unit |
|---|---|---|---|---|
| 4 | T | 18 | 0.58 | °C |
| 4 | v | 17 | 0.26 | cm s⁻¹ |
| 4 | α_s | 18 | 0.002 | |
| 3 | C, Lc, F, P | 17 each | 3.8, 2.2, 4.6, 2.8 | kcal cm⁻¹ s⁻¹ (range ±600) |
| 2 | ΔC, LΔc, ΔF, R_s | 17–18 | 0.90, 0.69, 0.89, 0.75 | kly yr⁻¹ |
| 5 | curves 6, 5 (circles) | 18 each | 0.17, 0.25 | °C |
| 5 | curves 1–4 (traced) | 17–69 | 0.59, 0.29, 0.48, 0.64 (southern limbs of 3 and 4: 0.56, 0.84) | °C |
| 6 | 0.009 law, 0.005 law (circles) | 8 each | 0.75, 0.91 | °C |
| 6 | fixed albedo (traced) | 80 | 0.30 | °C |
| 6 | K×2 squares, K×0.5 triangle | 2, 1 | 0.66, 1.48 | °C |
| 7 | a (circles) | 18 | 0.52 | °C |
| 7 | b, c, d, e, i (traced) | 69 each | 0.86, 0.49, 0.65, 0.69, 0.61 | °C |
| 7 | g (K×2, traced in its clear stretch, 84N–59S) | 59 | 0.33 | °C |
| 7 | h (K×0.5, its isolated dashes) | 51 | 1.16 | °C |
| 7 | f (−2%) | 69 | 2.45 | °C |
| Table 3 | ΔT₁, ΔT₂ | 18 each | 0.24, 0.45 | °C |

The full table, including maxima, is
[`fidelity/sellers1969_fidelity.csv`](fidelity/sellers1969_fidelity.csv).

**Controls.** Every scored item has at least one null that fails; the table
below gives every null on every item. On the present-day items (Figs 2–4 and
Fig. 7 a) no transport misses by factors of 11 to 150. On the perturbation
items (Figs 5 and 6, Fig. 7 b–i and Table 3) the null that misses most does so
by factors of 2.4 to 77. On the coupled perturbations (Fig. 7 b–i, Table 3 and
Fig. 6's K points) fixed albedo, which holds today's albedo while the
perturbation acts, is the closer null; it was added there after Gemini's review
(board thread 203, #4440) and misses them by 2.1 to 31 times. Two nulls tie
with the model. The first was declared
in advance (board thread 164) and is informative: Fig. 4's solid line is the
observed temperature, and Sellers' computed circles lie on it. Offered as the
solution, the observed line scores as well as the model (0.55 against
0.58 °C). The present-state temperature fit therefore shows that the
reconstruction reproduces today's climate as Sellers' model did, and no more;
it cannot separate the two. The evidence that the reconstruction is Sellers'
model comes from the transports and fluxes of Figs 2–3 and from the perturbed
states of Figs 5–7 and Table 3.

The second tie and the weak cases are perturbations that move the profile
little. On Fig. 5 curve 1, holding the albedo fixed where the paper let it vary
ties (0.58 against 0.59 °C), and no change misses by only 2.4 times (1.40 °C).
On Fig. 7 b fixed albedo misses by 2.1 times (1.81 against 0.86 °C) and no
change by 3.6; on f by 4.8 and 5.9 times. Fixed albedo misses the other Fig. 5
curves by 3–15 times.

RMSE in °C unless stated; faithful in the first column
([`fidelity/sellers1969_fidelity.csv`](fidelity/sellers1969_fidelity.csv)):

| Item | Faithful | No transport | No change | Fixed albedo | Observed T offered |
|---|---|---|---|---|---|
| Fig. 4 T | 0.58 | 80.7 | – | – | 0.55 (tie) |
| Fig. 4 v (cm s⁻¹) | 0.26 | 6.1 | – | – | – |
| Fig. 4 α_s | 0.002 | 0.24 | – | – | – |
| Fig. 3 C, Lc, F, P (kcal cm⁻¹ s⁻¹) | 3.8, 2.2, 4.6, 2.8 | 278, 82, 65, 379 | – | – | – |
| Fig. 2 ΔC, LΔc, ΔF, R_s (kly yr⁻¹) | 0.90, 0.69, 0.89, 0.75 | 51, 20, 10.1, 60 | – | – | – |
| Fig. 5 curves 1, 2, 3, 4 | 0.59, 0.29, 0.48, 0.64 | – | 1.40, 3.7, 3.2, 4.1 | 0.58, 1.8, 2.1, 2.6 | – |
| Fig. 5 southern limbs of 3, 4 | 0.56, 0.84 | – | 11.6, 12.0 | 2.4, 2.7 | – |
| Fig. 5 curves 5, 6 | 0.25, 0.17 | – | 5.6, 7.4 | 2.1, 2.6 | – |
| Fig. 6, 0.009 and 0.005 laws | 0.75, 0.91 | – | 57, 36 | 54, 28 | – |
| Fig. 6 fixed albedo line | 0.30 | – | 7.8 | – | – |
| Fig. 6 K×2 squares, K×0.5 triangle | 0.66, 1.48 | – | 7.9, 17.3 | 5.4, 16.7 | – |
| Fig. 7 a (present) | 0.52 | 80.1 | – | – | – |
| Fig. 7 b, c, d, e | 0.86, 0.49, 0.65, 0.69 | – | 3.1, 12.3, 20.0, 4.7 | 1.8, 6.1, 7.9, 3.4 | – |
| Fig. 7 f, g, h, i | 2.45, 0.33, 1.16, 0.61 | – | 14.4, 10.2, 32.6, 10.5 | 11.7, 5.3, 22.6, 6.6 | – |
| Table 3 ΔT₁, ΔT₂ | 0.24, 0.45 | – | 18.2, 16.9 | 7.5, 6.9 | – |

"No transport" puts every belt in radiative balance, so every transport and
transport divergence, and R_s, is zero. "No change" offers today's state (or
today's T̄ for Fig. 6) as the perturbed one. "Fixed albedo" solves the
perturbed state with today's albedo held in every belt, except that on Fig. 5
the treated polar belts keep the albedos each case prescribes.

**Rejected and indistinguishable readings.**
- T in °C in eq. (12) fails everywhere: Fig. 4 T 14 °C, Fig. 3 P 35 kcal cm⁻¹ s⁻¹.
- |ΔT̄| per hemisphere is worse throughout: Fig. 4 T 1.2 °C, Table 3 2.3 °C,
  Fig. 5 curves 2–4 1.4–2.6 °C.
- Tetens' vapour-pressure formula ties with the faithful reading: no score
  moves by more than 0.2.
- Ocean band means tie everywhere except the transports of Figs 2 and 3, where
  they are worse: by 45–48% on Fig. 2's ΔC and ΔF (ΔC 1.34 against
  0.90 kly yr⁻¹) and by 15% on Fig. 3's C. The transport scores carry that
  sensitivity to the unknown ocean fractions.
- No verdict depends on either choice: with band means the no-transport null
  still misses every transport by 7.8 times or more (Fig. 2's ΔF).

**Key numbers** (from [`fidelity/sellers1969_numbers.csv`](fidelity/sellers1969_numbers.csv)):

| Quantity | Paper | Reconstruction |
|---|---|---|
| Present T̄ | about 14.0 °C | 14.06 °C |
| 0.009 law, S at the jump to ice | 1.9544 (Fig. 6) | 1.9573 |
| 0.009 law, T̄ at S = 1.96 | about 1.6 °C (Fig. 6 circle) | 3.53 °C |
| The same with ocean band means / Tetens' formula: S at the jump (to 10⁻⁶, against 1.957239 faithful); T̄ at S = 1.96 | – | 1.957153 / 1.957260; 3.57 / 3.52 °C |
| Ice-covered T̄ | −100 °C | −102.4 to −98.7 °C (S = 1.80 to 1.955) |
| −2%: ice edge (T = −10 °C) | 50° | 52.4N |
| 0.005 law, steepest fall | 1.87 (Fig. 6); "5–6%" | 1.87 |
| Fixed albedo −10%: cooling at 0–20° and 50–60° / at 80–90° | 14.3 / 13.0 °C | 14.31 / 12.55 °C |
| Fixed albedo +10%: warming | about 12 °C | 12.3 °C |
| K×2: warming | about 5 °C | 5.2 °C |
| K×0.5: polar belts / 40–50° | below −70 / below −10 °C | −70.2 / −13.6 °C |
| −3% and K×2 (plotted equilibrium): cooling at the equator, midway between 5N and 5S | about 16 °C | 15.9 °C |
| NH equator–pole difference today, belt centres (5N–85N) / equator to pole | 48 °C (text) | 45.8 / 47.9 °C |
| K×2: NH equator–pole difference, belt centres / equator to pole | 28 °C (text); printed g 20.3 / 20.9 °C | 19.7 / 20.6 °C |
| −3% and K×2: NH equator–pole difference, belt centres / equator to pole | 26 °C (text); printed i 25.4 / 26.7 °C | 26.3 / 27.4 °C |
| Untreated Arctic: case 3 (80–90N, 70–80N); case 4 (70–80N) | 0.61, 0.58; 0.57 | 0.605, 0.571; 0.563 |
| Untreated Antarctic, cases 1 and 2 (70–80S, 80–90S) | 0.79, 0.84; 0.78, 0.82 | 0.781, 0.822; 0.769, 0.808 |
| Case 2: warming poleward of 70N / in the tropics | at most about 7 / about 1 °C | 7.7 / 1.0 °C |
| Cases 1 and 2: warming at 70–90S | 1–3 °C (text, both cases); 1.05 / 3.10 °C at 75S (Fig. 5 traces) | 2.15, 2.41 / 3.57, 4.02 °C (70–80S, 80–90S) |
| Cases 1 and 2: untreated Antarctic albedo implied by the traced warming under the 0.009 law, from the reconstruction's present albedos (70–80S, 80–90S) | 0.79, 0.84; 0.78, 0.82 | 0.791, 0.834; 0.773, 0.817 |
| Case 3: warming at 80–90S / 80–90N | 12–15 / about 4 °C | 12.7 / 4.8 °C |
| Cases 5 and 6: Arctic / Antarctic / tropics | 7–10 / 13–17 / never above 2 °C | 7.3–10.7 / 13.5–17.1 / at most 2.06 °C |
| Table 3 ΔT₁, area mean | about 15 °C (table: 14.8) | 14.7 °C |

Equator to pole: the equator midway between the 5N and 5S belts, the pole
extrapolated from the two northernmost belts. Until Gemini's review (board
thread 203, #4439) the equator was extrapolated from 15N and 5N, which
overshoots where T peaks near 5N. The printed curves are read from the
equator to their ends at 88.8N.

![Sellers (1969) fidelity overlay](fidelity/sellers1969_overlay.png)

## What holds

### Budyko (1969)

- **The printed parameters reproduce the present climate.** The computed T₀
  lies within 0.52 °C RMSE of Fig. 4's and 0.58 °C of Fig. 6's, and T_p is
  15.0 °C against the 14.9 °C of Fig. 5. With no transport the same profile
  misses by 36.5 °C.
- **The ice-albedo feedback runs away where Budyko says.** The stable branch
  ends at ΔQ_p/Q_p = −1.65% with the edge at 51.5°, against −1.63% and about
  51° printed and "−1.6%" and "about 50°" in the text. Ice equatorward of 37.5°
  spreads to the equator even under today's Sun, as the paper says.
- **The perturbed states follow the figures.** T₁.₀ and T₁.₅ lie within 0.84
  and 0.50 °C RMSE, Fig. 5's T_p within 0.64 °C and its ice edge within 1.47°,
  and the ice-free planet of Fig. 6 within 1.09 °C. The no-feedback and
  no-change nulls miss the same curves by factors of 3 to 18. On the ice-free
  planet, where holding the edge is no change, removing the ice locally with
  T_p held misses by 2.1 times (2.34 against 1.09 °C).
- **The global balance closes only under the reading the paper derives.**
  Budyko's eqs (4)–(5) follow from zero net transport for the Earth as a whole,
  which holds exactly for today's profile with the insolation-weighted
  planetary albedo (tested). A reading that fits two curves better leaves
  0.6 °C of imbalance and is rejected on that ground. For the perturbed
  states, eq. (6) and the local profile count the albedo change differently,
  and the area mean of each perturbed profile lies 0.25–0.26 °C above its T_p
  (at −1.0% and −1.5%, and for the ice-free planet; see the choices table).
- **The stated sensitivity holds:** 1.54 °C per 1% of radiation at fixed albedo
  0.33, against the text's 1.5 °C.

### Sellers (1969)

- **The present state follows from Tables 1–2 and two supplied inputs, with
  nothing fitted to the plotted values.** Fig. 4's temperatures lie within
  0.58 °C RMSE (1.16 °C at worst), the transports of Fig. 3 within
  2.2–4.6 kcal cm⁻¹ s⁻¹ on a range of ±600, and the Fig. 2 terms within
  0.69–0.90 kly yr⁻¹. With no transport the same items miss by factors of 11 to
  140. T̄ is 14.06 °C, against "about 14.0C". The supplied inputs are the ocean
  fraction l′ and a vapour-pressure formula. Tetens' formula moves no score by
  more than 0.2. Ocean band means for l′ move no temperature score by more
  than 0.06 °C but worsen the transports of Figs 2 and 3, by up to 48% (Fig. 2's
  ΔC, 1.34 against 0.90 kly yr⁻¹); the no-transport null still misses every
  transport by 7.8 times or more.
- **The present-state temperatures cannot separate the model from its
  calibration target.** Fig. 4's observed line, offered as the solution, scores
  0.55 °C against the model's 0.58. The transports and the perturbed states
  carry the evidence.
- **The perturbation experiments reproduce.** The traced and circled curves of
  Figs 5–7 lie within 0.17–1.48 °C RMSE except Fig. 7 f (2.45 °C), and
  Table 3 within 0.24 and 0.45 °C. On each of these items at least one null
  misses, by 2.4 to 77 times. The weakest discrimination is on the smallest
  perturbations: on Fig. 5 curve 1 fixed albedo ties (0.58 against 0.59 °C)
  and no change misses by 2.4 times, and on Fig. 7 b fixed albedo misses by 2.1
  times (1.81 against 0.86 °C) and no change by 3.6. Fixed albedo misses the
  other coupled perturbations by 4.8 to 31 times.
- **The ice-covered planet comes where Sellers puts it.** Under the 0.009 law
  the model jumps to ice cover at S = 1.9573 (−2.1%), against 1.9544 on
  Fig. 6, 0.15% of S apart, and the frozen planet sits at −102 to −99 °C,
  against −100 °C. At −2% the −10 °C ice edge is at 52.4N, against 50°.
- **The 0.005 law falls most steeply at S = 1.87**, as Fig. 6 does, a cut of
  6.5% against the text's "5–6%".
- **Most stated responses hold to their rounding; the polar ones do not.**
  Fixed albedo −10% cools 0–20° and 50–60° by 14.31 °C (text 14.3), +10% warms
  by 12.3 °C (about 12), and doubled exchange warms by 5.2 °C (about 5). At the
  poles fixed albedo −10% cools by 12.55 °C, 0.45 °C less than the text's
  13.0. Removing the north polar ice warms the south pole by "1–3C" in the
  text, which spans cases 1 and 2: Fig. 5 draws 1.05 and 3.10 °C at 75S, and
  the model gives 2.15–2.41 and 3.57–4.02 °C in the 70–80S and 80–90S belts.
  Under the 0.009 law the untreated Antarctic belts' albedo falls by 0.009 per
  °C of that warming, so Sellers' traced warming gives estimates of the inset's
  printed albedos. From the reconstruction's present albedos (0.801 at 70–80S,
  0.844 at 80–90S) they are 0.791, 0.834; 0.773, 0.817, against 0.79, 0.84;
  0.78, 0.82 printed, at most 0.0072 apart. Curve 2's trace breaks from 87.4S
  to 82.1S, so its warming at 85S, 3.03 °C, is interpolated across the break.
  The model's larger warming lowers its own albedos by a further 0.004–0.012,
  to 0.009–0.018 below the printed ones (0.781, 0.822; 0.769, 0.808).
- **The text's 48 °C equator–pole difference today is an endpoint value.** The
  model gives 47.9 °C from the equator, midway between the 5N and 5S belts, to
  the pole extrapolated from the two northernmost belts, and 45.8 °C between
  the belt centres. The text's 26 °C for S − 3% with doubled exchange does not
  settle the definition: the model gives 26.3 °C between the belt centres and
  27.4 °C from the equator to the pole, and Sellers' own curve i gives 25.4 and
  26.7 °C.
- **Beyond the paper: once frozen, the planet stays frozen.** Continuing from
  the ice-covered state, T̄ is still −78 °C at S = 3.00, 50% above today.

## What the source got wrong or left inconsistent

### Budyko (1969)

- **Fig. 3's computed and observed curves disagree with Figs 4 and 6.** Fig. 3
  labels the dashed curve computed (T₀) and the solid one observed (T). The T₀
  drawn in Fig. 4 matches Fig. 3's observed curve (0.49 °C RMSE) and not its
  computed one (1.95 °C); Fig. 6's T₀ matches Fig. 4's (0.42 °C) and departs
  from Fig. 3's computed curve by 1.84 °C. Either Fig. 3's labels are
  swapped, or Figs 4 and 6 draw the observed profile as their baseline. The
  model's T₀ follows Figs 4 and 6. On Fig. 3's 155 dashed columns, Fig. 3's
  own observed curve offered as T₀ scores 1.82 °C RMSE against the model's
  2.39 °C. No perturbed result depends on it, because eq. (7) uses the model's
  own T_p′ and boundary temperature.

### Sellers (1969)

- **The text's equator–pole difference with doubled exchange disagrees with
  the paper's own figure.** The text gives 28 °C. Fig. 7 curve g gives 20.9 °C
  from the equator to its end at 88.8N, and 20.3 °C between the belt centres;
  the model gives 20.6 °C from the equator to the pole and 19.7 °C between the
  belt centres, and matches curve g to 0.33 °C RMSE.
- **Curve i is one of at least three equilibria, and the paper does not say
  so.** For S − 3% with doubled exchange the model has at least three steady
  states, found from today's state and from uniform starts: T̄ = 13.0 °C
  with ice near today's positions, 3.1 °C, and an ice-covered planet at
  −99.1 °C. Sellers' text and figures describe the 3.1 °C root, which his
  shooting procedure found; continuation from today finds the warm one. If
  every belt is given the same positive heat capacity, the plotted root is
  locally unstable (one positive eigenvalue, +1.12) and the other two are
  stable. Sellers computes steady states only, so the stability rests on that
  assumption. The paper assumes a single equilibrium: the present state is
  "the only possible equilibrium state" while Table 2's variables are
  unchanged (p. 397), and it speculates that "a more complex model" might have
  several (p. 395, citing Lorenz 1968). Its own equations already have more than
  one: they also hold an ice-covered planet at today's S, at T̄ = −97.7 °C beside
  14.1 °C.

## What stays open

### Budyko (1969)

- **Why the printed ice-edge branch is straighter than the model's.** Budyko
  needs 0.16% more radiation loss to reach 65° and 0.10% less to reach 55°. At
  −1.5% his edge lies 2.3° further south and his planet 1.4 °C colder. The
  insolation profile Q(φ), which the paper does not give (probably from the
  *Atlas of the Heat Balance of the Earth*, 1963), could account for it:
  obliquities of 22° and 24.5° move runaway to −2.2% and −1.3%. It has not been
  tuned.
- **Which Fig. 3 curve is the computed T₀.**
- **How the figures were computed and smoothed.** The printed curves are
  smooth through the ice edge, where the model has a jump, and the largest
  local errors sit there. The paper's zone spacing is not stated.

### Sellers (1969)

- **Why Sellers' states near the jump to ice are colder.** At S = 1.96 his
  Fig. 6 circle reads 1.6 °C against the model's 3.5 °C, and his curve f (−2%)
  lies below the model's in all 69 of its 2.5° latitude bins, by 2.35 °C on
  average (1.3–4.0 °C). The model is steep there, so a small difference in an
  input moves both, but neither supplied input does: with ocean band means or
  Tetens' formula, T̄ at S = 1.96 is 3.57 or 3.52 °C (faithful 3.53), curve f
  stays 2.39 or 2.34 °C colder, and the jump to ice moves by −0.00009 or
  +0.00002 in S (to 1.957153 or 1.957260, from 1.957239), far too little to
  account for colder states near it.
- **The ocean fractions Sellers used**, probably from Sellers (1965), *Physical
  Climatology*, which is not in hand. They would remove the last free input
  and test whether l′ causes the near-threshold offset.
- **Where trajectories from curve i end.** The local instability rests on an
  assumed equal heat capacity; a time-dependent model with stated capacities
  would settle the basins.

## Variants

None yet. Candidates, each for later and each to be named as a departure:
- a time-dependent Sellers model with stated belt heat capacities;
- Sellers' own next step, a seasonal or monthly model, and a modern-units
  variant;
- an as-drawn Budyko variant computed at the figures' node spacing, worth
  building only if that spacing can be established;
- coupling to Daisyworld ("Snowball Daisyworld" in
  [`docs/vision.md`](../../docs/vision.md)) or to the haze-world.
