#!/usr/bin/env python3
"""Independently verify the published Flux Mono SC static-face contract."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from io import BytesIO
import json
from pathlib import Path

import freetype
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
WIDTH_POLICY = ROOT / "policies/regular-widths.tsv"
GEOMETRY_POLICY = ROOT / "policies/geometry.json"
BASELINE_POLICY = ROOT / "policies/regular-baseline.json"
SOURCE_REPAIRS = ROOT / "policies/source-repairs.json"
VERSION = "1.001"
FONT_REVISION = 1.001
COPYRIGHT = "Copyright IBM Corp. 2017, 2019. Modifications Copyright 2026 XWIlluDelu."
LICENSE_DESC = "This Font Software is licensed under the SIL Open Font License, Version 1.1."
LICENSE_URL = "https://openfontlicense.org/open-font-license-official-text/"
CELL = 600
DOUBLE_CELL = 1200
ONE_CELL_INK_MARGIN = 20
WIDE_SCALE = 1.02


@dataclass(frozen=True)
class FaceConfig:
    style: str
    weight: int
    mono_source: Path
    sans_source: Path

    @property
    def output(self) -> Path:
        return ROOT / "artifacts" / self.style.lower()

    @property
    def stem(self) -> str:
        return f"FluxMonoSC-{self.style}"

    @property
    def ttf(self) -> Path:
        return self.output / f"{self.stem}.ttf"

    @property
    def woff2(self) -> Path:
        return self.output / f"{self.stem}.woff2"


FACES = [
    FaceConfig(
        style,
        weight,
        ROOT / f"sources/ibm-plex-mono-2.5.0/IBMPlexMono-{style}.woff2",
        ROOT / f"sources/ibm-plex-sans-sc-1.1.0/IBMPlexSansSC-{style}.woff2",
    )
    for style, weight in (("Regular", 400), ("Medium", 500))
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def private_use(codepoint: int) -> bool:
    return (
        0xE000 <= codepoint <= 0xF8FF
        or 0xF0000 <= codepoint <= 0xFFFFD
        or 0x100000 <= codepoint <= 0x10FFFD
    )


def widths() -> dict[int, int]:
    result = {}
    for raw in WIDTH_POLICY.read_text("ascii").splitlines():
        if not raw or raw.startswith("#") or raw.startswith("codepoint"):
            continue
        fields = raw.split("\t")
        result[int(fields[0], 16)] = int(fields[1])
    assert len(result) == 29_835
    return result


def baseline_policy() -> dict[str, object]:
    policy = json.loads(BASELINE_POLICY.read_text("utf-8"))
    assert policy["schemaVersion"] == 1
    assert policy["family"]["primaryName"] == "Flux Mono SC"
    return policy


def geometry_policy() -> dict[str, object]:
    policy = json.loads(GEOMETRY_POLICY.read_text("utf-8"))
    assert policy["schemaVersion"] == 1
    assert policy["family"] == "Flux Mono SC"
    assert policy["scope"] == "Regular-and-Medium"
    assert policy["sourceUnitsPerEm"] == 1000
    return policy


def geometry_strategy(codepoint: int, policy: dict[str, object]) -> str:
    key = f"{codepoint:04X}"
    packed_roman = policy["packedRomanCodepoints"]
    assert isinstance(packed_roman, dict)
    if key in packed_roman:
        return f"packed-roman:{packed_roman[key]}"
    composed = policy["composedCodepoints"]
    assert isinstance(composed, dict)
    if key in composed:
        return f"compose:{composed[key]}"
    uniform = policy["uniformFitCodepoints"]
    assert isinstance(uniform, list)
    if key in uniform:
        return "fit-uniform"
    ranges = policy["uniformFitRanges"]
    assert isinstance(ranges, list)
    if any(int(entry["first"], 16) <= codepoint <= int(entry["last"], 16) for entry in ranges):
        return "fit-uniform"
    return "fit-x"


def source_repairs(config: FaceConfig, source: str) -> dict[int, str]:
    policy = json.loads(SOURCE_REPAIRS.read_text("utf-8"))
    assert policy == {
        "schemaVersion": 1,
        "repairs": [
            {
                "source": "ibm-plex-sans-sc-1.1.0",
                "style": "Medium",
                "codepoint": "9752",
                "glyph": "uni9752",
                "reason": "The upstream Medium font contains the weight-correct glyph but omits its Unicode cmap mapping; the other selected weight maps U+9752 to the same-named glyph.",
            }
        ],
    }
    return {
        int(entry["codepoint"], 16): entry["glyph"]
        for entry in policy["repairs"]
        if entry["style"] == config.style and entry["source"] == source
    }


def cmap(font: TTFont) -> dict[int, str]:
    result = font.getBestCmap()
    assert result is not None
    return dict(result)


def bounds(font: TTFont, glyph_name: str) -> tuple[float, float, float, float] | None:
    pen = BoundsPen(font.getGlyphSet())
    font.getGlyphSet()[glyph_name].draw(pen)
    return pen.bounds


def expected_glyph(
    source: TTFont,
    glyph_name: str,
    matrix: tuple[float, float, float, float, float, float] | None,
):
    recording = DecomposingRecordingPen(source.getGlyphSet())
    source.getGlyphSet()[glyph_name].draw(recording)
    target = TTGlyphPen(None)
    if matrix is None:
        recording.replay(target)
    else:
        transformed = TransformPen(target, matrix)
        recording.replay(transformed)
    return target.glyph()


def expected_composition(
    mono: TTFont,
    composition: str,
    policy: dict[str, object],
):
    compositions = policy["compositions"]
    assert isinstance(compositions, dict)
    pieces = compositions[composition]
    assert isinstance(pieces, list)
    mono_cmap = cmap(mono)
    mono_glyph_set = mono.getGlyphSet()
    target = TTGlyphPen(None)
    for piece in pieces:
        character = piece["character"]
        matrix = tuple(piece["transform"])
        assert isinstance(character, str) and len(character) == 1
        assert len(matrix) == 6
        recording = DecomposingRecordingPen(mono_glyph_set)
        mono_glyph_set[mono_cmap[ord(character)]].draw(recording)
        recording.replay(TransformPen(target, matrix))
    return target.glyph()


def expected_packed_roman(
    mono: TTFont,
    characters: str,
    policy: dict[str, object],
):
    packing = policy["packedRoman"]
    assert isinstance(packing, dict)
    margin = int(packing["inkMargin"])
    gap = int(packing["inkGap"])
    mono_cmap = cmap(mono)
    pieces = []
    for character in characters:
        source_name = mono_cmap[ord(character)]
        ink = bounds(mono, source_name)
        assert ink is not None
        pieces.append((source_name, ink[0], ink[2]))
    total_ink = sum(x_max - x_min for _, x_min, x_max in pieces) + gap * (len(pieces) - 1)
    scale = min(1.0, (CELL - 2 * margin) / total_ink)
    cursor = (CELL - total_ink * scale) / 2
    mono_glyph_set = mono.getGlyphSet()
    target = TTGlyphPen(None)
    for source_name, x_min, x_max in pieces:
        recording = DecomposingRecordingPen(mono_glyph_set)
        mono_glyph_set[source_name].draw(recording)
        recording.replay(
            TransformPen(target, (scale, 0, 0, 1, cursor - x_min * scale, 0))
        )
        cursor += ((x_max - x_min) + gap) * scale
    return target.glyph()


def glyph_signature(glyph, glyf) -> tuple[object, ...]:
    if glyph.numberOfContours == 0:
        return (0,)
    coordinates, end_points, flags = glyph.getCoordinates(glyf)
    return (
        glyph.numberOfContours,
        tuple((round(point[0], 6), round(point[1], 6)) for point in coordinates),
        tuple(end_points),
        tuple(flags),
    )


def matrix_for(
    source: TTFont,
    glyph_name: str,
    cells: int,
    owner: str,
    strategy: str,
):
    old_advance = source["hmtx"][glyph_name][0]
    ink = bounds(source, glyph_name)
    if ink is None:
        return None
    x_min, _, x_max, _ = ink
    ink_width = x_max - x_min
    if cells == 2:
        scale = WIDE_SCALE if owner == "sans" else 1.0
        return (scale, 0, 0, 1, (DOUBLE_CELL - old_advance * scale) / 2, 0)
    usable = CELL - 2 * ONE_CELL_INK_MARGIN
    scale = min(1.0, usable / ink_width) if ink_width else 1.0
    if cells == 1:
        offset = (CELL - ink_width * scale) / 2 - x_min * scale
        if strategy == "fit-uniform":
            _, y_min, _, y_max = ink
            y_center = (y_min + y_max) / 2
            return (scale, 0, 0, scale, offset, y_center * (1 - scale))
    else:
        offset = -CELL + (CELL - ink_width * scale) / 2 - x_min * scale
    return (scale, 0, 0, 1, offset, 0)


def verify_manifest(config: FaceConfig) -> None:
    baseline = baseline_policy()
    report_path = config.output / "build-report.json"
    report = json.loads(report_path.read_text("utf-8"))
    assert report["family"] == "Flux Mono SC"
    assert report["style"] == config.style
    assert report["weight"] == config.weight
    assert report["version"] == VERSION
    assert report["verticalMetrics"] == baseline["verticalMetrics"]
    assert report["publicMappings"] == 29_835
    assert report["excludedPrivateUseMappings"] == 106
    assert report["inputs"][str(BASELINE_POLICY.relative_to(ROOT))] == sha256(BASELINE_POLICY)
    assert report["inputs"][str(SOURCE_REPAIRS.relative_to(ROOT))] == sha256(SOURCE_REPAIRS)
    for name, properties in report["outputs"].items():
        path = config.output / name
        assert path.stat().st_size == properties["bytes"]
        assert sha256(path) == properties["sha256"]
    expected_sums = {}
    for raw in (config.output / "SHA256SUMS").read_text("ascii").splitlines():
        digest, name = raw.split("  ", 1)
        expected_sums[name] = digest
    assert expected_sums == {
        config.ttf.name: sha256(config.ttf),
        config.woff2.name: sha256(config.woff2),
        report_path.name: sha256(report_path),
    }


def verify_face(path: Path, config: FaceConfig) -> Counter[str]:
    policy = widths()
    baseline = baseline_policy()
    vertical = baseline["verticalMetrics"]
    assert isinstance(vertical, dict)
    geometry = geometry_policy()
    mono = TTFont(config.mono_source, lazy=False)
    sans = TTFont(config.sans_source, lazy=False)
    font = TTFont(path, checkChecksums=2, lazy=False)
    assert font.flavor == {".ttf": None, ".woff2": "woff2"}[path.suffix], (path.name, font.flavor)
    assert font.sfntVersion == "\x00\x01\x00\x00", (path.name, font.sfntVersion)
    assert font["head"].unitsPerEm == 1000
    assert abs(font["head"].fontRevision - FONT_REVISION) < 1e-4
    assert cmap(font).keys() == policy.keys()
    assert not any(private_use(cp) for cp in cmap(font))
    assert len(font.getGlyphOrder()) == 29_775
    assert all(not font["glyf"][name].isComposite() for name in font.getGlyphOrder())
    assert not ({"fpgm", "prep", "cvt ", "gasp"} & set(font.keys()))

    names = {name_id: font["name"].getDebugName(name_id) for name_id in (0, 1, 2, 3, 4, 5, 6, 13, 14, 16, 17)}
    assert names == {
        0: COPYRIGHT,
        1: "Flux Mono SC",
        2: config.style,
        3: f"XWIlluDelu:Flux Mono SC {config.style}:{VERSION}",
        4: f"Flux Mono SC {config.style}",
        5: f"Version {VERSION}",
        6: config.stem,
        13: LICENSE_DESC,
        14: LICENSE_URL,
        16: "Flux Mono SC",
        17: config.style,
    }
    for name_id in (1, 2, 3, 4, 5, 6, 16, 17):
        assert "IBM" not in (names[name_id] or "") and "Plex" not in (names[name_id] or "")
    assert font["post"].isFixedPitch == 1
    assert font["OS/2"].usWeightClass == config.weight
    assert font["OS/2"].xAvgCharWidth == CELL
    assert font["OS/2"].panose.bProportion == 9
    assert font["hhea"].advanceWidthMax == DOUBLE_CELL

    hhea = font["hhea"]
    os2 = font["OS/2"]
    assert (hhea.ascent, hhea.descent, hhea.lineGap) == (
        int(vertical["hheaAscent"]),
        int(vertical["hheaDescent"]),
        int(vertical["hheaLineGap"]),
    )
    assert (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap) == (
        int(vertical["typoAscender"]),
        int(vertical["typoDescender"]),
        int(vertical["typoLineGap"]),
    )
    assert bool(os2.fsSelection & (1 << 7)) is bool(vertical["useTypoMetrics"])
    assert os2.usWinAscent == int(vertical["winAscent"])
    assert os2.usWinDescent == int(vertical["winDescent"])
    assert os2.sxHeight == int(vertical["xHeight"])
    assert os2.sCapHeight == int(vertical["capHeight"])
    assert os2.usWinAscent >= font["head"].yMax, (os2.usWinAscent, font["head"].yMax)
    assert os2.usWinDescent >= -font["head"].yMin, (os2.usWinDescent, font["head"].yMin)
    hhea_pitch = hhea.ascent - hhea.descent + hhea.lineGap
    typo_pitch = os2.sTypoAscender - os2.sTypoDescender + os2.sTypoLineGap
    assert hhea_pitch == typo_pitch == 1300
    vline_bounds = bounds(font, cmap(font)[0x2502])
    assert vline_bounds is not None and round(vline_bounds[3] - vline_bounds[1]) == hhea_pitch

    output_cmap = cmap(font)
    mono_cmap = cmap(mono)
    sans_cmap = cmap(sans)
    repairs = source_repairs(config, "ibm-plex-sans-sc-1.1.0")
    assert not (set(repairs) & set(sans_cmap))
    assert set(repairs.values()) <= set(sans.getGlyphOrder())
    sans_cmap.update(repairs)
    by_output_glyph: dict[str, list[int]] = defaultdict(list)
    for cp, glyph_name in output_cmap.items():
        by_output_glyph[glyph_name].append(cp)
        expected_advance = policy[cp] * CELL
        assert font["hmtx"][glyph_name][0] == expected_advance, (hex(cp), glyph_name)

    stats: Counter[str] = Counter()
    for output_name, codepoints in by_output_glyph.items():
        classes = {policy[cp] for cp in codepoints}
        owners = {"mono" if cp in mono_cmap else "sans" for cp in codepoints}
        assert len(classes) == 1, (output_name, codepoints)
        assert len(owners) == 1, (output_name, codepoints)
        cells = next(iter(classes))
        owner = next(iter(owners))
        source = mono if owner == "mono" else sans
        source_cmap = mono_cmap if owner == "mono" else sans_cmap
        source_names = {source_cmap[cp] for cp in codepoints}
        assert len(source_names) == 1, (output_name, codepoints, source_names)
        source_name = next(iter(source_names))
        old_advance = source["hmtx"][source_name][0]
        strategies = {
            geometry_strategy(cp, geometry) if owner == "sans" and cells == 1 else "default"
            for cp in codepoints
        }
        assert len(strategies) == 1, (output_name, codepoints, strategies)
        strategy = next(iter(strategies))

        should_transform = (
            owner == "sans"
            or cells == 2
            or (cells == 0 and old_advance != 0)
            or (cells == 1 and old_advance != CELL)
        )
        if strategy.startswith("packed-roman:"):
            assert len(codepoints) == 1
            expected = expected_packed_roman(mono, strategy.split(":", 1)[1], geometry)
        elif strategy.startswith("compose:"):
            assert len(codepoints) == 1
            expected = expected_composition(mono, strategy.split(":", 1)[1], geometry)
        else:
            matrix = (
                matrix_for(source, source_name, cells, owner, strategy)
                if should_transform
                else None
            )
            expected = expected_glyph(source, source_name, matrix)
        assert glyph_signature(font["glyf"][output_name], font["glyf"]) == glyph_signature(expected, {}), (
            output_name,
            [hex(cp) for cp in codepoints[:4]],
            owner,
            cells,
        )

        ink = bounds(font, output_name)
        if ink is not None:
            x_min, _, x_max, _ = ink
            if cells == 0 and should_transform:
                assert -CELL <= x_min <= x_max <= 0, (output_name, ink)
            elif cells == 1 and owner == "sans":
                assert 0 <= x_min <= x_max <= CELL, (output_name, ink)
            elif cells == 2:
                assert 0 <= x_min <= x_max <= DOUBLE_CELL, (output_name, ink)
        stats[f"{cells}-cell-mappings"] += len(codepoints)
        stats[f"{owner}-owned-glyphs"] += 1

    assert stats == Counter({
        "2-cell-mappings": 28_604,
        "sans-owned-glyphs": 28_589,
        "1-cell-mappings": 1_199,
        "mono-owned-glyphs": 1_047,
        "0-cell-mappings": 32,
    })
    assert set(advance for advance, _ in font["hmtx"].metrics.values()) == {0, CELL, DOUBLE_CELL}
    font.close()
    mono.close()
    sans.close()
    return stats


def shape(path: Path, text: str, *, language: str = "en") -> tuple[list[str], list[int]]:
    ttfont = TTFont(path, lazy=False)
    order = ttfont.getGlyphOrder()
    stream = BytesIO()
    ttfont.flavor = None
    ttfont.save(stream, reorderTables=False)
    face = hb.Face(stream.getvalue())
    font = hb.Font(face)
    font.scale = (1000, 1000)
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    buffer.language = language
    hb.shape(font, buffer)
    names = [order[info.codepoint] for info in buffer.glyph_infos]
    advances = [position.x_advance for position in buffer.glyph_positions]
    ttfont.close()
    return names, advances


def verify_shaping(config: FaceConfig) -> None:
    policy = widths()
    cases = [
        ("function(x) => x + 1", "en"),
        ("表格列一│column", "zh-Hans"),
        ("你好世界中文", "zh-Hans"),
        ("你好世界中文", "zh-Hant"),
        ("你好世界中文", "ja"),
        ("你好世界中文", "ko"),
        ("┌────────┐", "en"),
        ("ＡＢＣ１２", "zh-Hans"),
        ("a\u0301x", "en"),
    ]
    for text, language in cases:
        _, advances = shape(config.ttf, text, language=language)
        assert all(value in {0, CELL, DOUBLE_CELL} for value in advances), (text, advances)
        expected = sum(policy[ord(char)] * CELL for char in text)
        assert sum(advances) == expected, (text, advances, expected)

    mono_cases = ["function(x) => x + 1", "Привет", "←→×÷", "┌──┐", "a\u0301x"]
    for text in mono_cases:
        source_names, source_advances = shape(config.mono_source, text)
        output_names, output_advances = shape(config.ttf, text)
        # Merge may rename a retained Mono glyph when Sans used the same glyph
        # name for a different outline. Exact cmap-source geometry is verified
        # above; here we witness that default shaping keeps the same run shape.
        assert len(output_names) == len(source_names), (text, source_names, output_names)
        assert output_advances == source_advances, (text, source_advances, output_advances)


def verify_freetype(config: FaceConfig) -> None:
    face = freetype.Face(str(config.ttf))
    for size in (12, 14, 16, 20):
        face.set_char_size(size * 64)
        advances = {}
        for char in "A中┼Ａ":
            face.load_char(char, freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_NO_BITMAP)
            advances[char] = face.glyph.advance.x
        assert advances["A"] == advances["┼"]
        assert advances["中"] == advances["Ａ"], (size, advances)
        assert abs(advances["中"] - 2 * advances["A"]) <= 1, (size, advances)


def main() -> None:
    for config in FACES:
        verify_manifest(config)
        ttf_stats = verify_face(config.ttf, config)
        woff2_stats = verify_face(config.woff2, config)
        assert ttf_stats == woff2_stats
        verify_shaping(config)
        verify_freetype(config)
    print(
        "Flux Mono SC Regular/Medium verified: exact 29,835-map union-minus-PUA; "
        "whole-font 0/600/1200 metrics; source-derived outlines; names; "
        "explicit one-cell geometry; HarfBuzz multi-language shaping; "
        "FreeType 1:2 grid; TTF/WOFF2 parity"
    )


if __name__ == "__main__":
    main()
