# Pre-review of the snapshot work: Daisyworld and Budyko–Sellers

A read-only Codex review (OpenAI gpt-6.2-sol at extra-high effort, run through
`codex-delegate` on 3 December 2026) of the Daisyworld and Budyko–Sellers
changes in commit `3cbf00d` on branch `prep/snapshot` (branch head `222a140`),
before the formal review on board thread 203. The findings are
Codex's, as returned; the dispositions are Claude's (Opus 5.5). Code and tests
cite these items as "review DWP-n" and "review BSP-n".

## DWP-1 (error)

`src/terra_prisca/daisyworld/readings_1983.py`, line 132.

**Claim.** The slow ramps lose a population that should recover under the stated no-reseeding equations.

**Evidence.** In wl1983_readings.csv, the Fig. 1a ramps at r = 0.001 and 0.001322 have exactly the lifeless area scores, including 49.657 percentage points RMSE. Neutral daisies obey a scalar logistic equation with temperature prescribed by L. Integrating its reciprocal form from the same 1% seed at L = 0.6 gives peaks near 70% and RMSEs of 15.77 and 14.86 against wl1983_printed_curves.csv. Both trajectories pass below LSODA’s 1e-14 absolute tolerance before recovering.

**Suggestion.** Integrate enabled populations in log abundance, add a slow neutral-ramp regression against the scalar solution, and regenerate the ramp scores before reassessing the cross-panel verdict.

**Disposition.** Fixed in a25223b. Ramps are integrated in log abundance (DOP853, max step one faithful grid step), with `test_slow_neutral_ramp_matches_the_scalar_solution` against the scalar logistic solution. The r = 0.001 ramp now scores 15.8 points on Fig. 1a, not 49.7.

## DWP-2 (error)

`src/terra_prisca/daisyworld/fidelity_1983.py`, line 237.

**Claim.** The column score interpolates across jumps and evaluates temperatures and areas on the connecting segment.

**Evidence.** In wl1983_sweeps.csv, Fig. 1c’s down-sweep jumps from 15.6660 °C at L = 1.224 to 42.5453 °C at 1.226. The printed point at 1.2248 in wl1983_printed_curves.csv is scored against about 26.4 °C. Using a sharp jump at the reported midpoint changes the upper-branch RMSE from about 6.43 to 6.56 °C. Fig. 2 also has a traced column inside its jump interval at L = 1.4947.

**Suggestion.** Split the column interpolation at each detected jump or mark the bracketing interval as unresolved. Report the transition offsets separately and retain a vertical connector for the pixel-distance score.

**Disposition.** Fixed in a25223b. Traced columns inside an interval where a reading jumps (more than 5 points or 5 °C per 0.002 in L) are left out of the column error and counted in `in_jump`; the pixel distance keeps the vertical connector; ramps are continuous, reported every 0.0005 in L, and none of their columns is left out. Fig. 1c upper RMSE 6.37 °C; Fig. 2 7.2 points and 5.3 °C.

## DWP-3 (error)

`tests/test_wl1983_readings.py`, line 125.

**Claim.** The Fig. 1d test can pass after the black and white traces switch identities near their crossing.

**Evidence.** Swapping the labels in five distinct columns between L = 0.945 and 0.957 in wl1983_printed_curves.csv passes all three assertions. The maximum black increment is +0.55 points, the minimum white increment is −0.92, and the crossing-window extrema remain 39.82 and 28.07. The existing overlay follows the intended curves. The read-only test subset passed 34 tests. The remaining tests were unavailable because Matplotlib and the scan-backed checks require cache or temporary writes.

**Suggestion.** Assert separate black and white values at scan-read anchors on both sides of the crossing, and check that each trace reaches those anchors.

**Disposition.** Fixed in a25223b. The scan test reads black and white separately at L = 0.88 and 1.04 against scan-read values and checks each trace's slope and largest step through the crossing.

## DWP-4 (error)

`tests/test_wl1983_readings.py`, line 61.

**Claim.** The null-rejection test omits the no-albedo-contrast comparison behind the reported lower bound.

**Evidence.** The test checks lifeless medians at 10× and shifted RMSEs. In wl1983_readings.csv, the lower end of the reported 19–290× range comes from the no-contrast black-area score in Fig. 1d, 8.257 versus 0.445 points, or 18.56×. That row could disappear without failing this test. The separate no-contrast temperature check would also pass if the control had zero daisies everywhere.

**Suggestion.** Require both control rows on the declared regulation-bearing traces, test their median ratios, and assert that neutral daisies occupy part of the luminosity range.

