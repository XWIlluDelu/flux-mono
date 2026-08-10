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

- Working: the public repository, OFL boundary, exact Regular source bytes,
  source manifest/checker, serialized ordinary-CJK baseline, fixed corpus, and
  phase-one evidence are present.
- Working: the 600/1200 architecture and ordinary-CJK C geometry have passed
  independent structural, shaping, FreeType, and Chromium checks in the bounded
  prototype.
- Broken/blocked: no production width authority, category geometry policy,
  layout merge, hinting decision, builder, production verifier, or installable
  Flux artifact exists yet.
- Modified files: this initial repository scaffold and its pinned source/evidence
  set.

## Next actions

- [ ] Implement a pinned Unicode width authority independently from MOTO code and
  account for every union mapping.
- [ ] Resolve one-cell policy classes, including PUA aliases, enclosed forms,
  geometric shapes, number forms, math, compatibility signs, marks, and
  connectors.
- [ ] Specify Mono/Sans layout ownership and reconstruct complete component,
  GSUB, GPOS, and GDEF reachability without in-place shared-glyph mutation.
- [ ] Implement the Regular builder from the serialized policies rather than
  copying the temporary prototype.
- [ ] Implement an independent verifier and fixed rendered comparisons for the
  exact production files.
- [ ] Decide desktop hinting only after unhinted production geometry passes.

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

Start from the source checker and `policies/regular-baseline.json`, then build a
new width policy whose output can be consumed by both builder and verifier while
the implementations remain independent. The phase-one directory fixes the
comparison surface and known exception counts; its prototype binaries and code
are deliberately absent.
