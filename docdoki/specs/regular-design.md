---
purpose: Regular merges Mono-owned code forms with Sans SC coverage under one explicit 0/600/1200 width, ownership, and geometry model.
covers:
  - policies/**
  - evidence/phase-1/**
---

# Regular design

## Goal

Produce one independently named Regular face whose Latin, CJK, punctuation,
symbol, mark, and connector behavior is designed as a coherent code font rather
than a CSS fallback stack.

## Binding constraints

- The font uses 1000 units per em. Every mapped glyph resolves to a 0-unit mark,
  600-unit single cell, or 1200-unit double cell under the pinned width policy.
- IBM Plex Mono owns every overlapping Unicode mapping and every Mono-only
  mapping. IBM Plex Sans SC supplies only mappings absent from Mono unless an
  explicit policy entry says otherwise.
- An existing glyph changed for one owned mapping is cloned and rebound; the
  upstream glyph remains unchanged for any other cmap, component, GSUB, GPOS, or
  GDEF reachability path.
- Ordinary Sans SC CJK glyphs with 900–1100-unit source advances receive a
  1200-unit advance, 1.02 horizontal scale, preserved vertical scale, and
  horizontal centering by source advance.
- One-cell letterforms, enclosed forms, geometric symbols, compatibility signs,
  connectors, marks, and PUA aliases use separate explicit geometry policies.
  A catch-all horizontal compression is not a valid production policy.
- Primary family and PostScript names are `Flux Mono SC` and `FluxMonoSC-*`.
  Upstream names may remain only in non-promotional provenance metadata.

## Non-goals

- Regular does not promise Traditional Chinese, Japanese, Korean, vertical text,
  italic CJK, programming ligatures, Nerd Font icons, or a variable-font axis.
- The phase-one prototype is not production source and may not be released or
  integrated into Inspire.

## Sources

- The serialized baseline is `policies/regular-baseline.json`.
- Prototype findings and fixed comparison material are summarized by
  [[phase-one-prototype]].
