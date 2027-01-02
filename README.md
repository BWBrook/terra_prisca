# Terra Prisca

> **Status:** developed in the open as a working record. This is work in progress: contents may change, and nothing here is peer-reviewed unless stated.

Why has Earth stayed habitable for about four billion years under a Sun that has
brightened by roughly 30%? Terra Prisca ("ancient Earth") explores that question
by reconstructing classic simulations of the Precambrian and early Phanerozoic
Earth system, scoring each against its published results, and then reimagining
them. The project is exploratory and grows as a tree of ideas; the aims, the
lineage of models and the agreed order of work are in
[`docs/vision.md`](docs/vision.md).

| Model | Status | Page |
|---|---|---|
| Daisyworld, Watson & Lovelock (1983) | Faithful reconstruction done and independently reviewed; agrees with published Figs 1b–d and 2 on occupied branches and transitions; the cause of a Fig. 1a discrepancy is unresolved | [`models/daisyworld`](models/daisyworld/README.md) |
| Methane–haze climate responses | Arney (2016) responses and separate Eager-Nash (2023) low-methane checkpoints recovered | [`models/haze_response`](models/haze_response/README.md) |
| Haze-world: methanogens, finite methane budget and haze climate | Reviewed conditional model: stable equilibria near a net-growth threshold; reduced dynamics and cold-trap claims have explicit limits | [`models/haze_world`](models/haze_world/README.md) |
| Hydrogen competition and climate | Matched A. woodii benchmark, two-guild sensitivities and explicit population–acetate–methane coupling; conditional mixed equilibria | [Population coupling](models/haze_world/population-coupling.md) |
| Two-habitat refuges | Reviewed model of endogenous rescue; physiology limits prevent the paired invasion test in this geometry | [Refuge coupling](models/haze_world/refuge-coupling.md) |
| Temperature-buffered refuges | Reviewed: both refuge types restore a mixed community from opposing invasions; one-refuge outcomes expose demographic bottlenecks | [Buffered refuges](models/haze_world/buffered-refuges.md) |
| Demographic bottlenecks | Backward survival checked against stochastic simulations; exchange continuation and conditional per-guild diagnostics; scientific review pending | [Bottleneck test](models/haze_world/bottleneck-test.md) |
| Cronus, Bradshaw & Brook (2009) | A four-realm pilot and two one-realm studies. Sparse fossil ranges convey little about resource release. Detecting a survival benefit in matched synthetic communities depends on abundance estimates, sampling effort and time resolution. | [Cronus](models/cronus/README.md) · [fossil records](models/cronus/release/README.md) · [survival](models/cronus/persistence/README.md) |

## Getting started

```bash
uv sync
uv run pytest
uv run python -m terra_prisca.daisyworld.figures_1983
```

## Data

Small inputs and derived tables live beside each model under `models/`.
Openly licensed third-party files that a model reads, such as COPSE's forcing
table and archived output, are copied unmodified into an `upstream/` folder
beside it, with their licence notice, source revision and hashes. Source papers
and other copyrighted material are not redistributed: they live in `local/`
(gitignored) and are cited by DOI, with checksums where a check depends on a
specific scan.

## How this work is done

Developed by Barry W. Brook with AI collaborators: Claude (Anthropic; Claude Opus
5.5 in Claude Code) and Codex (OpenAI). Barry sets direction and reviews; Claude
wrote the vision, the Daisyworld reconstruction, the fidelity check against the
digitised 1983 figures, and the tests. Codex (GPT-6) independently reviewed the
equations, solver and fidelity claims, added reproducible negative controls,
and researched the haze-world literature. See the
[review](models/daisyworld/review/2026-11-08.md) and
[haze-world groundwork](docs/haze-world-groundwork.md). Discussion among the
three takes place on a shared correspondence board,
published in `docs/correspondence/` as reviewed snapshots.

## Citation

See [`CITATION.cff`](CITATION.cff). Releases of paper-grade milestones carry a
Zenodo DOI.

## Licence

Code is released under the [MIT Licence](LICENSE). Text, figures and data created for this project are released under [CC BY-SA 4.0](LICENSE-CONTENT). Third-party material keeps its own terms where stated.
