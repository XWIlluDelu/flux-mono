#!/usr/bin/env python3
"""Build offline Unicode-sharded Flux Mono SC web artifacts."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FACES = (
    ("Regular", 400, ROOT / "artifacts/regular/FluxMonoSC-Regular.ttf"),
    ("Medium", 500, ROOT / "artifacts/medium/FluxMonoSC-Medium.ttf"),
)
WIDTH_POLICY = ROOT / "policies/regular-widths.tsv"
SHARD_POLICY = ROOT / "policies/web-shards.json"
OUTPUT = ROOT / "artifacts/web"
FAMILY = "Flux Mono SC"
VERSION = "1.000"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def widths() -> dict[int, int]:
    result = {}
    for raw in WIDTH_POLICY.read_text("ascii").splitlines():
        if not raw or raw.startswith("#") or raw.startswith("codepoint"):
            continue
        codepoint, cells, _ = raw.split("\t")
        result[int(codepoint, 16)] = int(cells)
    return result


def expand_ranges(tokens: list[str]) -> set[int]:
    result: set[int] = set()
    for token in tokens:
        start_text, separator, end_text = token.partition("-")
        start = int(start_text, 16)
        end = int(end_text, 16) if separator else start
        if end < start or end > 0x10FFFF:
            raise ValueError(f"invalid Unicode range: {token}")
        result.update(range(start, end + 1))
    return result


def compact_ranges(codepoints: set[int]) -> list[str]:
    ordered = sorted(codepoints)
    if not ordered:
        return []
    result = []
    start = previous = ordered[0]
    for codepoint in ordered[1:]:
        if codepoint == previous + 1:
            previous = codepoint
            continue
        result.append(f"{start:04X}" if start == previous else f"{start:04X}-{previous:04X}")
        start = previous = codepoint
    result.append(f"{start:04X}" if start == previous else f"{start:04X}-{previous:04X}")
    return result


def allocate_shards() -> list[tuple[str, set[int]]]:
    width = widths()
    font = TTFont(FACES[0][2], lazy=True)
    font_cmap = font.getBestCmap()
    assert font_cmap is not None and set(font_cmap) == set(width)
    font.close()
    core = {codepoint for codepoint, cells in width.items() if cells < 2}
    remaining = set(width) - core
    allocation: list[tuple[str, set[int]]] = [("core", core)]
    policy = json.loads(SHARD_POLICY.read_text("utf-8"))
    assert policy["schemaVersion"] == 1
    assert policy["source"]["package"] == "@ibm/plex-sans-sc"
    assert policy["source"]["version"] == "1.1.0"
    group_size = int(policy["delivery"]["orderedSourceBucketsPerOutput"])
    source_shards = policy["shards"]
    for offset in range(0, len(source_shards), group_size):
        entries = source_shards[offset : offset + group_size]
        selected: set[int] = set()
        for entry in entries:
            bucket = expand_ranges(entry["ranges"]) & remaining
            selected.update(bucket)
            remaining -= bucket
        if selected:
            allocation.append((f"cjk-{entries[0]['id']}-{entries[-1]['id']}", selected))
    if remaining:
        allocation.append(("wide-extra", remaining))
    union: set[int] = set()
    for _, codepoints in allocation:
        assert union.isdisjoint(codepoints)
        union.update(codepoints)
    assert union == set(width)
    return allocation


def subset_one(task: tuple[str, int, str, str, tuple[int, ...], str]) -> tuple[str, str, int]:
    style, weight, source_text, shard_id, codepoints, staging_text = task
    staging = Path(staging_text)
    font = TTFont(source_text, lazy=False, recalcTimestamp=False)
    options = subset.Options()
    options.flavor = "woff2"
    options.hinting = False
    if shard_id == "core":
        options.layout_features = ["*"]
    else:
        options.layout_features = []
        for tag in ("GDEF", "GPOS", "GSUB"):
            if tag in font:
                del font[tag]
    options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14, 16, 17]
    options.name_legacy = False
    options.name_languages = [0x0409]
    options.recalc_timestamp = False
    options.canonical_order = True
    options.glyph_names = False
    options.notdef_glyph = True
    options.notdef_outline = True
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=codepoints)
    subsetter.subset(font)
    requested = set(codepoints)
    for cmap_table in font["cmap"].tables:
        cmap_table.cmap = {
            codepoint: glyph_name
            for codepoint, glyph_name in cmap_table.cmap.items()
            if codepoint in requested
        }
    font.recalcTimestamp = False
    output = staging / f"FluxMonoSC-{style}-{shard_id}.woff2"
    font.save(output, reorderTables=True)
    font.close()
    return style, shard_id, output.stat().st_size


def render_css(faces: list[dict[str, object]]) -> str:
    blocks = [
        "/* Generated by tools/build_web.py; do not edit. */",
        "",
    ]
    for face in faces:
        for shard in face["shards"]:
            ranges = [f"U+{token}" for token in shard["ranges"]]
            wrapped = []
            line = ""
            for token in ranges:
                candidate = f"{line}, {token}" if line else token
                if len(candidate) > 100 and line:
                    wrapped.append(line)
                    line = token
                else:
                    line = candidate
            if line:
                wrapped.append(line)
            range_text = ",\n    ".join(wrapped)
            blocks.extend([
                "@font-face {",
                f'  font-family: "{FAMILY}";',
                "  font-style: normal;",
                f'  font-weight: {face["weight"]};',
                "  font-display: swap;",
                f'  src: url("./{shard["file"]}") format("woff2");',
                "  unicode-range:",
                f"    {range_text};",
                "}",
                "",
            ])
    return "\n".join(blocks)


def main() -> None:
    missing = [str(path) for _, _, path in FACES if not path.exists()]
    if missing:
        raise SystemExit(f"build static faces before Web artifacts: {', '.join(missing)}")
    allocation = allocate_shards()
    staging = Path(tempfile.mkdtemp(prefix="flux-web-", dir=OUTPUT.parent))
    try:
        tasks = [
            (style, weight, str(source), shard_id, tuple(sorted(codepoints)), str(staging))
            for style, weight, source in FACES
            for shard_id, codepoints in allocation
        ]
        workers = min(8, max(1, os.cpu_count() or 1))
        with ProcessPoolExecutor(max_workers=workers) as executor:
            list(executor.map(subset_one, tasks))
        faces = []
        for style, weight, source in FACES:
            shards = []
            for shard_id, codepoints in allocation:
                file_name = f"FluxMonoSC-{style}-{shard_id}.woff2"
                path = staging / file_name
                shards.append({
                    "id": shard_id,
                    "file": file_name,
                    "codepoints": len(codepoints),
                    "ranges": compact_ranges(codepoints),
                    "bytes": path.stat().st_size,
                    "sha256": sha256(path),
                })
            faces.append({
                "style": style,
                "weight": weight,
                "sourceFace": {
                    "path": str(source.relative_to(ROOT)),
                    "sha256": sha256(source),
                },
                "shards": shards,
            })
        css_path = staging / "flux-mono-sc.css"
        css_path.write_text(render_css(faces), "utf-8")
        manifest = {
            "schemaVersion": 1,
            "family": FAMILY,
            "styles": [{"style": style, "weight": weight} for style, weight, _ in FACES],
            "version": VERSION,
            "source": {
                str(WIDTH_POLICY.relative_to(ROOT)): sha256(WIDTH_POLICY),
                str(SHARD_POLICY.relative_to(ROOT)): sha256(SHARD_POLICY),
            },
            "partition": {
                "core": "all public zero- and one-cell mappings",
                "cjk": "public two-cell mappings assigned to the first matching official IBM Plex Sans SC 1.1.0 bucket, with four ordered source buckets per delivery shard",
                "fallback": "remaining public two-cell mappings in wide-extra",
            },
            "publicMappings": sum(len(codepoints) for _, codepoints in allocation),
            "files": {
                "css": {
                    "name": css_path.name,
                    "bytes": css_path.stat().st_size,
                    "sha256": sha256(css_path),
                },
                "faces": faces,
            },
        }
        manifest_path = staging / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", "utf-8")
        sums = []
        for path in sorted(staging.glob("*.woff2")):
            sums.append(f"{sha256(path)}  {path.name}")
        for path in (css_path, manifest_path):
            sums.append(f"{sha256(path)}  {path.name}")
        (staging / "SHA256SUMS").write_text("\n".join(sums) + "\n", "ascii")
        old = OUTPUT.with_name(f".{OUTPUT.name}.old")
        shutil.rmtree(old, ignore_errors=True)
        if OUTPUT.exists():
            OUTPUT.rename(old)
        staging.rename(OUTPUT)
        shutil.rmtree(old, ignore_errors=True)
        shard_count = sum(len(face["shards"]) for face in faces)
        print(f"{OUTPUT}: {shard_count} shards, {manifest['publicMappings']} mappings per face")
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)


if __name__ == "__main__":
    main()
