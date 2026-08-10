# Spec abstract

## Design map

| Area | Spec | Design | Attention |
|---|---|---|---|
| Source boundary | [[source-provenance]] | Exact Regular/Medium IBM OFL inputs are locally vendored and hash-checked without executing package scripts. | Sans SC Medium contains but fails to map U+9752; [[regular-design]] owns the one explicit cmap repair. |
| Static faces | [[regular-design]] | Mono owns overlap; Sans SC supplies missing coverage on a 600/1200 grid, with one shared Regular/Medium geometry policy and explicit symbol strategies. | Bold and other styles remain absent until a real consumer requires them. |
| Verification | [[verification]] | Independent whole-repertoire structural, shaping, rasterizer, Web-partition, and Chromium witnesses gate every release. | Browser evidence covers both real 400 and 500 faces with synthesis disabled. |
| Delivery | [[release]] | Versioned desktop/full-Web faces plus disjoint Unicode-range Web shards are reproducible; consumers pin a tag, manifest, and hashes. | Runtime CDN and downstream rebuilding are forbidden. |

## Cross-spec direction

Regular establishes the font's semantic model; Medium reuses the same mapping,
ownership, and geometry policies against its weight-correct source outlines. The
source and policy files are the only shared inputs; build success never
substitutes for independent verification. Additional weights require a real
consumer and renewed visual evidence.
