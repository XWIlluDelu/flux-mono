#!/usr/bin/env python3
"""Verify the pinned, vendored source-font boundary without building Flux."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
MANIFEST = SOURCES / "manifest.json"
EXPECTED_SOURCES = {
    "ibm-plex-mono-2.5.0": {
        "package": "@ibm/plex-mono",
        "version": "2.5.0",
        "gitHead": "2f9ba1b25957d958db71a849e85d72e3ecfb845a",
        "archiveIntegrity": "sha512-STBJIPxPomOYPmBMO7z5TKPJUotAF9u3gAUumTqVgwgrAO+K4FRNh0MlhsoJjKhJKsMbBJR10/bk4inkj/wc1w==",
        "archiveSha256": "55b5ffcfcd5e9db36ef2070b2b07a573434ca02c6f3be2b921c0b88fff29acad",
        "archiveBytes": 3125106,
        "family": "IBM Plex Mono",
        "files": [
            {
                "path": "ibm-plex-mono-2.5.0/IBMPlexMono-Regular.woff2",
                "sha256": "ba204497f16b6d334cee9d1e963a831b73e3a56e1d6300a8489d18df7214b350",
                "bytes": 49248,
                "style": "Regular",
                "weight": 400,
            },
            {
                "path": "ibm-plex-mono-2.5.0/IBMPlexMono-Medium.woff2",
                "sha256": "33faf307fa6031fb4062276d7320a6d632de890cbb347576fd80cfa01077bc25",
                "bytes": 50400,
                "style": "Medium",
                "weight": 500,
            },
        ],
    },
    "ibm-plex-sans-sc-1.1.0": {
        "package": "@ibm/plex-sans-sc",
        "version": "1.1.0",
        "gitHead": "222657a016f31e6d913ede88520de7dec84dc81b",
        "archiveIntegrity": "sha512-IkhORwgw/CrsUss7uW9Rj6KKSsGQoIyIaNWjjju/7sV7SYS3yk0c/DgZN/leIG3Co5lN/X4Or/sQaL+SdvmSIg==",
        "archiveSha256": "4805ae31af4b1dc68d80fd619de202b69cf1f18548a0c3a3e97286148a349131",
        "archiveBytes": 119629987,
        "family": "IBM Plex Sans SC",
        "postinstallPresentButNeverExecuted": True,
        "files": [
            {
                "path": "ibm-plex-sans-sc-1.1.0/IBMPlexSansSC-Regular.woff2",
                "sha256": "dc51399ce38f7200806df891476d7216a81c8aede47284e421a54413608c407c",
                "bytes": 3813972,
                "style": "Regular",
                "weight": 400,
            },
            {
                "path": "ibm-plex-sans-sc-1.1.0/IBMPlexSansSC-Medium.woff2",
                "sha256": "e0b63393631466eaca682444a0734eac6f3d6e9667d133e50ae1eeafae525cb6",
                "bytes": 3982736,
                "style": "Medium",
                "weight": 500,
            },
        ],
    },
}


def fail(message: str) -> "None":
    raise SystemExit(message)


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_font(source_id: str, entry: dict[str, object]) -> dict[str, object]:
    relative = entry.get("path")
    if not isinstance(relative, str):
        fail(f"{source_id}: source path is not a string")
    path = SOURCES / relative
    if not path.is_file() or path.is_symlink():
        fail(f"{source_id}: missing regular source file: {relative}")
    expected_bytes = entry.get("bytes")
    if path.stat().st_size != expected_bytes:
        fail(f"{source_id}: byte length drifted: {relative}")
    if digest(path) != entry.get("sha256"):
        fail(f"{source_id}: SHA-256 drifted: {relative}")

    font = TTFont(path, recalcBBoxes=False, recalcTimestamp=False)
    try:
        if font.flavor != "woff2" or font["head"].unitsPerEm != 1000:
            fail(f"{source_id}: source is not the expected 1000-UPM WOFF2")
        if "glyf" not in font or "GSUB" not in font or "GPOS" not in font:
            fail(f"{source_id}: required TrueType/layout tables are missing")
        if font["OS/2"].usWeightClass != entry.get("weight"):
            fail(f"{source_id}: source weight metadata drifted")
        family = font["name"].getDebugName(16) or font["name"].getDebugName(1)
        style = font["name"].getDebugName(17) or font["name"].getDebugName(2)
        if family != EXPECTED_SOURCES[source_id]["family"] or style != entry.get("style"):
            fail(f"{source_id}: source family/style metadata drifted")
        copyright_text = font["name"].getDebugName(0) or ""
        if "IBM" not in copyright_text:
            fail(f"{source_id}: upstream copyright metadata is missing")
        return {
            "path": relative,
            "bytes": path.stat().st_size,
            "sha256": digest(path),
            "family": family,
            "style": style,
            "glyphs": len(font.getGlyphOrder()),
            "mappings": len(font.getBestCmap() or {}),
        }
    finally:
        font.close()


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("schemaVersion") != 1:
        fail("unsupported source manifest schema")
    source_entries = manifest.get("sources")
    if not isinstance(source_entries, list) or len(source_entries) != 2:
        fail("the Regular build requires exactly two source packages")

    ids: set[str] = set()
    report: dict[str, object] = {"schemaVersion": 1, "sources": {}}
    for source in source_entries:
        if not isinstance(source, dict):
            fail("source entry is not an object")
        source_id = source.get("id")
        if not isinstance(source_id, str) or source_id in ids:
            fail("source IDs must be unique strings")
        ids.add(source_id)
        if source_id not in EXPECTED_SOURCES:
            fail(f"unexpected source package: {source_id}")
        expected = EXPECTED_SOURCES[source_id]
        for field in ("package", "version", "gitHead", "archiveIntegrity", "archiveSha256", "archiveBytes"):
            if source.get(field) != expected[field]:
                fail(f"{source_id}: pinned {field} drifted")
        if source.get("license") != "OFL-1.1":
            fail(f"{source_id}: unexpected license")
        if "postinstallPresentButNeverExecuted" in expected and source.get("postinstallPresentButNeverExecuted") is not True:
            fail(f"{source_id}: postinstall boundary is missing")
        files = source.get("files")
        if (
            not isinstance(files, list)
            or len(files) != 2
            or not all(isinstance(entry, dict) for entry in files)
        ):
            fail(f"{source_id}: Regular/Medium source inventory must contain two files")
        if files != expected["files"]:
            fail(f"{source_id}: selected source inventory drifted")
        report["sources"][source_id] = [
            verify_font(source_id, entry) for entry in files
        ]

    if ids != set(EXPECTED_SOURCES):
        fail("source package set is incomplete")
    if list(SOURCES.rglob("*.tgz")):
        fail("npm archives are provenance evidence, not tracked build inputs")

    original_ofl = (SOURCES / "OFL-IBM-PLEX.txt").read_text(encoding="utf-8")
    project_ofl = (ROOT / "LICENSE.txt").read_text(encoding="utf-8")
    rfn = 'Copyright © 2017 IBM Corp. with Reserved Font Name "Plex"'
    if rfn not in original_ofl or rfn not in project_ofl:
        fail("the original IBM copyright and Plex RFN declaration must be retained")
    if "Modifications copyright © 2026 XWIlluDelu." not in project_ofl:
        fail("the modification copyright is missing from LICENSE.txt")

    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
