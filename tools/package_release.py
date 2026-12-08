#!/usr/bin/env python3
"""Create the deterministic, self-contained Flux Mono SC release archive."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.0.0"
FONT_VERSION = "1.000"
PREFIX = f"FluxMonoSC-{VERSION}"
DIST = ROOT / "dist"
ARCHIVE = DIST / f"{PREFIX}.zip"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def inputs() -> list[Path]:
    files = [
        ROOT / "LICENSE.txt",
        ROOT / "NOTICE.md",
        ROOT / "FONTLOG.txt",
        ROOT / "README.md",
        ROOT / "sources/manifest.json",
    ]
    files.extend(sorted((ROOT / "policies").glob("*")))
    for directory in (ROOT / "artifacts/regular", ROOT / "artifacts/medium", ROOT / "artifacts/web"):
        files.extend(sorted(path for path in directory.iterdir() if path.is_file()))
    assert all(path.is_file() and not path.is_symlink() for path in files)
    return files


def archive_path(path: Path) -> str:
    relative = path.relative_to(ROOT)
    if relative.parts[0] == "artifacts":
        relative = Path(*relative.parts[1:])
    return f"{PREFIX}/{relative.as_posix()}"


def zip_info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    info.create_system = 3
    return info


def main() -> None:
    DIST.mkdir(parents=True, exist_ok=True)
    payload = {archive_path(path): path.read_bytes() for path in inputs()}
    manifest = {
        "schemaVersion": 1,
        "project": "Flux Mono SC",
        "releaseVersion": VERSION,
        "fontVersion": FONT_VERSION,
        "styles": [
            {"style": "Regular", "weight": 400},
            {"style": "Medium", "weight": 500},
        ],
        "license": "OFL-1.1",
        "files": {
            name.removeprefix(f"{PREFIX}/"): {
                "bytes": len(data),
                "sha256": sha256_bytes(data),
            }
            for name, data in sorted(payload.items())
        },
    }
    manifest_name = f"{PREFIX}/manifest.json"
    payload[manifest_name] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    temporary = ARCHIVE.with_suffix(".zip.tmp")
    with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(payload.items()):
            archive.writestr(zip_info(name), data)
    temporary.replace(ARCHIVE)

    with zipfile.ZipFile(ARCHIVE) as archive:
        assert archive.namelist() == sorted(payload)
        for name, expected in payload.items():
            assert archive.read(name) == expected
    digest = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    (DIST / "SHA256SUMS").write_text(f"{digest}  {ARCHIVE.name}\n", "ascii")
    print(f"{ARCHIVE}: {ARCHIVE.stat().st_size} bytes, SHA-256 {digest}")


if __name__ == "__main__":
    main()
