#!/usr/bin/env python3
"""Generate Flux's mapped-scalar width policy from the pinned Ghostty oracle."""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import tempfile

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
MONO = ROOT / "sources/ibm-plex-mono-2.5.0/IBMPlexMono-Regular.woff2"
SANS = ROOT / "sources/ibm-plex-sans-sc-1.1.0/IBMPlexSansSC-Regular.woff2"
ORACLE = ROOT / "research/ghostty-width/scalar-widths-17.0.bin"
DEFAULT_OUTPUT = ROOT / "policies/regular-widths.tsv"
ORACLE_BYTES = 0x110000
ORACLE_SHA256 = "58dde097db2e9f141c1c91bd44948d173a4665849c363d6d77d5e25ef0fa80a4"
CELL_UNITS = 600


def is_private_use(codepoint: int) -> bool:
    return (
        0xE000 <= codepoint <= 0xF8FF
        or 0xF0000 <= codepoint <= 0xFFFFD
        or 0x100000 <= codepoint <= 0x10FFFD
    )


def best_cmap(path: Path) -> dict[int, str]:
    with TTFont(path, lazy=True) as font:
        cmap = font.getBestCmap()
        if cmap is None:
            raise ValueError(f"{path} has no Unicode cmap")
        return dict(cmap)


def read_oracle() -> bytes:
    data = ORACLE.read_bytes()
    if len(data) != ORACLE_BYTES:
        raise ValueError(f"width oracle has {len(data)} bytes; expected {ORACLE_BYTES}")
    digest = hashlib.sha256(data).hexdigest()
    if digest != ORACLE_SHA256:
        raise ValueError(f"width oracle SHA-256 mismatch: {digest}")
    invalid = sorted(set(data) - {0, 1, 2})
    if invalid:
        raise ValueError(f"width oracle has unsupported cell counts: {invalid}")
    return data


def render(codepoints: list[int], oracle: bytes) -> bytes:
    header = (
        "# Flux Mono SC mapped-scalar width policy v1\n"
        "# authority: Ghostty 1.3.1 / uucode 0.2.0 / Unicode 17.0.0\n"
        f"# oracle-sha256: {ORACLE_SHA256}\n"
        f"# cell-units: {CELL_UNITS}\n"
        "# exclusions: Unicode private-use ranges (upstream-internal aliases)\n"
        "codepoint\tcells\tadvance\n"
    )
    rows = "".join(f"{cp:06X}\t{oracle[cp]}\t{oracle[cp] * CELL_UNITS}\n" for cp in codepoints)
    return (header + rows).encode("ascii")


def atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--check", action="store_true", help="fail rather than rewrite when output differs")
    args = parser.parse_args()

    oracle = read_oracle()
    source_union = set(best_cmap(MONO)) | set(best_cmap(SANS))
    codepoints = sorted(cp for cp in source_union if not is_private_use(cp))
    if any(0xD800 <= cp <= 0xDFFF for cp in codepoints):
        raise ValueError("source cmap contains a surrogate code point")
    data = render(codepoints, oracle)

    if args.check:
        if not args.output.is_file() or args.output.read_bytes() != data:
            raise SystemExit(f"{args.output} is stale; run tools/build_width_policy.py")
    else:
        atomic_write(args.output, data)

    counts = {cells: sum(oracle[cp] == cells for cp in codepoints) for cells in (0, 1, 2)}
    print(
        f"width policy verified: {len(codepoints)} mappings "
        f"(0-cell {counts[0]}, 1-cell {counts[1]}, 2-cell {counts[2]})"
    )


if __name__ == "__main__":
    main()
