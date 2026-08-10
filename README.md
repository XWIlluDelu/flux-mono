# Flux Mono SC

Flux Mono SC is a personal Simplified Chinese monospace derivative for code,
terminal, and tabular text. It combines the Latin and coding forms of IBM Plex
Mono with Simplified Chinese coverage derived from IBM Plex Sans SC, then gives
the result one strict grid: 600 units per single cell and 1200 units per double
cell.

This is a practical downstream font, not an IBM product and not a compatibility
alias for IBM Plex. The primary family and PostScript names are independent;
IBM and the Plex designers are acknowledged only as upstream contributors.

## Current state

The Regular structural prototype has established that the two inputs can form a
29,941-code-point union with exact 1:2 browser advances. Ordinary CJK geometry
uses a 1200-unit cell and a restrained 1.02 horizontal expansion. That prototype
is evidence, not a release: layout merging, category-specific symbol geometry,
hinting, additional weights, and independent release verification remain under
development.

No Flux Mono SC font is currently released. Files under `evidence/phase-1/`
are internal comparison witnesses and must not be installed or redistributed as
release artifacts.

## Intended outputs

Once the Regular contract is complete, this repository will produce:

- desktop TTF and complete WOFF2 files;
- Unicode-range Web WOFF2 shards and CSS;
- a source/provenance manifest and SHA-256 sums;
- independent whole-cmap, shaping, rasterizer, browser, and terminal checks.

Consumers such as Inspire will vendor only tagged release artifacts and their
manifest. They will not copy this repository's build logic or fetch fonts from a
runtime CDN.

## Sources

The first build line is fixed to:

- `@ibm/plex-mono@2.5.0`;
- `@ibm/plex-sans-sc@1.1.0`.

Exact archive integrity, source revisions, and selected input hashes live in
[`sources/manifest.json`](sources/manifest.json). Source imports never execute
the Sans SC package's postinstall script.

MOTO MONO SC supplies prior whole-font verification lessons. Maple Mono CN 7.9
is a mature comparison for CJK grid and symbol treatment. Neither project is a
glyph source for Flux Mono SC.

## Build

The production builder is not implemented yet. The active design and build
contract is indexed by [`docdoki/spec_abstract.md`](docdoki/spec_abstract.md).
Do not promote the phase-one temporary prototype into a release builder.

## License

Flux Mono SC and this font project are distributed as Font Software under the
[SIL Open Font License 1.1](LICENSE.txt). The original IBM copyright and Reserved
Font Name `Plex` declaration are retained. Flux Mono SC does not use `Plex` in
its primary font names and declares no additional Reserved Font Name.

See [`NOTICE.md`](NOTICE.md) and [`FONTLOG.txt`](FONTLOG.txt) for provenance and
modification records. This project is not affiliated with, sponsored by, or
endorsed by IBM.
