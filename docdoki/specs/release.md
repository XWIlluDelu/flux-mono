---
purpose: Tagged releases are self-contained OFL desktop and Web font artifacts with one manifest and explicit consumer pinning.
covers:
  - LICENSE.txt
  - NOTICE.md
  - FONTLOG.txt
---

# Release

## Goal

Publish installable Flux Mono SC files that can be reproduced, audited, and
consumed without transferring the font's construction authority into downstream
applications.

## Checks

- A release contains desktop TTF, complete WOFF2, Unicode-range Web WOFF2 shards,
  CSS, SHA-256 sums, the source/provenance manifest, OFL text, notice, and
  FONTLOG.
- Internal names, filenames, CSS family, metadata, and PostScript names use Flux
  Mono SC identities and never the Reserved Font Name `Plex`.
- IBM copyright and the `Plex` Reserved Font Name declaration remain visible in
  both files and release documentation; the modification copyright identifies
  XWIlluDelu without declaring a new Reserved Font Name.
- Development builds and unverified prototypes use an internal-only family name
  and cannot be mistaken for a release.
- Release files are immutable by version. Any source, policy, toolchain, outline,
  metadata, hinting, or shard change requires a new version and renewed hashes.
- A consumer vendors files from one tagged release, records that version and its
  manifest hash, and reruns downstream browser and packaging checks. Consumers
  never rebuild, patch, or remotely fetch the font at runtime.

## Non-goals

- This repository does not publish a font brand, CDN, npm runtime dependency,
  compatibility alias, or endorsement relationship with IBM.
- Additional weights or locale variants are not generated without a real
  consumer and a completed design/verification contract.
