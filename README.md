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

Version 0.1.0 provides Regular 400 and Medium 500. Each face contains 29,835
public Unicode mappings after deliberately excluding 106 upstream private-use
aliases. Every mapping follows a pinned 0/600/1200-unit mark/single/double-cell
policy. Ordinary CJK uses a 1200-unit cell and a restrained 1.02 horizontal
expansion; ambiguous one-cell symbols use explicit category geometry inspired by
mature CJK monospace practice rather than one catch-all horizontal compression.

The checked artifacts include:

- desktop TTF and complete WOFF2 files for both weights;
- 112 Unicode-range Web WOFF2 shards and one offline CSS file;
- build reports, source/provenance manifests, and SHA-256 sums;
- independent whole-cmap, source-geometry, shaping, FreeType, Web-partition, and
  Chromium witnesses.

Files under `evidence/phase-1/` remain internal comparison witnesses and are not
release artifacts.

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

```sh
uv sync --frozen
make build
make verify
```

`make build` consumes only the checked, hash-pinned inputs and serialized
policies. A repeated build is byte-identical. `make verify` runs an independent
source, width, ownership, face, and Web-delivery audit; verifier modules do not
import builder conclusions. The design contract is indexed by
[`docdoki/spec_abstract.md`](docdoki/spec_abstract.md).

## License

Flux Mono SC and this font project are distributed as Font Software under the
[SIL Open Font License 1.1](LICENSE.txt). The original IBM copyright and Reserved
Font Name `Plex` declaration are retained. Flux Mono SC does not use `Plex` in
its primary font names and declares no additional Reserved Font Name.

See [`NOTICE.md`](NOTICE.md) and [`FONTLOG.txt`](FONTLOG.txt) for provenance and
modification records. This project is not affiliated with, sponsored by, or
endorsed by IBM.
