#!/usr/bin/env python3
"""Independently verify Flux's mapped-scalar width policy."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
MONO = ROOT / "sources/ibm-plex-mono-2.5.0/IBMPlexMono-Regular.woff2"
SANS = ROOT / "sources/ibm-plex-sans-sc-1.1.0/IBMPlexSansSC-Regular.woff2"
ORACLE = ROOT / "research/ghostty-width/scalar-widths-17.0.bin"
DEFAULT_POLICY = ROOT / "policies/regular-widths.tsv"
ORACLE_BYTES = 0x110000
ORACLE_SHA256 = "58dde097db2e9f141c1c91bd44948d173a4665849c363d6d77d5e25ef0fa80a4"
CELL_UNITS = 600
EXPECTED_COUNTS = {0: 32, 1: 1199, 2: 28604}


def is_private_use(codepoint: int) -> bool:
    return (
        0xE000 <= codepoint <= 0xF8FF
        or 0xF0000 <= codepoint <= 0xFFFFD
        or 0x100000 <= codepoint <= 0x10FFFD
    )


def source_metrics(path: Path) -> tuple[dict[int, str], dict[str, int]]:
    with TTFont(path, lazy=True) as font:
        result = font.getBestCmap()
        if result is None:
            raise AssertionError(f"{path} has no Unicode cmap")
        advances = {glyph: advance for glyph, (advance, _lsb) in font["hmtx"].metrics.items()}
        return dict(result), advances


def load_oracle() -> bytes:
    data = ORACLE.read_bytes()
    assert len(data) == ORACLE_BYTES, (len(data), ORACLE_BYTES)
    assert hashlib.sha256(data).hexdigest() == ORACLE_SHA256
    assert set(data) <= {0, 1, 2}
    return data


def parse_policy(path: Path) -> dict[int, tuple[int, int]]:
    result: dict[int, tuple[int, int]] = {}
    saw_header = False
    previous = -1
    for line_number, raw in enumerate(path.read_text("ascii").splitlines(), 1):
        if raw.startswith("#") or not raw:
            continue
        if raw == "codepoint\tcells\tadvance":
            assert not saw_header, f"duplicate header at line {line_number}"
            saw_header = True
            continue
        assert saw_header, f"data precedes header at line {line_number}"
        fields = raw.split("\t")
        assert len(fields) == 3, f"bad field count at line {line_number}"
        cp = int(fields[0], 16)
        cells = int(fields[1])
        advance = int(fields[2])
        assert cp > previous, f"code points not strictly increasing at line {line_number}"
        assert cp not in result
        result[cp] = (cells, advance)
        previous = cp
    assert saw_header, "missing policy header"
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--policy", type=Path, default=DEFAULT_POLICY)
    args = parser.parse_args()

    oracle = load_oracle()
    mono, mono_advances = source_metrics(MONO)
    sans, sans_advances = source_metrics(SANS)
    source_union = set(mono) | set(sans)
    expected_codepoints = {cp for cp in source_union if not is_private_use(cp)}
    assert len(source_union - expected_codepoints) == 106
    policy = parse_policy(args.policy)
    assert set(policy) == expected_codepoints, (
        f"policy coverage mismatch: missing={len(expected_codepoints - set(policy))}, "
        f"extra={len(set(policy) - expected_codepoints)}"
    )

    counts = {0: 0, 1: 0, 2: 0}
    for cp, (cells, advance) in policy.items():
        assert not 0xD800 <= cp <= 0xDFFF
        assert cells == oracle[cp], f"U+{cp:04X}: {cells} cells != oracle {oracle[cp]}"
        assert advance == cells * CELL_UNITS, f"U+{cp:04X}: advance {advance} != {cells * CELL_UNITS}"
        counts[cells] += 1
    assert counts == EXPECTED_COUNTS, (counts, EXPECTED_COUNTS)

    witnesses = {
        0x0300: 0,  # combining grave
        0x0041: 1,  # Latin A
        0x4E2D: 2,  # Han
        0xFF01: 2,  # full-width punctuation
    }
    for cp, cells in witnesses.items():
        assert policy[cp] == (cells, cells * CELL_UNITS), (hex(cp), policy[cp])

    assert not any(is_private_use(cp) for cp in policy)

    mismatches = {0: 0, 1: 0, 2: 0}
    for cp, (cells, target) in policy.items():
        if cp in mono:
            current = mono_advances[mono[cp]]
        else:
            current = sans_advances[sans[cp]]
        if current != target:
            mismatches[cells] += 1

    print(
        f"independent width-policy verification passed: {len(policy)} mappings; "
        f"counts={counts}; source-advance mismatches={mismatches}"
    )


if __name__ == "__main__":
    main()
