#!/usr/bin/env python3
"""Build the public Encounter+ release deterministically.

The release is one installable ``pf2e.system`` archive holding the system
definitions only: metadata, entity and type definitions, forms, views,
styles, scripts, migrations and assets. Rules content is distributed
separately in the pf2e-content module.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path
from typing import Iterable


REPO = Path(__file__).resolve().parents[1]
FIXED_TIME = (2020, 1, 1, 0, 0, 0)
SYSTEM_ID = json.loads((REPO / "system.json").read_text(encoding="utf-8"))["id"]
SYSTEM_FILES = {
    "system.json",
    "manifest.json",
    "config.json",
    "entities.json",
    "types.json",
    "collections.json",
    "filters.json",
    "pf2e-banner.png",
}
SYSTEM_DIRS = {
    "assets",
    "fonts",
    "forms",
    "icons",
    "images",
    "lang",
    "migrations",
    "scripts",
    "styles",
    "themes",
    "views",
}
GENERATED_FILES = {
    "manifest.json",
    "release-summary.json",
    "SHA256SUMS.txt",
}
CONFLICT_COPY = re.compile(
    r"^(?P<stem>.+) (?P<copy>(?:[2-9]|[1-9]\d+))(?P<suffix>\.[^.]+)$"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=REPO / "dist")
    parser.add_argument(
        "--test-shell",
        action="store_true",
        help="also build a temporary system with another id under dist/test for clean-install testing",
    )
    return parser.parse_args()


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def add_bytes(bundle: zipfile.ZipFile, name: str, content: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    bundle.writestr(info, content)


def visible_files(directory: Path) -> Iterable[Path]:
    for path in sorted(directory.rglob("*")):
        relative = path.relative_to(directory)
        if not path.is_file() or any(part.startswith(".") for part in relative.parts):
            continue
        if "__MACOSX" in relative.parts or "__pycache__" in relative.parts:
            continue
        yield path


def component_inventory() -> dict:
    return json.loads((REPO / "licenses/inventory.json").read_text(encoding="utf-8"))


def package_notices() -> list[str]:
    """Select the applicable notices only. Never ship review drafts or the inventory."""
    inventory = component_inventory()
    if not inventory:
        raise ValueError("Empty third-party inventory")
    files = {"COMMUNITY-USE-NOTICE.md", "ORC-NOTICE.md", "licenses/README.md"}
    for component, evidence in inventory.items():
        if not evidence["notices"]:
            raise ValueError(f"No license recorded for {component}")
        for filename in evidence["notices"]:
            if Path(filename).name != filename or not filename.endswith(".txt"):
                raise ValueError(f"Invalid license path for {component}: {filename}")
            files.add("licenses/" + filename)
    for name in sorted(files):
        if not (REPO / name).is_file() or not (REPO / name).read_bytes().strip():
            raise ValueError(f"Missing or empty package notice: {name}")
    return sorted(files)


def system_source_files() -> Iterable[tuple[Path, str]]:
    for name in package_notices():
        yield REPO / name, name

    for name in sorted(SYSTEM_FILES):
        path = REPO / name
        if path.is_file():
            yield path, name

    for directory_name in sorted(SYSTEM_DIRS):
        directory = REPO / directory_name
        if not directory.is_dir():
            continue
        for path in visible_files(directory):
            yield path, path.relative_to(REPO).as_posix()


def build_system(target: Path, metadata: dict | None = None) -> int:
    count = 0
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as bundle:
        for source, name in system_source_files():
            if metadata is not None and name == "manifest.json":
                continue
            if metadata is not None and name == "system.json":
                add_bytes(bundle, name, json_bytes(metadata))
            else:
                add_bytes(bundle, name, source.read_bytes())
            count += 1
    return count


def test_shell_metadata() -> dict:
    metadata = json.loads((REPO / "system.json").read_text(encoding="utf-8"))
    metadata.update(
        {
            "id": "codex-test-shell",
            "name": "Temporary Test System",
            "shortName": "Test Shell",
            "shortDescr": "Unload target for clean-install verification.",
            "descr": "Temporary local system used only while testing package replacement.",
            "version": "0.0.1",
        }
    )
    for key in ("package", "repository", "website"):
        metadata.pop(key, None)
    return metadata


def clear_owned_output(output: Path) -> None:
    for path in output.iterdir() if output.exists() else []:
        conflict = CONFLICT_COPY.match(path.name)
        canonical = (
            f"{conflict.group('stem')}{conflict.group('suffix')}"
            if conflict
            else ""
        )
        if path.is_file() and (
            path.suffix in {".system", ".module"}
            or path.name in GENERATED_FILES
            or canonical in GENERATED_FILES
        ):
            path.unlink()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    clear_owned_output(args.output)

    system_target = args.output / f"{SYSTEM_ID}.system"
    file_count = build_system(system_target)
    manifest = json.loads((REPO / "manifest.json").read_text(encoding="utf-8"))
    (args.output / "manifest.json").write_bytes(json_bytes(manifest))

    test_shell = None
    if args.test_shell:
        test_shell = args.output / "test" / "temporary-test-system.system"
        build_system(test_shell, test_shell_metadata())

    summary = {
        "system": system_target.name,
        "version": manifest["version"],
        "files": file_count,
        "bytes": system_target.stat().st_size,
        "testShellBuilt": test_shell is not None,
    }
    (args.output / "release-summary.json").write_bytes(json_bytes(summary))

    checksummed = [
        system_target,
        args.output / "manifest.json",
        args.output / "release-summary.json",
    ]
    checksum_text = "".join(f"{sha256(path)}  {path.name}\n" for path in checksummed)
    (args.output / "SHA256SUMS.txt").write_text(checksum_text, encoding="utf-8")

    print(json.dumps(summary, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
