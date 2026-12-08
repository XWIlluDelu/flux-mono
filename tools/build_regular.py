#!/usr/bin/env python3
"""Build deterministic Flux Mono SC static desktop/full-web faces."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json
import logging
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from fontTools import subset
from fontTools.merge import Merger
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
WIDTH_POLICY = ROOT / "policies/regular-widths.tsv"
GEOMETRY_POLICY = ROOT / "policies/geometry.json"
BASELINE_POLICY = ROOT / "policies/regular-baseline.json"
SOURCE_REPAIRS = ROOT / "policies/source-repairs.json"
FAMILY = "Flux Mono SC"
VERSION = "1.001"
FONT_REVISION = 1.001
CELL = 600
DOUBLE_CELL = 1200
ONE_CELL_INK_MARGIN = 20
WIDE_SCALE = 1.02
logging.getLogger("fontTools.merge").setLevel(logging.ERROR)
logging.getLogger("fontTools.ttLib.tables._c_m_a_p").setLevel(logging.ERROR)
DROP_TABLES = {
    "BASE", "DSIG", "LTSH", "VDMX", "VORG", "cvar", "cvt ", "fpgm",
    "fvar", "gasp", "gvar", "hdmx", "meta", "prep", "vhea", "vmtx",
}
SANS_LAYOUT_TABLES = {"GDEF", "GPOS", "GSUB"}


@dataclass(frozen=True)
class WidthEntry:
    codepoint: int
    cells: int
    source: str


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


FACES = {
    style: FaceConfig(
        style,
        weight,
        ROOT / f"sources/ibm-plex-mono-2.5.0/IBMPlexMono-{style}.woff2",
        ROOT / f"sources/ibm-plex-sans-sc-1.1.0/IBMPlexSansSC-{style}.woff2",
    )
    for style, weight in (("Regular", 400), ("Medium", 500))
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def private_use(codepoint: int) -> bool:
    return (
        0xE000 <= codepoint <= 0xF8FF
        or 0xF0000 <= codepoint <= 0xFFFFD
        or 0x100000 <= codepoint <= 0x10FFFD
    )


def load_baseline_policy() -> dict[str, object]:
    policy = json.loads(BASELINE_POLICY.read_text("utf-8"))
    assert policy["schemaVersion"] == 1
    assert policy["family"]["primaryName"] == FAMILY
    return policy


def load_geometry_policy() -> dict[str, object]:
    policy = json.loads(GEOMETRY_POLICY.read_text("utf-8"))
    assert policy["schemaVersion"] == 1
    assert policy["family"] == FAMILY
    assert policy["scope"] == "Regular-and-Medium"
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


def load_width_policy() -> dict[int, WidthEntry]:
    result: dict[int, WidthEntry] = {}
    for raw in WIDTH_POLICY.read_text("ascii").splitlines():
        if not raw or raw.startswith("#") or raw.startswith("codepoint"):
            continue
        fields = raw.split("\t")
        entry = WidthEntry(int(fields[0], 16), int(fields[1]), fields[2])
        assert entry.cells in {0, 1, 2}
        result[entry.codepoint] = entry
    assert len(result) == 29_835
    return result


def unicode_cmap(font: TTFont) -> dict[int, str]:
    cmap = font.getBestCmap()
    assert cmap is not None
    return dict(cmap)


def source_repairs(config: FaceConfig, source: str) -> dict[int, str]:
    policy = json.loads(SOURCE_REPAIRS.read_text("utf-8"))
    assert policy["schemaVersion"] == 1
    result = {}
    for entry in policy["repairs"]:
        if entry["style"] == config.style and entry["source"] == source:
            result[int(entry["codepoint"], 16)] = entry["glyph"]
    return result


def apply_cmap_repairs(font: TTFont, repairs: dict[int, str]) -> None:
    glyphs = set(font.getGlyphOrder())
    best = unicode_cmap(font)
    for codepoint, glyph_name in repairs.items():
        assert codepoint not in best
        assert glyph_name in glyphs
        installed = False
        for cmap_table in font["cmap"].tables:
            if cmap_table.isUnicode() and cmap_table.format in {4, 12}:
                cmap_table.cmap[codepoint] = glyph_name
                installed = True
        assert installed


def remove_private_mappings(font: TTFont) -> int:
    removed: set[int] = set()
    for table in font["cmap"].tables:
        if not table.isUnicode() or table.format == 14:
            continue
        for codepoint in list(table.cmap):
            if private_use(codepoint):
                del table.cmap[codepoint]
                removed.add(codepoint)
    return len(removed)


def decompose_composites(font: TTFont) -> int:
    glyf = font["glyf"]
    composite_names = [name for name in font.getGlyphOrder() if glyf[name].isComposite()]
    glyph_set = font.getGlyphSet()
    replacements = {}
    for name in composite_names:
        recording = DecomposingRecordingPen(glyph_set)
        glyph_set[name].draw(recording)
        target = TTGlyphPen(None)
        recording.replay(target)
        replacements[name] = target.glyph()
    for name, glyph in replacements.items():
        glyf[name] = glyph
    return len(replacements)


def subset_font(font: TTFont, unicodes: set[int], *, retain_layout: bool) -> None:
    options = subset.Options()
    options.layout_features = ["*"] if retain_layout else []
    options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14, 16, 17]
    options.name_legacy = True
    options.name_languages = [0x409]
    options.notdef_glyph = True
    options.notdef_outline = True
    options.recommended_glyphs = True
    options.recalc_average_width = False
    options.recalc_bounds = True
    options.recalc_timestamp = False
    options.canonical_order = True
    worker = subset.Subsetter(options=options)
    worker.populate(unicodes=unicodes)
    worker.subset(font)


def sanitize_source(
    source: Path,
    target: Path,
    *,
    sans: bool,
    repairs: dict[int, str] | None = None,
) -> tuple[int, int]:
    font = TTFont(source, recalcTimestamp=False, lazy=False)
    assert font["head"].unitsPerEm == 1000
    if repairs:
        apply_cmap_repairs(font, repairs)
    for glyph in font["glyf"].glyphs.values():
        glyph.removeHinting()
    for tag in DROP_TABLES | (SANS_LAYOUT_TABLES if sans else set()):
        if tag in font:
            del font[tag]
    removed = remove_private_mappings(font)
    if sans:
        subset_font(font, set(unicode_cmap(font)), retain_layout=False)
    composites = decompose_composites(font)
    font.flavor = None
    font.recalcTimestamp = False
    font.save(target, reorderTables=False)
    return removed, composites


def bounds(font: TTFont, glyph_name: str) -> tuple[float, float, float, float] | None:
    pen = BoundsPen(font.getGlyphSet())
    font.getGlyphSet()[glyph_name].draw(pen)
    return pen.bounds


def transform_outline(
    font: TTFont,
    glyph_name: str,
    matrix: tuple[float, float, float, float, float, float],
    advance: int,
) -> None:
    source = font.getGlyphSet()[glyph_name]
    pen = TTGlyphPen(None)
    source.draw(TransformPen(pen, matrix))
    glyph = pen.glyph()
    font["glyf"][glyph_name] = glyph
    glyph.recalcBounds(font["glyf"])
    lsb = glyph.xMin if glyph.numberOfContours != 0 else 0
    font["hmtx"].metrics[glyph_name] = (advance, lsb)


def normalize_one_cell(font: TTFont, glyph_name: str) -> tuple[float, float] | None:
    ink = bounds(font, glyph_name)
    if ink is None:
        old_lsb = font["hmtx"][glyph_name][1]
        font["hmtx"].metrics[glyph_name] = (CELL, old_lsb)
        return None
    x_min, _, x_max, _ = ink
    ink_width = x_max - x_min
    usable = CELL - 2 * ONE_CELL_INK_MARGIN
    scale = min(1.0, usable / ink_width) if ink_width else 1.0
    offset = (CELL - ink_width * scale) / 2 - x_min * scale
    transform_outline(font, glyph_name, (scale, 0, 0, 1, offset, 0), CELL)
    return scale, offset


def normalize_uniform_one_cell(font: TTFont, glyph_name: str) -> tuple[float, float, float] | None:
    ink = bounds(font, glyph_name)
    if ink is None:
        font["hmtx"].metrics[glyph_name] = (CELL, 0)
        return None
    x_min, y_min, x_max, y_max = ink
    ink_width = x_max - x_min
    usable = CELL - 2 * ONE_CELL_INK_MARGIN
    scale = min(1.0, usable / ink_width) if ink_width else 1.0
    x_offset = (CELL - ink_width * scale) / 2 - x_min * scale
    y_center = (y_min + y_max) / 2
    y_offset = y_center * (1 - scale)
    transform_outline(font, glyph_name, (scale, 0, 0, scale, x_offset, y_offset), CELL)
    return scale, x_offset, y_offset


def compose_mono_glyph(
    font: TTFont,
    glyph_name: str,
    mono: TTFont,
    composition: str,
    geometry_policy: dict[str, object],
) -> None:
    compositions = geometry_policy["compositions"]
    assert isinstance(compositions, dict)
    pieces = compositions[composition]
    assert isinstance(pieces, list)
    mono_cmap = unicode_cmap(mono)
    mono_glyph_set = mono.getGlyphSet()
    pen = TTGlyphPen(None)
    for piece in pieces:
        character = piece["character"]
        matrix = tuple(piece["transform"])
        assert isinstance(character, str) and len(character) == 1
        assert len(matrix) == 6
        recording = DecomposingRecordingPen(mono_glyph_set)
        mono_glyph_set[mono_cmap[ord(character)]].draw(recording)
        recording.replay(TransformPen(pen, matrix))
    glyph = pen.glyph()
    font["glyf"][glyph_name] = glyph
    glyph.recalcBounds(font["glyf"])
    font["hmtx"].metrics[glyph_name] = (CELL, glyph.xMin if glyph.numberOfContours else 0)


def compose_packed_roman(
    font: TTFont,
    glyph_name: str,
    mono: TTFont,
    characters: str,
    geometry_policy: dict[str, object],
) -> None:
    packing = geometry_policy["packedRoman"]
    assert isinstance(packing, dict)
    margin = int(packing["inkMargin"])
    gap = int(packing["inkGap"])
    mono_cmap = unicode_cmap(mono)
    mono_glyph_set = mono.getGlyphSet()
    pieces = []
    for character in characters:
        source_name = mono_cmap[ord(character)]
        ink = bounds(mono, source_name)
        assert ink is not None
        pieces.append((source_name, ink[0], ink[2]))
    total_ink = sum(x_max - x_min for _, x_min, x_max in pieces) + gap * (len(pieces) - 1)
    usable = CELL - 2 * margin
    scale = min(1.0, usable / total_ink)
    cursor = (CELL - total_ink * scale) / 2
    pen = TTGlyphPen(None)
    for source_name, x_min, x_max in pieces:
        recording = DecomposingRecordingPen(mono_glyph_set)
        mono_glyph_set[source_name].draw(recording)
        recording.replay(TransformPen(pen, (scale, 0, 0, 1, cursor - x_min * scale, 0)))
        cursor += ((x_max - x_min) + gap) * scale
    glyph = pen.glyph()
    font["glyf"][glyph_name] = glyph
    glyph.recalcBounds(font["glyf"])
    font["hmtx"].metrics[glyph_name] = (CELL, glyph.xMin if glyph.numberOfContours else 0)


def normalize_zero_cell(font: TTFont, glyph_name: str) -> tuple[float, float] | None:
    ink = bounds(font, glyph_name)
    if ink is None:
        font["hmtx"].metrics[glyph_name] = (0, 0)
        return None
    x_min, _, x_max, _ = ink
    ink_width = x_max - x_min
    usable = CELL - 2 * ONE_CELL_INK_MARGIN
    scale = min(1.0, usable / ink_width) if ink_width else 1.0
    # A zero-width combining glyph is drawn after the preceding cell. Put its
    # ink back over that cell without inventing a second advance.
    offset = -CELL + (CELL - ink_width * scale) / 2 - x_min * scale
    transform_outline(font, glyph_name, (scale, 0, 0, 1, offset, 0), 0)
    return scale, offset


def normalize_double_cell(font: TTFont, glyph_name: str, owner: str) -> tuple[float, float] | None:
    old_advance, old_lsb = font["hmtx"][glyph_name]
    ink = bounds(font, glyph_name)
    if ink is None:
        font["hmtx"].metrics[glyph_name] = (DOUBLE_CELL, old_lsb)
        return None
    # Sans SC glyph placement is meaningful inside its original cell (notably
    # CJK punctuation), so enlarge and centre the source cell rather than the
    # individual black shape. Mono's rare double-cell symbol is only centred.
    scale = WIDE_SCALE if owner == "sans" else 1.0
    offset = (DOUBLE_CELL - old_advance * scale) / 2
    transform_outline(font, glyph_name, (scale, 0, 0, 1, offset, 0), DOUBLE_CELL)
    return scale, offset


def replace_name(font: TTFont, name_id: int, value: str) -> None:
    table = font["name"]
    table.removeNames(nameID=name_id)
    table.setName(value, name_id, 3, 1, 0x409)
    table.setName(value, name_id, 1, 0, 0)


def apply_vertical_metrics(font: TTFont, metrics: dict[str, object]) -> None:
    hhea = font["hhea"]
    hhea.ascent = int(metrics["hheaAscent"])
    hhea.descent = int(metrics["hheaDescent"])
    hhea.lineGap = int(metrics["hheaLineGap"])

    os2 = font["OS/2"]
    os2.sTypoAscender = int(metrics["typoAscender"])
    os2.sTypoDescender = int(metrics["typoDescender"])
    os2.sTypoLineGap = int(metrics["typoLineGap"])
    if metrics["useTypoMetrics"]:
        os2.fsSelection |= 1 << 7
    else:
        os2.fsSelection &= ~(1 << 7)
    os2.usWinAscent = int(metrics["winAscent"])
    os2.usWinDescent = int(metrics["winDescent"])
    os2.sxHeight = int(metrics["xHeight"])
    os2.sCapHeight = int(metrics["capHeight"])


def apply_identity(font: TTFont, config: FaceConfig, vertical_metrics: dict[str, object]) -> None:
    values = {
        0: "Copyright IBM Corp. 2017, 2019. Modifications Copyright 2026 XWIlluDelu.",
        1: FAMILY,
        2: config.style,
        3: f"XWIlluDelu:{FAMILY} {config.style}:{VERSION}",
        4: f"{FAMILY} {config.style}",
        5: f"Version {VERSION}",
        6: config.stem,
        8: "XWIlluDelu",
        9: "XWIlluDelu",
        10: "Independent OFL derivative; see the distributed NOTICE for source attribution.",
        11: "https://github.com/XWIlluDelu/flux-mono",
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        14: "https://openfontlicense.org/open-font-license-official-text/",
        16: FAMILY,
        17: config.style,
    }
    for name_id, value in values.items():
        replace_name(font, name_id, value)
    font["head"].fontRevision = FONT_REVISION
    font["post"].isFixedPitch = 1
    font["OS/2"].xAvgCharWidth = CELL
    if font["OS/2"].panose.bFamilyType == 2:
        font["OS/2"].panose.bProportion = 9
    font["OS/2"].achVendID = "NONE"
    font["hhea"].advanceWidthMax = DOUBLE_CELL
    apply_vertical_metrics(font, vertical_metrics)


def build(staging: Path, config: FaceConfig) -> tuple[Path, Path, dict[str, object]]:
    widths = load_width_policy()
    baseline = load_baseline_policy()
    vertical_metrics = baseline["verticalMetrics"]
    assert isinstance(vertical_metrics, dict)
    geometry = load_geometry_policy()
    mono_font = TTFont(config.mono_source, lazy=False)
    mono_cmap = unicode_cmap(mono_font)
    sans_font = TTFont(config.sans_source, lazy=False)
    apply_cmap_repairs(sans_font, source_repairs(config, "ibm-plex-sans-sc-1.1.0"))
    sans_cmap = unicode_cmap(sans_font)
    sans_font.close()
    assert set(widths) == (set(mono_cmap) | set(sans_cmap)) - {
        cp for cp in set(mono_cmap) | set(sans_cmap) if private_use(cp)
    }

    mono_clean = staging / "mono.ttf"
    sans_clean = staging / "sans.ttf"
    mono_removed, mono_composites = sanitize_source(config.mono_source, mono_clean, sans=False)
    sans_removed, sans_composites = sanitize_source(
        config.sans_source,
        sans_clean,
        sans=True,
        repairs=source_repairs(config, "ibm-plex-sans-sc-1.1.0"),
    )
    assert (mono_removed, sans_removed) == (2, 104)

    merged_path = staging / "merged.ttf"
    merged = Merger().merge([str(mono_clean), str(sans_clean)])
    merged.flavor = None
    merged.recalcTimestamp = False
    merged.save(merged_path, reorderTables=False)
    merged.close()

    font = TTFont(merged_path, recalcTimestamp=False, lazy=False)
    remove_private_mappings(font)
    subset_font(font, set(widths), retain_layout=True)
    cmap = unicode_cmap(font)
    assert set(cmap) == set(widths)

    requirements: dict[str, set[int]] = defaultdict(set)
    owners: dict[str, set[str]] = defaultdict(set)
    codepoints_by_glyph: dict[str, list[int]] = defaultdict(list)
    for codepoint, glyph_name in cmap.items():
        requirements[glyph_name].add(widths[codepoint].cells)
        owners[glyph_name].add("mono" if codepoint in mono_cmap else "sans")
        codepoints_by_glyph[glyph_name].append(codepoint)
    assert all(len(cells) == 1 for cells in requirements.values())
    assert all(len(values) == 1 for values in owners.values())

    stats: Counter[str] = Counter()
    for glyph_name, cell_values in requirements.items():
        codepoints = codepoints_by_glyph[glyph_name]
        cells = next(iter(cell_values))
        owner = next(iter(owners[glyph_name]))
        target = cells * CELL
        old_advance = font["hmtx"][glyph_name][0]
        transform = None
        if cells == 0:
            if old_advance != 0:
                transform = normalize_zero_cell(font, glyph_name)
        elif cells == 1:
            if owner == "sans":
                strategies = {geometry_strategy(cp, geometry) for cp in codepoints}
                assert len(strategies) == 1, (glyph_name, codepoints, strategies)
                strategy = next(iter(strategies))
                if strategy.startswith("packed-roman:"):
                    assert len(codepoints) == 1
                    compose_packed_roman(
                        font,
                        glyph_name,
                        mono_font,
                        strategy.split(":", 1)[1],
                        geometry,
                    )
                    stats["packed-roman-glyphs"] += 1
                elif strategy.startswith("compose:"):
                    assert len(codepoints) == 1
                    compose_mono_glyph(
                        font,
                        glyph_name,
                        mono_font,
                        strategy.split(":", 1)[1],
                        geometry,
                    )
                    stats["composed-glyphs"] += 1
                elif strategy == "fit-uniform":
                    transform = normalize_uniform_one_cell(font, glyph_name)
                    stats["uniform-fit-glyphs"] += 1
                else:
                    transform = normalize_one_cell(font, glyph_name)
                    stats["x-fit-glyphs"] += 1
            elif old_advance != CELL:
                transform = normalize_one_cell(font, glyph_name)
            else:
                font["hmtx"].metrics[glyph_name] = (CELL, font["hmtx"][glyph_name][1])
        else:
            transform = normalize_double_cell(font, glyph_name, owner)
        assert font["hmtx"][glyph_name][0] == target
        stats[f"{cells}-cell-mappings"] += len(codepoints)
        stats[f"{owner}-owned-glyphs"] += 1
        if transform is not None:
            stats["transformed-glyphs"] += 1

    # Every retained layout-only glyph comes from Plex Mono and already obeys
    # its native 0/600 contract. No proportional Sans layout survives merge.
    allowed = {0, CELL, DOUBLE_CELL}
    unexpected = {
        name: advance
        for name, (advance, _) in font["hmtx"].metrics.items()
        if advance not in allowed
    }
    assert not unexpected, list(unexpected.items())[:8]
    apply_identity(font, config, vertical_metrics)
    # Merger creates a fresh head table. Pin its timestamps to the frozen Mono
    # source so rebuilding the same inputs never embeds wall-clock time.
    with TTFont(config.mono_source, lazy=True) as source_metadata:
        font["head"].created = source_metadata["head"].created
        font["head"].modified = source_metadata["head"].modified
    font.recalcTimestamp = False

    ttf = staging / f"{config.stem}.ttf"
    font.flavor = None
    font.save(ttf, reorderTables=False)
    font.flavor = "woff2"
    woff2 = staging / f"{config.stem}.woff2"
    font.save(woff2, reorderTables=False)
    font.close()

    report: dict[str, object] = {
        "schemaVersion": 1,
        "family": FAMILY,
        "style": config.style,
        "weight": config.weight,
        "version": VERSION,
        "cellUnits": CELL,
        "doubleCellUnits": DOUBLE_CELL,
        "wideOutlineScaleX": WIDE_SCALE,
        "verticalMetrics": vertical_metrics,
        "publicMappings": len(widths),
        "excludedPrivateUseMappings": mono_removed + sans_removed,
        "decomposedSourceComposites": {
            "mono": mono_composites,
            "sans": sans_composites,
        },
        "statistics": dict(sorted(stats.items())),
        "inputs": {
            str(config.mono_source.relative_to(ROOT)): sha256(config.mono_source),
            str(config.sans_source.relative_to(ROOT)): sha256(config.sans_source),
            str(WIDTH_POLICY.relative_to(ROOT)): sha256(WIDTH_POLICY),
            str(GEOMETRY_POLICY.relative_to(ROOT)): sha256(GEOMETRY_POLICY),
            str(BASELINE_POLICY.relative_to(ROOT)): sha256(BASELINE_POLICY),
            str(SOURCE_REPAIRS.relative_to(ROOT)): sha256(SOURCE_REPAIRS),
        },
        "outputs": {
            ttf.name: {"bytes": ttf.stat().st_size, "sha256": sha256(ttf)},
            woff2.name: {"bytes": woff2.stat().st_size, "sha256": sha256(woff2)},
        },
    }
    mono_font.close()
    return ttf, woff2, report


def build_face(config: FaceConfig, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent, prefix=f".{config.style.lower()}-build-") as directory:
        staging = Path(directory)
        ttf, woff2, report = build(staging, config)
        report_path = staging / "build-report.json"
        report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", "utf-8")
        sums = staging / "SHA256SUMS"
        outputs = [ttf, woff2, report_path]
        sums.write_text(
            "".join(f"{sha256(path)}  {path.name}\n" for path in outputs),
            "ascii",
        )
        for path in [*outputs, sums]:
            destination = output / path.name
            shutil.copyfile(path, destination)
            print(destination)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--style", choices=["all", *FACES], default="all")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    selected = FACES.values() if args.style == "all" else [FACES[args.style]]
    if args.output_dir is not None and args.style == "all":
        parser.error("--output-dir requires one explicit --style")
    for config in selected:
        build_face(config, args.output_dir.resolve() if args.output_dir else config.output)


if __name__ == "__main__":
    main()