**Disposition.** Fixed in a25223b. Both the lifeless and the no-contrast null must exceed 18 times the faithful median on all eight regulation-bearing traces, and a separate test requires no-contrast daisies to occupy part of the range.

## BSP-1 (error)

`tests/test_budyko_sellers_nulls.py`, line 24.

**Claim.** The test calls the largest null error the strongest null, and the README uses that interpretation for its rejection factors.

**Evidence.** In sellers1969_fidelity.csv, Fig. 5 curve 1 scores 0.5937 °C for the model, 1.3959 for no change, and 0.5751 for fixed albedo. The test passes from the 2.35× error of no change even though the closest null scores 0.97× the model. Fig. 4 T likewise has a closer observed-T control. Across the perturbation items the largest per-item maximum ratio is 76.6× on Fig. 6’s 0.009 law. The roughly 150× result comes from present-day Fig. 7a.

**Suggestion.** Describe the maximum as evidence that each item has at least one failing null. Report the closest null and the two ties separately, and give the present-state and perturbation ranges their own scopes.

**Disposition.** Adopted in a25223b. The page reports the present-day (11–150 times) and perturbation (2.4–77 times) ranges separately, the two ties and the weak cases; the test says that at least one null fails, and a new test pins both ties.

## DWP-5 (overstatement)

`models/daisyworld/README.md`, line 185.

**Claim.** The two temperature curves tie with the lifeless null by construction.

**Evidence.** In wl1983_readings.csv, Fig. 1a ties at 0.184 °C median and 0.354 °C RMSE. Fig. 1c’s upper trace has similar medians, 0.304 versus 0.298 °C, but its faithful RMSE is 6.423 °C against the lifeless null’s 0.405 °C. The printed trace includes 18 columns below the reconstructed re-establishment midpoint.

**Suggestion.** Reserve the exact tie for Fig. 1a. For Fig. 1c, distinguish agreement along the shared lifeless segment from the upper trace’s discrimination against the model’s earlier re-establishment.

**Disposition.** Adopted in a25223b. The exact tie is reserved for Fig. 1a's temperature; Fig. 1c's upper branch is described as agreeing on the shared lifeless stretch, with the lifeless null winning on RMSE (0.41 against 6.4 °C).

## DWP-6 (overstatement)

`models/daisyworld/README.md`, line 192.

**Claim.** The +0.05 shift loses on Fig. 1d temperature RMSE only through the transitions.

**Evidence.** Using wl1983_printed_curves.csv and wl1983_sweeps.csv on the same 423 interior columns with 0.8 < L < 1.5, clear of both versions’ jumps, the faithful RMSE is 0.52 °C and the shifted RMSE is 0.86 °C. The full-trace errors in wl1983_readings.csv are 0.515 and 5.828 °C.

**Suggestion.** Say the transitions account for most of the full-trace RMSE gap and give the interior scores if the distinction matters.

**Disposition.** Adopted in a25223b: "mostly through the transitions", with the maximum errors (26 °C for the shift, at most 1.1 °C for the faithful reading). The interior scores were not committed.

## BSP-2 (overstatement)

`models/budyko_sellers/README.md`, line 499.

**Claim.** The global balance closes exactly under the faithful reading.

**Evidence.** The closure test and the −0.0000 °C entry in budyko1969_readings.csv apply to the present-day profile. Area integration of budyko1969_curves.csv gives means of about 10.64 and 7.49 °C for the −1% and −1.5% profiles. Eq. (6)’s planetary temperatures from budyko1969_numbers.csv are 10.39 and 7.27 °C. The page’s choices table already records a mismatch between the local albedo change and the change counted in eq. (6).

**Suggestion.** Qualify exact closure as a present-day result for eqs. (4)–(5), and refer to the documented eq. (6) mismatch for the perturbed states.

**Disposition.** Adopted. Exact closure is stated for today's profile only, and the perturbed states point to the choices table on eq. (6); their closure is not tested.

## BSP-3 (overstatement)

`models/budyko_sellers/README.md`, line 509.

**Claim.** Sellers’ present state follows from Tables 1–2 alone, and neither supplied input materially changes any score.

**Evidence.** The same bullet identifies an external ocean-fraction reconstruction and a supplied vapour-pressure law. In sellers1969_fidelity.csv, switching from ocean-circle fractions to band means moves Fig. 2’s ΔC RMSE from 0.9042 to 1.3356 kly yr⁻¹, a 48% increase, and ΔF from 0.8923 to 1.2925, a 45% increase.

**Suggestion.** Say the state was reconstructed without fitting to the plotted targets, using Tables 1–2 and two supplied inputs. Note the transport-score sensitivity and say which conclusions survive it.

