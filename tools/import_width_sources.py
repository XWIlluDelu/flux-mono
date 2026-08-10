#!/usr/bin/env python3
"""Fetch the pinned Ghostty/uucode/Unicode inputs for the width contract."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import io
from pathlib import Path
import tarfile
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "research" / "ghostty-width" / "sources"
GHOSTTY_COMMIT = "332b2aefc6e72d363aa93ab6ecfc86eeeeb5ed28"
GHOSTTY_RAW = f"https://raw.githubusercontent.com/ghostty-org/ghostty/{GHOSTTY_COMMIT}"
UUCODE_ARCHIVE_URL = (
    "https://deps.files.ghostty.org/"
    "uucode-0.2.0-ZZjBPqZVVABQepOqZHR7vV_NcaN-wats0IB6o-Exj6m9.tar.gz"
)
UUCODE_ARCHIVE_SHA256 = "d0abee0f4f8bd6eae3c051777e16e7c42d8964aaaa015591c4e565703f465f95"


@dataclass(frozen=True)
class Asset:
    name: str
    url: str
    sha256: str


ASSETS = (
    Asset(
        "build.zig.zon",
        f"{GHOSTTY_RAW}/build.zig.zon",
        "991e650ab7d334b9521d53816f528cb269bc92a3514edacb4ce0d73150ad6bbe",
    ),
    Asset(
        "uucode_config.zig",
        f"{GHOSTTY_RAW}/src/build/uucode_config.zig",
        "668ee0c8ce90c607cc50b7a3b42fc103e7682b8f1e35fcffdc301d1a5585bd4c",
    ),
    Asset(
        "LICENSE-Ghostty-MIT.txt",
        f"{GHOSTTY_RAW}/LICENSE",
        "386211873e5b7a02f663ae4d7adf96285999f91608f8f9f31fecfd0f4095e6f1",
    ),
    Asset(
        "DerivedEastAsianWidth-17.0.0.txt",
        "https://www.unicode.org/Public/17.0.0/ucd/extracted/DerivedEastAsianWidth.txt",
        "0b5523a2217cb318d20b329a05d31eec5af5686ba09d263b85bb75a28989a3a8",
    ),
    Asset(
        "DerivedGeneralCategory-17.0.0.txt",
        "https://www.unicode.org/Public/17.0.0/ucd/extracted/DerivedGeneralCategory.txt",
        "d62e5bab70ca74f099343f71224fa051cb1fdd61a1ab45c0488c44cfc0b6102e",
    ),
    Asset(
        "DerivedCoreProperties-17.0.0.txt",
        "https://www.unicode.org/Public/17.0.0/ucd/DerivedCoreProperties.txt",
        "24c7fed1195c482faaefd5c1e7eb821c5ee1fb6de07ecdbaa64b56a99da22c08",
    ),
    Asset(
        "GraphemeBreakProperty-17.0.0.txt",
        "https://www.unicode.org/Public/17.0.0/ucd/auxiliary/GraphemeBreakProperty.txt",
        "d6b51d1d2ae5c33b451b7ed994b48f1f4dc62b2272a5831e7fd418514a6bae89",
    ),
    Asset(
        "UnicodeData-17.0.0.txt",
        "https://www.unicode.org/Public/17.0.0/ucd/UnicodeData.txt",
        "2e1efc1dcb59c575eedf5ccae60f95229f706ee6d031835247d843c11d96470c",
    ),
    Asset(
        "emoji-data-17.0.txt",
        "https://www.unicode.org/Public/17.0.0/ucd/emoji/emoji-data.txt",
        "2cb2bb9455cda83e8481541ecf5b6dfda66a3bb89efa3fa7c5297eccf607b72b",
    ),
    Asset(
        "emoji-variation-sequences-17.0.txt",
        "https://www.unicode.org/Public/17.0.0/ucd/emoji/emoji-variation-sequences.txt",
        "bb3d09ef03f206012c7532dd52dc0a21c9efddba0135ea4cf0d9201b8b9bba7e",
    ),
    Asset(
        "LICENSE-Unicode-v3.txt",
        "https://www.unicode.org/license.txt",
        "e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96",
    ),
)

UUCODE_FILES = {
    "uucode-0.2.0/src/x/config_x/wcwidth.zig": (
        "wcwidth.zig",
        "2f584bd684d1d6d783ecdefc490a5735b7657b90d145ac86007f7fa037589491",
    ),
    "uucode-0.2.0/LICENSE.md": (
        "LICENSE-uucode-MIT.md",
        "312e901e142be2477b4ca859e9311f9e3f80d33372991759b7921c1893605f33",
    ),
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "flux-mono-source-import/0"})
    for attempt in range(5):
        try:
            with urlopen(request, timeout=60) as response:  # noqa: S310 - pinned HTTPS constants
                return response.read()
        except (HTTPError, URLError, TimeoutError):
            if attempt == 4:
                raise
            time.sleep(attempt + 1)
    raise AssertionError("retry loop must return or raise")


def checked(data: bytes, expected: str, label: str) -> bytes:
    actual = digest(data)
    if actual != expected:
        raise RuntimeError(f"{label}: expected {expected}, got {actual}")
    return data


def main() -> None:
    payloads: dict[str, bytes] = {}
    for asset in ASSETS:
        payloads[asset.name] = checked(fetch(asset.url), asset.sha256, asset.name)

    archive = checked(fetch(UUCODE_ARCHIVE_URL), UUCODE_ARCHIVE_SHA256, "uucode archive")
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as bundle:
        for member_name, (output_name, expected) in UUCODE_FILES.items():
            member = bundle.getmember(member_name)
            source = bundle.extractfile(member)
            if source is None:
                raise RuntimeError(f"uucode archive member is not a file: {member_name}")
            payloads[output_name] = checked(source.read(), expected, output_name)

    with tempfile.TemporaryDirectory(prefix="flux-width-import-", dir=ROOT) as temp_dir:
        staging = Path(temp_dir)
        for name, data in payloads.items():
            (staging / name).write_bytes(data)
        sums = "".join(f"{digest(payloads[name])}  {name}\n" for name in sorted(payloads))
        (staging / "SHA256SUMS").write_text(sums, encoding="utf-8")

        TARGET.mkdir(parents=True, exist_ok=True)
        for path in staging.iterdir():
            path.replace(TARGET / path.name)

    print(f"Imported {len(payloads)} pinned width-policy inputs into {TARGET}")


if __name__ == "__main__":
    main()
