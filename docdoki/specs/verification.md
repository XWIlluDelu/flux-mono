---
purpose: Release claims require an implementation-independent audit of repertoire, reachability, shaping, rasterization, naming, licensing, and rendered grid behavior.
covers:
  - evidence/**
---

# Verification

## Goal

Make font correctness falsifiable through witnesses that do not trust the
builder's success or reuse its implementation decisions.

## Checks

- The verifier reads serialized source and policy inputs independently; it does
  not import builder modules, builder helper functions, or builder output
  summaries.
- Exact cmap union, width classes, glyph ownership, transformed geometry, cloned
  reachability, table closure, names, copyright, license metadata, and hashes are
  checked structurally.
- Every visible mapped code point shapes under `en`, `zh-Hans`, `zh-Hant`, `ja`,
  and `ko`; corpus sequences exercise combining marks, substitutions, mixed
  scripts, compatibility forms, symbols, and box drawing.
- FreeType loads the complete mapped repertoire. HarfBuzz verifies aggregate
  advances and language-specific substitutions from decoded SFNT bytes rather
  than assuming the local HarfBuzz build can decode WOFF2.
- Chromium proves exact 1:2 advances, custom-font ownership without fallback,
  multiple CSS sizes, representative symbol geometry, no overflow, and a clean
  console.
- Desktop terminal evidence covers at least one renderer whose cell policy is
  the pinned width-policy source.
- A release manifest is produced only after all required checks pass against the
  exact release files.

## Non-goals

- A screenshot alone does not prove glyph ownership, complete coverage, or
  reachability safety.
- Passing the phase-one structural prototype does not attest production layout,
  hinting, names, or release packaging.
