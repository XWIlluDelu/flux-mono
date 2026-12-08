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
- Exact public cmap union-minus-PUA, width classes, glyph ownership,
  weight-specific source geometry, explicit vertical metrics and clipping
  bounds, the one declared U+9752 source repair, table closure, names,
  copyright, license metadata (`name` IDs 0, 13, 14), and hashes are checked
  structurally for both Regular and Medium.
- Every visible mapped code point shapes under `en`, `zh-Hans`, `zh-Hant`, `ja`,
  and `ko`; corpus sequences exercise combining marks, substitutions, mixed
  scripts, compatibility forms, symbols, and box drawing.
- FreeType loads the complete mapped repertoire. HarfBuzz verifies aggregate
  advances and language-specific substitutions from decoded SFNT bytes rather
  than assuming the local HarfBuzz build can decode WOFF2.
- Chromium proves exact 1:2 advances for genuine 400 and 500 faces with
  synthesis disabled, joined multiline box-drawing rows across common pixel
  sizes, unclipped tall marks/CJK, custom-font ownership without fallback,
  representative symbol geometry, no overflow, and a clean console.
- Ghostty 1.3.1 resolves representative ASCII, CJK, packed-Roman, enclosed, and
  composed compatibility characters to Flux Mono SC under an isolated config;
  Ghostty's pinned Unicode 17 tables are also the serialized width-policy source.
- The Web verifier proves 112 files are valid WOFF2 containers (`wOF2` header
  and `woff2` flavor) forming two disjoint 56-shard partitions, each exactly
  matching the complete static face, vertical metrics, copyright/license `name`
  IDs (0, 13, 14), and generated CSS ranges; the static-face verifier checks
  plain SFNT (`00010000`) and WOFF2 (`wOF2`) containers for full faces.
- A release manifest is produced only after all required checks pass against the
  exact release files.

## Non-goals

- A screenshot alone does not prove glyph ownership, complete coverage, or
  reachability safety.
- Passing the archived phase-one prototype does not attest a current release;
  only the checked production artifacts and their independent verifiers do.
