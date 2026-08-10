# Northstar

## Mission

Maintain Flux Mono SC as a practical personal derivative that gives IBM Plex
Mono-style code text and Simplified Chinese one coherent monospace grid. The
project exists to serve real local applications, beginning with Inspire, rather
than to create a separate font brand or maximize a public variant catalogue.

## Success criteria

- Latin code forms occupy one 600-unit cell and supported CJK forms occupy two,
  with exact advances in shaping engines, rasterizers, browsers, and terminals.
- Chinese, punctuation, symbols, marks, and box drawing are governed by explicit
  ownership and geometry policies; no accidental fallback or generic global
  compression substitutes for design judgment.
- Every release is reproducible from pinned OFL inputs and independently
  verifiable across the complete mapped repertoire and OpenType reachability
  graph.
- Desktop and Web artifacts carry correct names, copyright, provenance,
  licenses, checksums, and bounded delivery forms.
- Inspire consumes a tagged Flux Mono SC release as a pinned font artifact while
  keeping all font construction and policy authority in this repository.

## Hard constraints

- The user-facing family is `Flux Mono SC`; no primary family, subfamily,
  PostScript, menu, or CSS identity may contain IBM's Reserved Font Name `Plex`.
- IBM's copyright, `Plex` Reserved Font Name declaration, and OFL-1.1 terms stay
  attached to every Modified Version. IBM may be acknowledged as an upstream
  contributor but never presented as affiliated with or endorsing Flux Mono SC.
- Flux Mono SC declares no additional Reserved Font Name and is not described as
  a brand.
- IBM Plex Mono and IBM Plex Sans SC are the only glyph sources. MOTO MONO SC and
  Maple Mono are method and comparison references, never glyph, policy, or code
  inputs.
- Source bytes, versions, policies, and tool dependencies are pinned. Importing
  the Sans SC npm package must never execute its postinstall script.
- A builder and verifier may share serialized policy inputs, but not
  implementation logic or computed conclusions. Important properties require
  independent structural and rendered witnesses.
- Inspire does not consume an internal prototype. Integration starts only from
  a tagged Flux Mono SC release with a verified manifest and SHA-256 sums.
