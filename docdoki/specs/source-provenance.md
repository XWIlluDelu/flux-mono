---
purpose: Two exact OFL IBM source faces form a local, script-free and independently hash-checked build boundary.
covers:
  - sources/**
  - tools/check_sources.py
---

# Source provenance

## Goal

Make every Flux build attributable to exact upstream bytes without relying on a
mutable registry response, an installed npm dependency, or an upstream lifecycle
script.

## Checks

- `sources/manifest.json` is the authority for package identity, version,
  gitHead, npm archive integrity, archive SHA-256, selected file size, and
  selected file SHA-256.
- The Regular inputs are exact WOFF2 files from `@ibm/plex-mono@2.5.0` and
  `@ibm/plex-sans-sc@1.1.0`; both are 1000-UPM TrueType-outline fonts carrying
  their expected family, style, weight, cmap, GSUB, and GPOS structures.
- Normal builds read only tracked source files. A future source-renewal tool may
  download an npm archive into a temporary directory only after authenticating
  its registry integrity, and must extract without running scripts.
- `tools/check_sources.py` independently hashes and opens every tracked source,
  rejects unlisted package archives, and confirms the retained IBM copyright and
  `Plex` Reserved Font Name declaration.
- `LICENSE.txt` adds the modification copyright without removing or weakening the
  original IBM notice or OFL terms.

## Sources

- IBM package metadata and bytes are indexed by `sources/manifest.json`.
- IBM's retained OFL text is `sources/OFL-IBM-PLEX.txt`.
- The OFL modification guidance is documented in [[licensing]].
