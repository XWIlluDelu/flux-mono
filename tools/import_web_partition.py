#!/usr/bin/env python3
"""Import the official IBM Plex Sans SC 1.1.0 Unicode partition.

This is a maintainer-only importer. Production builds consume the checked-in
policy and never depend on an Inspire checkout or on network access.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "policies/web-shards.json"
EXPECTED_SOURCE_SHA256 = "f4059006e3b54dfd5740d18da6aad2641badb1386ec2a1805099eb9dac4dd85f"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("faces_css", type=Path)
    args = parser.parse_args()
    source = args.faces_css.read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    if EXPECTED_SOURCE_SHA256 and digest != EXPECTED_SOURCE_SHA256:
        raise SystemExit(f"unexpected faces.css SHA-256: {digest}")
    css = source.decode("utf-8")
    blocks = re.findall(r"@font-face \{(.*?)\n\}", css, re.DOTALL)
    shards = []
    for block in blocks:
        if "font-weight: 400;" not in block:
            continue
        file_match = re.search(r"IBMPlexSansSC-Regular-(\d{3})\.woff2", block)
        if file_match is None:
            continue
        ranges_match = re.search(r"unicode-range:\s*(.*?);", block, re.DOTALL)
        if ranges_match is None:
            raise SystemExit("split Regular font-face block has no unicode-range")
        ranges = [
            token.strip().removeprefix("U+")
            for token in ranges_match.group(1).replace("\n", " ").split(",")
            if token.strip()
        ]
        shards.append({"id": file_match.group(1), "ranges": ranges})
    ids = [entry["id"] for entry in shards]
    expected_ids = [f"{index:03d}" for index in range(217) if index != 99]
    if len(shards) != 216 or ids != expected_ids:
        raise SystemExit("expected the official ordered Regular partition (000..216, excluding 099)")
    document = {
        "schemaVersion": 1,
        "source": {
            "package": "@ibm/plex-sans-sc",
            "version": "1.1.0",
            "officialCssPath": "package/css/ibm-plex-sans-sc-all.css",
            "officialCssSha256": digest,
            "note": "Official Regular Unicode partition; ranges may overlap. Flux assigns each public two-cell mapping to the first matching shard.",
        },
        "delivery": {
            "orderedSourceBucketsPerOutput": 4,
            "reason": "retain the official frequency partition while bounding whole-package WOFF2 overhead",
        },
        "shards": shards,
    }
    OUTPUT.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print(f"{OUTPUT}: {len(shards)} shards; source SHA-256 {digest}")


if __name__ == "__main__":
    main()
