---
purpose: Maple Mono CN 7.9 supplies a mature rendered comparison for CJK cell filling and category-specific symbol treatment.
---

# Maple comparison

Maple Mono CN 7.9 is fixed as a visual and product comparison from its official
GitHub release:
<https://github.com/subframe7536/maple-font/releases/tag/v7.9>. The inspected
`MapleMono-CN-unhinted.zip` was 140,216,987 bytes with SHA-256
`d41cb72721e99cfe4fbd1a7b0f182a013457de46aa612018f924dd024699d3b9`.

Maple demonstrates two useful product properties:

- a mature CJK code font keeps exact 600/1200 advances across mixed columns and
  box grids;
- ambiguous one-cell forms need category-aware geometry: enclosed numbers,
  geometric shapes, Roman numerals, and compatibility signs do not remain
  readable under one horizontal compression rule.

Flux does not copy Maple glyphs, source code, merger configuration, feature
catalogue, or release matrix. Maple 7's deprecated FontForge merger is not a
build-system precedent; Maple 8 beta is consulted only for its typed pipeline
and source/policy separation. Rendered comparisons are fixed under
`evidence/phase-1/screenshots/`.
