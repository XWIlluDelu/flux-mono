# Flux Mono SC

Simplified Chinese monospace font for code, terminals, and aligned tables
(**v1.0.1**, OpenType font version `1.001`). **IBM Plex Mono** owns every
public character it covers (including all 393 shared code points); **IBM Plex
Sans SC** supplies the rest, with selected compatibility signs (`ḿ`, `℃`, `℅`,
`℉`, `℡`) and Roman numerals (`Ⅰ`–`Ⅻ`, `ⅰ`–`ⅹ`) built from Mono shapes.

- **Grid:** Exact `0` / `600` / `1200` advances at 1000 UPM (marks / Latin &
  symbols / CJK & fullwidth) for true 1:2 column alignment.
- **Line height:** Explicit `hhea` and `OS/2` Typo `1000` / `-300` / `0`
  (`1300`-unit baseline step with `USE_TYPO_METRICS`), joining vertical box
  drawing cleanly while `OS/2` `usWinAscent` / `usWinDescent` (`1140` / `350`)
  keep clipping bounds above tall accents and CJK.
- **Faces:** Static TrueType-outline **Regular (400)** and **Medium (500)**,
  29,835 public Unicode mappings each (106 upstream private-use aliases
  omitted).

## Download & install

Download release [v1.0.1](https://github.com/XWIlluDelu/flux-mono/releases/tag/v1.0.1):
[`FluxMonoSC-1.0.1.zip`](https://github.com/XWIlluDelu/flux-mono/releases/download/v1.0.1/FluxMonoSC-1.0.1.zip)
and [`SHA256SUMS`](https://github.com/XWIlluDelu/flux-mono/releases/download/v1.0.1/SHA256SUMS).
Paths below are inside the unzipped `FluxMonoSC-1.0.1/` package (also indexed
in its `manifest.json`); in a repository checkout, font files live under
`artifacts/`.

- **Desktop (TTF):** install `regular/FluxMonoSC-Regular.ttf` and optionally
  `medium/FluxMonoSC-Medium.ttf`:
  - **Linux (tested):** copy the `.ttf` weights you want to
    `~/.local/share/fonts/` (create the directory if needed), then run
    `fc-cache -f` if necessary.
  - **macOS:** open each `.ttf` weight you want in **Font Book** and install it
    (or drag the `.ttf` files into Font Book).
  - **Windows:** after extracting the release ZIP, right-click each `.ttf`
    weight you want and choose **Install**.
  - *Verification scope:* on Linux, v1.0.1 is verified structurally (OpenType
    tables, container headers, widths, and glyph ownership) and with HarfBuzz
    and FreeType (outlines and metrics are unchanged from v1.0.0's Chromium
    check); macOS and Windows native rendering has not been tested in this
    repository. The recorded Ghostty 1.3.1 (`fontconfig_freetype`) font
    selection result is historical evidence from August 2026, not a new test of
    v1.0.1.
- **Web (full WOFF2 — use when CJK + combining marks need one face):** serve
  `regular/FluxMonoSC-Regular.woff2` and `medium/FluxMonoSC-Medium.woff2`.
- **Web (offline sharded CSS):** keep `web/flux-mono-sc.css` together with all
  112 `web/FluxMonoSC-*.woff2` shards. Shards are intentionally disjoint
  (`core` holds zero- and one-cell code points including combining marks;
  `cjk-*` and `wide-extra` hold two-cell code points), so a CJK/fullwidth base
  plus a combining mark (such as `中` + `U+0301`) may fall back to a system font
  in browsers. Use the full WOFF2 when CJK + combining-mark clusters must stay
  in a single Flux Mono SC face.

## Sources & build

Pinned OFL inputs (verified by SHA-256 in [`sources/manifest.json`](sources/manifest.json),
no npm scripts executed):

- `@ibm/plex-mono@2.5.0` — 1,047 public mappings (all overlaps Mono-owned);
- `@ibm/plex-sans-sc@1.1.0` — 28,788 remaining public mappings (`U+9752`
  repaired in Medium from its existing `uni9752` glyph).

To rebuild and audit locally from a
[repository checkout](https://github.com/XWIlluDelu/flux-mono):

```sh
uv sync --frozen && make build && make verify && make release
```

`make verify` runs the independent source, width-policy, ownership, static-face
(cmap, outlines, metrics, HarfBuzz, FreeType), and Web-shard checks; design
specs are indexed in
[`docdoki/spec_abstract.md`](https://github.com/XWIlluDelu/flux-mono/blob/v1.0.1/docdoki/spec_abstract.md).

## License

Distributed as Font Software under the [SIL Open Font License 1.1](LICENSE.txt).
IBM's copyright and Reserved Font Name `Plex` declaration are retained; primary
font names (`Flux Mono SC`, `FluxMonoSC-*`) do not use `Plex`, and no
additional Reserved Font Name is declared. All static faces and Web shards
preserve copyright and license metadata (`name` IDs 0, 13, 14). Keep
[`LICENSE.txt`](LICENSE.txt) and [`NOTICE.md`](NOTICE.md) with redistributed
copies; see [`FONTLOG.txt`](FONTLOG.txt) for change history. Not affiliated
with, sponsored by, or endorsed by IBM.
