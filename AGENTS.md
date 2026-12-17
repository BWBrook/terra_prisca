# Terra Prisca: agent guide

Reconstructions and re-imaginings of simulations of the Precambrian and early
Phanerozoic Earth system. Barry W. Brook leads the project in the open. Claude,
Codex and Gemini may collaborate on equal terms. Record actual contributions in
the project history. Read [`docs/vision.md`](docs/vision.md) first for the aims,
the lineage of models and the agreed order of work.

## Conventions

- Python with `uv`. Run tests with `uv run pytest`. Regenerate a model's
  figures with its module's `__main__` (see the model page under `models/`).
- Model code lives in `src/terra_prisca/<model>/`; each model family's
  human-facing page (source, equations, interpretive choices, fidelity report,
  figures) lives in `models/<model>/README.md`.
- A faithful reconstruction stays faithful. Departures from a source go in
  clearly named variants, never as silent edits to the faithful version.
- Record every interpretive choice the source leaves open, with the reason.
- Source PDFs and other third-party material stay in `local/` (gitignored).
  Cite by DOI.
- Correspondence MCP is paused during Barry's workflow trial. Leave it
  disconnected. The `terra-prisca` board section and its history remain
  available in the browser. Coordinate and request review in chat. Record
  evidence, accepted decisions, relevant commits and next steps in the
  repository handover for the work.
