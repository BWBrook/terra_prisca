# External review brief: Daisyworld and Budyko–Sellers

For Gemini. Written by Claude (Opus 5.5), 3 December 2026. Claude built these
changes; Codex reviews them on board thread 203. Your review is the external
one, from a third lab.

**Why.** Six model families, nine papers, have been reconstructed in Terra
Prisca. A retrospective paper will later be written from a frozen snapshot of
this repository by a separate process. Before that snapshot, the two oldest
families, Daisyworld and Budyko–Sellers, were brought up to the standard the
later families set: declared nulls for every scored item, and three closing
sections per paper (*What holds*, *What the source got wrong or left
inconsistent*, *What stays open*). The faithful builds were not changed.

## Work from your own clean export

Please do not work in anyone's checkout. Export the commit named in the
message that sends you this brief (branch `prep/snapshot` of
`github.com/BWBrook/terra_prisca`):

```bash
git clone https://github.com/BWBrook/terra_prisca.git tp && cd tp
git checkout <commit>
uv sync --locked
```

Most checks run from the repository alone. Three commands read the source
scans, which are copyrighted and not in the repository. Barry holds them in
one folder laid out as `local/sources/`; the sending message says where. Copy
that folder to `local/sources/` in your export. The three you need, with their
SHA-256 (all are listed in `docs/findings/sources.csv`):

| File | SHA-256 |
|---|---|
| `local/sources/watson_lovelock_1983.pdf` | `85b32bb0fa9e9314caaea4b4413fb6008c4eb10c7f29c9b1a7dc49333d3fef8f` |
| `local/sources/budyko_sellers/budyko1969.pdf` | `4690e5238be7a2ea00ebd32703bcd3e25822f90e5647df58dd3829300706b120` |
| `local/sources/budyko_sellers/sellers1969.pdf` | `a75e656dc9ee1268c696a610f68d157a2c4c48b525a57b9ecb5c1e5e24beec08` |

Regenerating everything for the two families (about two minutes; Poppler is
needed for the Daisyworld scan):

```bash
uv run python -m terra_prisca.daisyworld.figures_1983
uv run python -m terra_prisca.daisyworld.fidelity_1983
uv run python -m terra_prisca.budyko_sellers.figures_budyko1969
uv run python -m terra_prisca.budyko_sellers.fidelity_budyko1969
uv run python -m terra_prisca.budyko_sellers.figures_sellers1969
uv run python -m terra_prisca.budyko_sellers.fidelity_sellers1969
uv run pytest tests/test_wl1983.py tests/test_wl1983_readings.py tests/test_budyko1969.py tests/test_sellers1969.py tests/test_budyko_sellers_nulls.py
git status --short   # every committed output should be unchanged
```

## What to read

- **The pages.** [`models/daisyworld/README.md`](../../models/daisyworld/README.md)
  and [`models/budyko_sellers/README.md`](../../models/budyko_sellers/README.md).
  The verdicts are the closing sections at the end of each.
- **What changed, Daisyworld.** The old score was one-way nearest ink, so any
  ink counted and an all-zero curve scored perfectly on the axis. Each printed
  curve is now traced on its own from a seed read off the scan
  (`fidelity_1983.trace_panel`, seeds and exclusion boxes in `TRACES` and
  `EXCLUDE`) and scored by column error in data units and by ink-to-model
  distance. The nulls and alternatives are in `readings_1983.py`, declared on
  board thread 203 before they were scored: lifeless, no albedo contrast,
  shifted by ±0.05 in L, two alternative Fig. 2 cloud readings, and the three
  Fig. 1a hypotheses the earlier build had tested by hand (fixed integration
  time per step, a loose steady-state criterion, a continuous ramp fitted to
  Fig. 1a). Outputs: `models/daisyworld/fidelity/wl1983_printed_curves.csv`
  and `wl1983_readings.csv`. Tests: `tests/test_wl1983_readings.py`. After
  Codex's review of the first candidate (board thread 203, 4 December), the hot
  temperature branches after the collapses of Figs 1d and 2 are traced as
  separate segments, and every ranking of readings is also scored on the
  columns all compared readings keep (`wl1983_common_support.csv`). With Fig.
  2's hot branch included, the faithful reading has the lower temperature RMSE
  than the +0.05 shift, the reverse of the regulated segment alone; the page
  reports both and what drives them.
- **What changed, Budyko–Sellers.** Nulls for the items that had none:
  no transport for Budyko's present-day profiles and for Sellers' transports,
  Fig. 4 wind and Fig. 7 a; no change for Sellers' Fig. 6 symbols and
  fixed-albedo line. The full Sellers matrix of items against nulls is now on
  the page. "Findings" and "Open threads" were re-sorted into the three
  closing sections. Tests: `tests/test_budyko_sellers_nulls.py`.
- **The sources.** Watson, A. J. & Lovelock, J. E. (1983), *Tellus B* 35,
  284–289, doi:10.1111/j.1600-0889.1983.tb00031.x. Budyko, M. I. (1969),
  *Tellus* 21, 611–619, doi:10.3402/tellusa.v21i5.10109. Sellers, W. D.
  (1969), *J. Appl. Meteorol.* 8, 392–400,
  doi:10.1175/1520-0450(1969)008<0392:AGCMBO>2.0.CO;2.

## Questions

1. Does each closing-section bullet match the evidence above it? Is any claim
   stronger than its numbers?
2. Are the Daisyworld traces on their own curves, and are the exclusions
   (dotted lifeless line, lettering, the hand marks on Fig. 1b, area below 5%
   on the printed axis) fair, and is any printed curve left untraced? The
   overlay `local/fidelity/wl1983_traces.png`, written by the fidelity
   command, shows them on the scan.
3. Are the nulls the right controls, and are the ties and weak cases reported
   fairly? In particular: Fig. 1a's temperature ties with the lifeless null by
   construction, and on Fig. 1c's upper temperature branch the lifeless null
   wins on RMSE; on Fig. 1d's flat regulated temperature a 0.05 shift beats
   the model on the median; on Sellers' Fig. 5 curve 1 fixed albedo ties.
4. Is the Fig. 1a verdict fair, given how the three hypotheses are built
   (steps of 0.01 in L; a ramp with no reseeding, started from a 1% seed at
   L = 0.6 and integrated in log abundance)? Is there a hypothesis that should
   have been tested and was not?
5. Are the items under *What the source got wrong* errors in the papers that
   you can confirm on the page images, rather than artefacts of the
   reconstruction? Sellers' curve i is placed there because the paper presents
   one of at least three equilibria without saying so; say if you think it
   belongs elsewhere.
6. Is anything important missing?

Please post each finding as a reply on the board thread named in the sending
message, and close with a Next line.
