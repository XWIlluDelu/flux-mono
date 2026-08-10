---
purpose: MOTO MONO SC failures and verification methods that constrain Flux without becoming copied policy or code.
---

# MOTO lessons

MOTO MONO SC is a direct methodological predecessor, not a font input. The
reference state is commit `f292e0cc49de731d62f686043f1d2e08976e7f6a`; its
historical design records are preserved on `origin/archive/docs` in
<https://github.com/XWIlluDelu/moto-mono>.

The reusable lessons are structural:

- decide terminal cell width before glyph geometry;
- represent geometry as explicit `place`, `fit`, `compress`, connector, or
  redraw policy rather than one global scale;
- clone shared outlines before changing one mapping;
- traverse complete cmap, components, GSUB, GPOS, GDEF, and extension lookups;
- compare the whole mapped repertoire under multiple shaping languages, not only
  a hand-picked changed set;
- keep the builder and verifier implementation-independent;
- preserve pinned inputs, hashes, rendered grids, and release artifacts so a
  result can be reproduced and challenged.

MOTO once missed an Extension Lookup and damaged unrelated characters under
language-specific shaping. Flux treats generic OpenType reachability as a
release property rather than enumerating only currently known lookup forms.

The Flux phase-one verifier independently found the same class of ownership bug
in a different source: widening Mono PUA dieresis glyphs in place moved accents
in ordinary precomposed Latin characters. The durable rule is recorded in
[[regular-design]]; MOTO code is not copied to implement it.
