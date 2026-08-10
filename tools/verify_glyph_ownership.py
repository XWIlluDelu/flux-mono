#!/usr/bin/env python3
"""Verify the glyph-source policy against the pinned Regular inputs."""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "policies/glyph-ownership.json"
WIDTHS = ROOT / "policies/regular-widths.tsv"
MONO = ROOT / "sources/ibm-plex-mono-2.5.0/IBMPlexMono-Regular.woff2"
SANS = ROOT / "sources/ibm-plex-sans-sc-1.1.0/IBMPlexSansSC-Regular.woff2"


def cmap(path: Path) -> dict[int, str]:
    with TTFont(path, lazy=True) as font:
        result = font.getBestCmap()
        assert result is not None
        return dict(result)


def width_codepoints() -> set[int]:
    result: set[int] = set()
    for raw in WIDTHS.read_text("ascii").splitlines():
        if not raw or raw.startswith("#") or raw.startswith("codepoint"):
            continue
        result.add(int(raw.split("\t", 1)[0], 16))
    return result


def main() -> None:
    policy = json.loads(POLICY.read_text("utf-8"))
    assert policy == {
        "schemaVersion": 1,
        "family": "Flux Mono SC",
        "scope": "Regular",
        "sharedMappingOwner": "mono",
        "singleSourceOwner": "source",
        "excludedUnicodeRanges": [
            {
                "first": "E000",
                "last": "F8FF",
                "reason": "upstream-internal private-use aliases are not part of Flux's public character set",
            },
            {
                "first": "F0000",
                "last": "FFFFD",
                "reason": "private-use characters have no stable cross-font semantics",
            },
            {
                "first": "100000",
                "last": "10FFFD",
                "reason": "private-use characters have no stable cross-font semantics",
            },
        ],
        "overrides": {},
    }

    mono = cmap(MONO)
    sans = cmap(SANS)
    exported = width_codepoints()
    expected = (set(mono) | set(sans)) - {
        cp
        for first, last in ((0xE000, 0xF8FF), (0xF0000, 0xFFFFD), (0x100000, 0x10FFFD))
        for cp in range(first, last + 1)
    }
    assert exported == expected

    owners: Counter[str] = Counter()
    for cp in exported:
        if cp in mono:
            owners["mono"] += 1
        else:
            assert cp in sans
            owners["sans"] += 1
    assert owners == {"mono": 1047, "sans": 28788}, owners
    shared = exported & set(mono) & set(sans)
    assert len(shared) == 393, len(shared)

    print(
        f"glyph ownership verified: {len(exported)} mappings; "
        f"owners={dict(owners)}; shared-mono-owned={len(shared)}; private-use-excluded=106"
    )


if __name__ == "__main__":
    main()
