---
purpose: Regular A/B/C comparison established the 600/1200 architecture, ordinary-CJK baseline, and exception surface before production code.
---

# Phase-one prototype

The frozen internal comparison lives under `evidence/phase-1/`; its full bounded
summary is `phase-1-decision.md`. The prototype artifacts themselves are omitted
because they are unhinted, lack the production Sans SC layout policy, and carry
an internal family name that must never become a release.

The selected C baseline preserves Mono's 600-unit code cell, assigns CJK a
1200-unit double cell, and applies a 1.02 horizontal scale with preserved
vertical geometry to ordinary 900–1100-unit Sans SC glyphs. Its verified union
contains 29,941 mappings and 29,904 glyphs. Chromium measured exact equality
between ten ASCII cells and five CJK cells at 12, 14, 16, and 20 CSS pixels with
no font fallback.

The comparison also bounded the design work rather than hiding it: of 288
Sans-only one-cell mappings, 228 require fitting and 193 would shrink below 75%
under the generic prototype rule. PUA aliases, enclosed alphanumerics, geometric
shapes, number forms, math, and compatibility signs therefore require separate
policy classes.

The independent verifier caught one component-reachability defect before the
baseline was accepted. The machine-readable report, source inventory, exception
inventory, browser metrics, platform-font witness, corpus, and selected
screenshots remain together under the phase-one directory so later production
work can challenge rather than reinterpret the result.
