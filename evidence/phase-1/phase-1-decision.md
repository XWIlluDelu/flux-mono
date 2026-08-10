# Regular structure prototype — phase 1 decision

Status: internal experiment only; publication and use by Inspire are forbidden.

## Frozen inputs

- `@ibm/plex-mono@2.5.0`, gitHead `2f9ba1b25957d958db71a849e85d72e3ecfb845a`, OFL-1.1
  - archive integrity matches the npm registry
  - Regular WOFF2 SHA-256 `ba204497f16b6d334cee9d1e963a831b73e3a56e1d6300a8489d18df7214b350`
- `@ibm/plex-sans-sc@1.1.0`, gitHead `222657a016f31e6d913ede88520de7dec84dc81b`, OFL-1.1
  - archive integrity matches the npm registry
  - package postinstall exists but was never executed
  - Regular WOFF2 SHA-256 `dc51399ce38f7200806df891476d7216a81c8aede47284e421a54413608c407c`
- MOTO MONO SC 0.800 reference: commit `f292e0cc49de731d62f686043f1d2e08976e7f6a`, Regular artifact SHA-256 `fb801c999825e19d23ca2a27ee278f76c3c6266e013aefae063251938342b00b`
- Maple Mono CN 7.9 reference: official release archive SHA-256 `d41cb72721e99cfe4fbd1a7b0f182a013457de46aa612018f924dd024699d3b9`

`input-manifest.json` and `input-structure.json` carry the bounded machine-readable evidence.

## Frozen evaluation surface

The corpus covers:

- ASCII identity, TypeScript, Python, paths and numeric data;
- exact ten-single-cell/five-double-cell comparisons;
- mixed Chinese/Latin columns and Markdown-style box grids;
- SC punctuation and fullwidth forms;
- Greek, math, combining marks and precomposed composites;
- ambiguous-width number forms, enclosed numbers, geometric and compatibility symbols;
- mapped rare SC and CJK-extension characters.

It is rendered at 12, 14, 16 and 20 CSS px with synthesis and ligatures disabled. Current CSS fallback, prototypes A/B/C, MOTO 0.800 and Maple CN 7.9 use the same page and text.

## Prototype variants

- A: preserve Sans SC geometry; add 100 units to each side of the normal 1000-unit CJK cell.
- B: scale normal CJK 104% in both axes and shift 20 units down.
- C: scale normal CJK 102% horizontally only; preserve vertical geometry; fit Sans-only one-cell symbols by their ink bounds and prefer upstream half/proportional alternates where available.

All are unhinted internal prototypes. Mono owns overlapping Unicode mappings; Sans SC supplies only missing mappings. Sans SC layout tables are deliberately not merged at this stage.

## Structural result

Prototype C:

- 29,941 Unicode mappings and 29,904 glyphs;
- exact union of the two source cmaps;
- 32 zero-width mappings, 1,305 single-cell mappings and 28,604 double-cell mappings;
- 7,938,724-byte TTF, SHA-256 `4f1a81c538d113b8b1c9ef1e08b5d080d05aff67090079a1093d8b70bfece351`;
- 3,727,632-byte WOFF2, SHA-256 `bd9a62bc1946fdea7bcc9f7dfb4995ed858e50857909e4fdff3956a6e25b0a20`.

Independent verification established:

- 1,043 unchanged Mono-owned mappings preserve their complete decomposed outline exactly;
- all six Mono mappings that violate the pinned cell policy are changed through cloned glyphs, never by mutating a still-reachable upstream glyph;
- 28,691 unique Sans glyph/width topologies match their selected upstream source;
- 28,402 ordinary CJK glyphs satisfy the C geometry transform exactly;
- 102 Sans source glyphs aliased across conflicting width classes are split;
- all 29,934 visible mappings shape to the exact expected advance under `en`, `zh-Hans`, `zh-Hant`, `ja` and `ko`;
- FreeType loads all 29,941 mapped code points;
- all frozen corpus sequences shape to the expected total width.

The verifier caught and caused removal of one real prototype defect: changing the zero-width PUA glyphs `dieresisacute` and `dieresisgrave` in place moved the accents in ordinary `ǘ/ǜ`. The builder now clones any changed existing glyph and rebinds only its target cmap mappings, preserving component/layout reachability.

## Browser result

Real Chromium reports only the custom Prototype C face for every frozen-corpus row, including rare SC, Greek/math and component-reachability rows. There is no fallback font.

At 16 px:

- current CSS fallback: ten Mono ASCII cells = `96.015625px`; five Sans SC CJK cells = `80.015625px`; delta `-16px`;
- A, B and C: both sides = `96.015625px`; delta `0`.

The same exact equality holds at 12, 14 and 20 px. The comparison page has no horizontal overflow and Chromium reports zero console errors/warnings.

Screenshots are under `evidence/screenshots/`; C/MOTO/Maple use the expanded symbol corpus in `*-16-final-corpus.png`.

## Design decision

The 600/1200 architecture passes. Prototype C is the baseline for ordinary CJK:

- keep Plex Mono's 600-unit Latin/code cell unchanged;
- use 1200-unit CJK cells;
- preserve Sans SC vertical geometry;
- apply only a 1.02 horizontal expansion to ordinary 1000-unit CJK glyphs;
- preserve upstream Mono shapes and layout graph unless an explicit policy owns a change.

A is structurally sound but leaves slightly too much horizontal air. B is visibly and metrically more aggressive than needed, especially at 12 px. C keeps the IBM family relationship while filling the 1200-unit cell more deliberately.

## Geometry work that remains

The generic one-cell ink fit is evidence, not a production policy. Among 288 Sans-only one-cell mappings:

- 228 need some horizontal fit;
- 193 would be compressed below 75% by the generic rule;
- the severe set contains 92 PUA aliases, 50 enclosed alphanumerics, 15 geometric shapes, 13 number forms, 13 math operators and smaller compatibility groups.

The common failure is visible in the comparison: one horizontal transform cannot serve Greek letters, Roman numerals, enclosed numbers, square geometric symbols and multi-character compatibility signs.

The production geometry policy must therefore distinguish at least:

- `letter-fit-x`: Greek and other letterforms, preserving cap/x-height;
- `fit-uniform`: square, circle, triangle and enclosed-symbol geometry;
- `compose/redraw`: `℃`, `℉`, multi-character compatibility signs and crowded number forms;
- `connector`: box-drawing glyphs may intentionally touch/overhang the cell;
- `mark`: zero-width combining placement;
- an explicit PUA policy: preserve with derived narrow geometry, or deliberately omit legacy aliases. No implicit choice is acceptable.

## Prototype limitations

- no Sans SC GSUB/GPOS/BASE merge;
- no production language-system policy;
- no hinting/autohinting decision;
- no Medium/Bold masters;
- no desktop/Web release split;
- internal temporary family name only;
- no right to publish or integrate into Inspire.

The source Sans SC and output both have no format-14 UVS cmap entries; this is not a dropped prototype feature.

## Gate verdict

Phase 1 passes: the two-source structure is viable, the 600/1200 contract is correct, and the ordinary CJK visual baseline is selected. A production repository can now be created after choosing its independent family/repository name. The first production milestone should freeze source/ownership/width/geometry documents before reimplementing the builder; the temporary prototype is evidence, not code to copy wholesale.
