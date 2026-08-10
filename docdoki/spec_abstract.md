# Spec abstract

## Design map

| Area | Spec | Design | Attention |
|---|---|---|---|
| Source boundary | [[source-provenance]] | Two exact IBM OFL inputs are locally vendored and hash-checked without executing package scripts. | Medium and Bold inputs are intentionally absent until Regular is accepted. |
| Regular face | [[regular-design]] | Mono owns overlap; Sans SC supplies missing coverage on a 600/1200 grid, with a restrained ordinary-CJK baseline and explicit exception policies. | One-cell symbol categories and PUA ownership still need settlement. |
| Verification | [[verification]] | Independent whole-repertoire structural, shaping, rasterizer, browser, and terminal witnesses gate every release. | The phase-one verifier proves structure, not production layout or hinting. |
| Delivery | [[release]] | The repository releases desktop and Web artifacts; consumers pin a tag, manifest, and hashes. | No Flux Mono SC release exists yet. |

## Cross-spec direction

Regular establishes the font's semantic model before additional weights or
packaging multiply it. The source and policy files are the only shared inputs;
build success never substitutes for independent verification. Release packaging
starts only after the complete Regular layout and geometry contracts hold.
