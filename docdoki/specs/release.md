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

- The release contains Regular 400 and Medium 500 desktop TTF and complete
  WOFF2 files, 112 disjoint Unicode-range Web WOFF2 shards, CSS, SHA-256 sums,
  source/build/Web manifests, serialized policies, OFL text, notice, FONTLOG,
  and the single root `README.md` (written to work verbatim in both checkouts
  and unzipped packages without duplicating large source or repository docs).
- Internal names, filenames, CSS family, metadata, and PostScript names use Flux
  Mono SC identities and never the Reserved Font Name `Plex`.
- IBM copyright and the `Plex` Reserved Font Name declaration remain visible in
  both files and release documentation; all static faces and all 112 Web WOFF2
  shards preserve `name` IDs 0, 13, and 14; the modification copyright
  identifies XWIlluDelu without declaring a new Reserved Font Name.
- The 56 Web shards per weight remain intentionally disjoint (`core` owns
  combining marks; `cjk-*` and `wide-extra` own two-cell mappings); release
  documentation directs consumers needing CJK-base + combining-mark clusters in
  browsers to the complete single-file WOFF2.
- Phase-one prototypes use an internal-only family name and cannot be mistaken
  for the checked artifacts under `artifacts/`.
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