**Disposition.** Adopted in a25223b: "Tables 1–2 and two supplied inputs". Band means worsen Fig. 2's ΔC and ΔF by 45–48%, and the no-transport null still misses every transport by 7.8 times or more.

## BSP-4 (overstatement)

`models/budyko_sellers/README.md`, line 560.

**Claim.** The statement that curve i is one of three equilibria reads as an exhaustive count.

**Evidence.** sellers1969_numbers.csv documents roots at 13.0493, 3.1182 and −99.0505 °C. test_curve_i_has_three_equilibria finds them from the default start and uniform starts at 250 and 175 K. Those solves establish three distinct solutions. They provide no exhaustive branch count.

**Suggestion.** Say that the reconstruction finds at least three equilibria, and keep the source observation that Sellers presents only the intermediate one.

**Disposition.** Adopted in a25223b: "at least three equilibria".

## DWP-7 (weak)

`models/daisyworld/README.md`, line 296.

**Claim.** The Fig. 1a explanation search is sensitive to fixed choices about step size and the initial seed.

**Evidence.** The fixed-time and loose-criterion families use ΔL = 0.01 throughout. In wl1983_readings.csv, going from τ = 50 to τ = 100 worsens Fig. 1b’s RMSE from 1.386 to 9.386 points and moves its establishment jump from 0.715 to 0.725. For the neutral ramp at r = 0.005347, the scalar solution scored against wl1983_printed_curves.csv gives about 8.32 points RMSE when the 1% seed is introduced at L = 0.6 and 20.43 when introduced at L = 0.77.

**Suggestion.** Keep the conclusion conditional on the tested protocols. Before ruling out a family more broadly, repeat the stepped comparison on a finer grid and check ramp seeds on both sides of the cold pre-growth interval.

**Disposition.** Adopted in wording in a25223b. The Fig. 1a verdict is stated as conditional on the tested protocols; the τ = 50 to 100 sensitivity of Fig. 1b (0.82 to 6.7 points) is reported; finer steps and warm-side ramp seeds are listed as untested. Not run.

## DWP-8 (weak)

`models/daisyworld/README.md`, line 310.

**Claim.** The 5% area cutoff is treated as an inherent tracing limit, even though the foot and tail help distinguish the Fig. 1a hypotheses.

**Evidence.** The existing wl1983_traces.png shows part of the low foot pulling away from the axis before the red trace starts. In wl1983_printed_curves.csv, 225 Fig. 1a columns survive the 5% cutoff, with endpoints at L = 0.8470 and 1.2169. A 10% cutoff leaves 202 columns and shifts the endpoints inward to 0.8750 and 1.2070.

**Suggestion.** Describe 5% as a conservative mask. Test whether the hypothesis ranking survives plausible cuts, and score separately any low-foot segments that can be distinguished from the axis and tick marks.

**Disposition.** Adopted in a25223b. The 5% cut is described as a conservative mask; every area score also carries a 10% cut (`rmse_area_above_10`), under which the order of the Fig. 1a hypotheses is unchanged. The low-foot segments are not traced separately (listed as open).

## BSP-5 (weak)

`models/budyko_sellers/README.md`, line 591.

**Claim.** The stated 0.0001 upper bound on the effect of the two alternative inputs is at the resolution of the threshold search.

**Evidence.** critical_s in fidelity_sellers1969.py returns the upper endpoint of a bracket of width at most 1e-4. sellers1969_numbers.csv records only the faithful threshold. sellers1969_solar.csv confirms 3.529 °C at S = 1.96 for the faithful model, and sellers1969_fidelity.csv gives alternative aggregate errors without the alternative temperatures or threshold brackets.

**Suggestion.** Archive the three temperatures at S = 1.96 and the three threshold brackets. Use a tighter solve to support the numerical bound, or describe the thresholds as indistinguishable at the search resolution.

**Disposition.** Fixed in a25223b. `sellers1969_numbers.csv` now holds T̄ at S = 1.96 under the faithful reading and both supplied inputs, and the jump under both inputs; the page describes the thresholds as equal within the search bracket of 10⁻⁴.

## BSP-6 (nit)

`models/budyko_sellers/README.md`, line 526.

**Claim.** S = 1.9573 corresponds to a 2.15% reduction from today’s S = 2.00.

**Evidence.** The threshold in sellers1969_numbers.csv gives (2.00 − 1.9573) / 2.00 = 2.135% using the displayed values. The separate 0.15% difference between model and scan is consistent with the two threshold values.

**Suggestion.** Use about 2.1%, or 2.14% if calculating from the displayed S, here and in the earlier results paragraph.

**Disposition.** Fixed in a25223b: 2.1%.
