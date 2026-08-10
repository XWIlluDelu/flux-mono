---
scope:
  - sources/**
  - policies/**
  - tools/**
  - tests/**
  - artifacts/**
  - evidence/**
  - README.md
  - LICENSE.txt
  - NOTICE.md
  - FONTLOG.txt
---

# Regular production

## Objective

Turn the accepted Regular structure experiment into an independently licensed,
reproducible, and verifiable Flux Mono SC production face without promoting the
temporary prototype or expanding prematurely into additional weights.

## Current state

- Complete: exact Regular/Medium source bytes and source checker; Ghostty/uucode
  Unicode 17 width authority; full 29,835-mapping width and ownership policies;
  explicit geometry/source-repair/Web-partition policies; deterministic builders;
  production TTF/full-WOFF2/Web artifacts; independent static/Web verifiers.
- Complete: Regular and Medium each satisfy 0/600/1200 advances, exact source or
  declared derived geometry, HarfBuzz multi-language shaping, FreeType 1:2
  rasterizer advances, Ghostty face ownership, and Chromium 400/500 rendering
  without fallback, synthesis, overflow, errors, or warnings.
- Complete: two successive full builds were byte-identical. The Web delivery is
  two disjoint 56-shard partitions (15,707,536 WOFF2 bytes total).
- Intentionally absent: Bold, Italic, locale variants, Nerd Font symbols,
  programming ligatures, and variable axes.

## Completed actions

- [x] Import and independently reproduce the pinned Unicode width authority.
- [x] Resolve PUA, enclosed, geometric, Roman-number, math, compatibility-sign,
  mark, connector, and ordinary-CJK policy classes.
- [x] Preserve Mono layout ownership while deriving Sans outlines without
  shared-glyph mutation.
- [x] Implement deterministic Regular/Medium builders from serialized policies.
- [x] Implement independent whole-face and Web-delivery verifiers plus fixed
  Chromium/Ghostty evidence.
- [x] Keep the initial release unhinted rather than inventing an unverified
  desktop autohint policy.

## Decisions

- The family is `Flux Mono SC`; it is a personal OFL derivative, not a brand, and
  declares no additional Reserved Font Name.
- IBM Plex Mono owns overlapping code points. Sans SC contributes missing
  coverage. Ordinary CJK uses a 1200-unit cell and the selected 1.02 horizontal
  baseline.
- Regular is the only production target until the complete design and verifier
  hold. Inspire consumes only a future tagged release.

## Dead ends

- ❌ Mutating a mapped upstream glyph in place — PUA width repair corrupted
  ordinary precomposed Latin glyphs through component reuse.
- ❌ Applying one horizontal fit to every Sans-only single-cell character — it
  makes enclosed, geometric, compatibility, and crowded number forms visibly
  distorted.
- ❌ Treating build success or a screenshot as a font verifier — neither proves
  complete ownership, reachability, shaping, or fallback absence.

## Handoff

The v0.1.0 contract is closed. Rebuild with `make build`, verify with
`make verify`, and change a policy only together with its independent witness.
Inspire consumes tagged Web artifacts and hashes; it must not copy this build
logic. Add another style only for a concrete consumer and re-run the fixed visual
surface at that actual weight.
