# Phase-one evidence

This directory freezes the internal Regular structure comparison that preceded
the Flux repository. It proves feasibility and records design decisions; it is
not a release package and contains no installable Flux font.

- `phase-1-decision.md` is the bounded human-readable conclusion.
- `input-manifest.json` records the experiment's npm archives and selected
  source files. Its `upstream/...` paths refer to the temporary experiment tree;
  the same selected bytes now live under the repository's `sources/` boundary.
- `input-structure.json` inventories both source fonts and their union.
- `geometry-exceptions.json` quantifies Sans-only single-cell categories that
  still need production policy.
- `prototype-verification.json` records the independent structural, shaping, and
  rasterizer result for internal prototype C.
- `browser-metrics-final.json` and `browser-platform-fonts.json` record exact
  Chromium grid and custom-font ownership witnesses.
- `corpus.json` is the fixed rendered comparison surface.
- `screenshots/` retains fallback, A/B/C, MOTO, and Maple comparisons.

The prototype font binaries and builder are deliberately omitted. Production
code must implement the serialized policies independently rather than promote a
design experiment whose layout and hinting contracts were incomplete.
