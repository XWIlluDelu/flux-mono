#!/usr/bin/env python3
"""Independently verify Flux Mono SC's checked-in web delivery."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FACES = {
    "Regular": (400, ROOT / "artifacts/regular/FluxMonoSC-Regular.ttf"),
    "Medium": (500, ROOT / "artifacts/medium/FluxMonoSC-Medium.ttf"),
}
WIDTH_POLICY = ROOT / "policies/regular-widths.tsv"
BASELINE_POLICY = ROOT / "policies/regular-baseline.json"
OUTPUT = ROOT / "artifacts/web"
MANIFEST = OUTPUT / "manifest.json"
CSS = OUTPUT / "flux-mono-sc.css"
VERSION = "1.001"
COPYRIGHT = "Copyright IBM Corp. 2017, 2019. Modifications Copyright 2026 XWIlluDelu."
LICENSE_DESC = "This Font Software is licensed under the SIL Open Font License, Version 1.1."
LICENSE_URL = "https://openfontlicense.org/open-font-license-official-text/"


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


def outline_signature(font: TTFont, glyph_name: str):
    pen = DecomposingRecordingPen(font.getGlyphSet())
    font.getGlyphSet()[glyph_name].draw(pen)
    normalized = []
    for operator, operands in pen.value:
        points = []
        for operand in operands:
            if isinstance(operand, tuple):
                points.append(tuple(round(value, 6) for value in operand))
            else:
                points.append(operand)
        normalized.append((operator, tuple(points)))
    return tuple(normalized)


def css_partition() -> dict[str, tuple[int, list[str]]]:
    result = {}
    for block in re.findall(r"@font-face \{(.*?)\n\}", CSS.read_text("utf-8"), re.DOTALL):
        file_match = re.search(r'url\("\./([^"/]+\.woff2)"\)', block)
        ranges_match = re.search(r"unicode-range:\s*(.*?);", block, re.DOTALL)
        assert file_match is not None and ranges_match is not None
        weight_match = re.search(r"font-weight:\s*(\d+);", block)
        assert 'font-family: "Flux Mono SC";' in block
        assert weight_match is not None
        result[file_match.group(1)] = (int(weight_match.group(1)), [
            token.strip().removeprefix("U+")
            for token in ranges_match.group(1).replace("\n", " ").split(",")
            if token.strip()
        ])
    return result


def main() -> None:
    policy = widths()
    baseline = json.loads(BASELINE_POLICY.read_text("utf-8"))
    vertical = baseline["verticalMetrics"]
    manifest = json.loads(MANIFEST.read_text("utf-8"))
    assert manifest["schemaVersion"] == 1
    assert manifest["family"] == "Flux Mono SC"
    assert manifest["styles"] == [
        {"style": "Regular", "weight": 400},
        {"style": "Medium", "weight": 500},
    ]
    assert manifest["version"] == VERSION
    assert manifest["publicMappings"] == len(policy) == 29_835
    assert manifest["files"]["css"] == {
        "name": CSS.name,
        "bytes": CSS.stat().st_size,
        "sha256": sha256(CSS),
    }
    declared_sums = {}
    for raw in (OUTPUT / "SHA256SUMS").read_text("ascii").splitlines():
        digest, name = raw.split("  ", 1)
        declared_sums[name] = digest
    actual_sum_names = {path.name for path in OUTPUT.glob("*.woff2")} | {CSS.name, MANIFEST.name}
    assert set(declared_sums) == actual_sum_names
    for name, digest in declared_sums.items():
        assert sha256(OUTPUT / name) == digest

    css = css_partition()
    faces = manifest["files"]["faces"]
    assert len(faces) == len(FACES) == 2
    assert len(css) == 112
    total_bytes = 0
    for face in faces:
        style = face["style"]
        assert style in FACES
        weight, full_path = FACES[style]
        assert face["weight"] == weight
        assert face["sourceFace"] == {
            "path": str(full_path.relative_to(ROOT)),
            "sha256": sha256(full_path),
        }
        full = TTFont(full_path, lazy=False)
        full_cmap = full.getBestCmap()
        assert full_cmap is not None and set(full_cmap) == set(policy)
        shards = face["shards"]
        assert len(shards) == 56
        union: set[int] = set()
        for entry in shards:
            path = OUTPUT / entry["file"]
            assert path.stat().st_size == entry["bytes"]
            assert sha256(path) == entry["sha256"]
            shard = TTFont(path, checkChecksums=2, lazy=False)
            assert shard.flavor == "woff2", (path.name, shard.flavor)
            assert shard.sfntVersion == "\x00\x01\x00\x00", (path.name, shard.sfntVersion)
            shard_cmap = shard.getBestCmap()
            assert shard_cmap is not None
            codepoints = set(shard_cmap)
            assert len(codepoints) == entry["codepoints"]
            assert compact_ranges(codepoints) == entry["ranges"]
            assert css[path.name] == (weight, entry["ranges"])
            assert union.isdisjoint(codepoints)
            union.update(codepoints)
            shard_names = {
                name_id: shard["name"].getDebugName(name_id)
                for name_id in (0, 1, 2, 3, 4, 5, 6, 13, 14, 16, 17)
            }
            assert shard_names == {
                0: COPYRIGHT,
                1: "Flux Mono SC",
                2: style,
                3: f"XWIlluDelu:Flux Mono SC {style}:{VERSION}",
                4: f"Flux Mono SC {style}",
                5: f"Version {VERSION}",
                6: f"FluxMonoSC-{style}",
                13: LICENSE_DESC,
                14: LICENSE_URL,
                16: "Flux Mono SC",
                17: style,
            }, (path.name, shard_names)
            for name_id in (1, 2, 3, 4, 5, 6, 16, 17):
                assert "IBM" not in (shard_names[name_id] or "") and "Plex" not in (shard_names[name_id] or "")
            assert (shard["hhea"].ascent, shard["hhea"].descent, shard["hhea"].lineGap) == (
                int(vertical["hheaAscent"]),
                int(vertical["hheaDescent"]),
                int(vertical["hheaLineGap"]),
            ), path.name
            assert (shard["OS/2"].sTypoAscender, shard["OS/2"].sTypoDescender, shard["OS/2"].sTypoLineGap) == (
                int(vertical["typoAscender"]),
                int(vertical["typoDescender"]),
                int(vertical["typoLineGap"]),
            ), path.name
            assert bool(shard["OS/2"].fsSelection & (1 << 7)) is bool(vertical["useTypoMetrics"]), path.name
            assert shard["OS/2"].usWinAscent == int(vertical["winAscent"]), path.name
            assert shard["OS/2"].usWinDescent == int(vertical["winDescent"]), path.name
            assert shard["OS/2"].sxHeight == int(vertical["xHeight"]), path.name
            assert shard["OS/2"].sCapHeight == int(vertical["capHeight"]), path.name
            for codepoint, glyph_name in shard_cmap.items():
                full_name = full_cmap[codepoint]
                assert shard["hmtx"][glyph_name][0] == policy[codepoint] * 600
                assert outline_signature(shard, glyph_name) == outline_signature(full, full_name), (style, hex(codepoint))
            total_bytes += path.stat().st_size
            shard.close()
        assert union == set(full_cmap)
        core = next(entry for entry in shards if entry["id"] == "core")
        assert core["codepoints"] == sum(cells < 2 for cells in policy.values()) == 1_231
        extra = next(entry for entry in shards if entry["id"] == "wide-extra")
        assert extra["ranges"] == ["274C"]
        full.close()
    print(
        f"Flux Mono SC web delivery verified: 112 disjoint per-face shards; "
        f"29,835-map parity per face; exact outlines/advances; CSS parity; {total_bytes} WOFF2 bytes"
    )


if __name__ == "__main__":
    main()
