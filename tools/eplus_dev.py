#!/usr/bin/env python3
"""Fast, safe development commands for the Encounter+ PF2E system.

This tool intentionally never edits Encounter+'s database and never deletes
installed content. Definition files can be checksum-synced to the installed
system folder, after which the app's supported Reload System action picks them
up. Content modules still go through Encounter+'s importer.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any, Iterable

from package_public_release import component_inventory, package_notices


REPO = Path(__file__).resolve().parents[1]
DEFAULT_TARGET = (
    Path.home()
    / "Library/Containers/sk.qbit.tracker/Data/Documents/systems/pf2e"
)
SYSTEM_ID = "pf2e"
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
SYSTEM_FILES = {
    "system.json",
    "manifest.json",
    "config.json",
    "entities.json",
    "types.json",
    "collections.json",
    "filters.json",
}
SYSTEM_DIRS = {
    "assets",
    "fonts",
    "forms",
    "icons",
    "images",
    "lang",
    "scripts",
    "styles",
    "themes",
    "views",
}
COLLECTION_TITLES = {
    "actions": "Actions",
    "afflictions": "Afflictions",
    "ancestries": "Ancestries",
    "archetypes": "Archetypes",
    "backgrounds": "Backgrounds",
    "characters": "Characters",
    "classes": "Classes",
    "conditions": "Conditions & Effects",
    "creatures": "Creatures",
    "deities": "Deities",
    "domains": "Domains",
    "feats": "Feats",
    "gm-tools": "GM Tools",
    "hazards": "Hazards",
    "heritages": "Heritages",
    "items": "Items",
    "languages": "Languages",
    "rituals": "Rituals",
    "rules": "Rules",
    "spells": "Spells",
    "tables": "Tables",
    "traits": "Traits",
    "vehicles": "Vehicles",
}
LABEL_TO_COLLECTION = {
    "action": "actions",
    "affliction": "afflictions",
    "ancestry": "ancestries",
    "archetype": "archetypes",
    "background": "backgrounds",
    "character": "characters",
    "hero": "characters",
    "class": "classes",
    "condition": "conditions",
    "status-effect": "conditions",
    "creature": "creatures",
    "deity": "deities",
    "domain": "domains",
    "feat": "feats",
    "gm-tool": "gm-tools",
    "hazard": "hazards",
    "heritage": "heritages",
    "item": "items",
    "language": "languages",
    "ritual": "rituals",
    "rule": "rules",
    "spell": "spells",
    "table": "tables",
    "trait": "traits",
    "vehicle": "vehicles",
}

# Encounter+ uses separate enums for section containers and input fields.
# https://docs.encounter.plus/reference/schema/form-definition/
FORM_SECTION_TYPES = {"group", "list", "picker", "multiPicker", "dnd5eClassFeatures"}
FORM_FIELD_TYPES = {
    "number", "decimal", "toggle", "reference", "text", "textArea", "picker",
    "multiPicker", "colorPicker", "menu", "tags", "attributes", "modifiers",
    "list", "form", "hStack", "checkbox",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_json5(path: Path) -> Any:
    try:
        import json5  # type: ignore
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Missing development dependency 'json5'. Run: "
            "python3 -m pip install -r requirements-dev.txt"
        ) from exc
    return json5.loads(path.read_text(encoding="utf-8"), allow_duplicate_keys=False)


def validate_form_definition(definition: Any) -> list[str]:
    """Check native container/input types, including tabs and nested editors.

    JSON5 parsing alone cannot catch a valid field type used as a section.
    Standalone partials are checked by the same pass as top-level forms.
    """
    errors: list[str] = []

    def walk(node: Any, role: str, location: str) -> None:
        if not isinstance(node, dict):
            errors.append(f"{location or 'form'}: expected an object")
            return
        if role != "form":
            default = "group" if role == "section" else "text"
            kind = node.get("type") if node.get("type") is not None else default
            allowed = FORM_SECTION_TYPES if role == "section" else FORM_FIELD_TYPES
            if not isinstance(kind, str) or kind not in allowed:
                errors.append(f"{location}.type: invalid {role} type {kind!r}")

        children = (
            {"tabs": "form", "sections": "section"}
            if role == "form" else {"fields": "field"}
        )
        for key, child_role in children.items():
            value = node.get(key)
            if value is None:
                continue
            child_path = f"{location}.{key}" if location else key
            if not isinstance(value, list):
                errors.append(f"{child_path}: expected an array")
                continue
            for index, child in enumerate(value):
                walk(child, child_role, f"{child_path}[{index}]")
        if role != "form" and node.get("form") is not None:
            walk(node["form"], "form", f"{location}.form")

    walk(definition, "form", "")
    return errors


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def definition_files() -> list[Path]:
    files = [REPO / name for name in sorted(SYSTEM_FILES) if name.endswith(".json")]
    for directory in sorted(SYSTEM_DIRS):
        root = REPO / directory
        if root.is_dir():
            files.extend(sorted(root.rglob("*.json")))
    return files


def sync_files() -> list[Path]:
    files = [REPO / name for name in sorted(SYSTEM_FILES) if (REPO / name).is_file()]
    files.extend(REPO / name for name in package_notices())
    for directory in sorted(SYSTEM_DIRS):
        root = REPO / directory
        if not root.is_dir():
            continue
        files.extend(
            path
            for path in sorted(root.rglob("*"))
            if path.is_file()
            and not any(part.startswith(".") for part in path.relative_to(REPO).parts)
            and "__pycache__" not in path.parts
        )
    return files


def run_node_tests() -> tuple[bool, str]:
    node = os.environ.get("NODE") or shutil.which("node")
    tests = sorted((REPO / "tests").glob("*.test.cjs"))
    if not node:
        return False, "Node.js is required for the system UI regression suite"
    result = subprocess.run(
        [node, "--test", *(str(path) for path in tests)],
        cwd=REPO,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.returncode == 0:
        return True, f"Validated {len(tests)} system UI regression files"
    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    failure = next(
        (
            line
            for line in reversed(lines)
            if (line.startswith("✖") or line.startswith("not ok"))
            and "failing tests:" not in line.casefold()
        ),
        None,
    )
    return False, failure or (lines[-1] if lines else "system UI regressions failed")


def validate_project() -> dict[str, Any]:
    errors: list[str] = []
    parsed = 0
    for path in definition_files():
        try:
            definition = load_json5(path)
            parsed += 1
            if path.is_relative_to(REPO / "forms"):
                errors.extend(
                    f"{path.relative_to(REPO)}: {error}"
                    for error in validate_form_definition(definition)
                )
        except Exception as exc:  # decoder messages are the useful result here
            errors.append(f"{path.relative_to(REPO)}: {exc}")

    try:
        system = load_json5(REPO / "system.json")
        manifest = load_json(REPO / "manifest.json")
        for field in ("id", "name", "version"):
            if not system.get(field):
                errors.append(f"system.json: missing {field}")
        for field in ("id", "name", "type", "version", "download"):
            if not manifest.get(field):
                errors.append(f"manifest.json: missing {field}")
        if system.get("id") != SYSTEM_ID or manifest.get("id") != SYSTEM_ID:
            errors.append(f"system and package ids must both be {SYSTEM_ID}")
        if manifest.get("type") != "system":
            errors.append("manifest.json: type must be system")
        if system.get("version") != manifest.get("version"):
            errors.append("system.json and manifest.json versions differ")
        if not SEMVER.match(str(system.get("version") or "")):
            errors.append("system.json: version is not semantic versioning")
        if not str(system.get("package") or "").endswith("/manifest.json"):
            errors.append("system.json: package must point at the latest manifest")
        if not str(manifest.get("download") or "").endswith(f"/{SYSTEM_ID}.system"):
            errors.append(f"manifest.json: download must point at {SYSTEM_ID}.system")

        entities = load_json5(REPO / "entities.json")
        names: set[str] = set()
        labels: set[str] = set()
        collections: set[str] = set()
        for index, entity in enumerate(entities):
            name = str(entity.get("name") or "")
            label = str(entity.get("label") or "")
            collection = str((entity.get("collection") or {}).get("label") or "")
            if not name or not label or not collection:
                errors.append(f"entities.json[{index}]: missing name, label, or collection")
            if name in names or label in labels or collection in collections:
                errors.append(f"entities.json[{index}]: duplicate entity identifier")
            names.add(name)
            labels.add(label)
            collections.add(collection)
    except Exception as exc:
        errors.append(f"metadata validation: {exc}")

    validators: dict[str, str] = {}
    ok, message = run_node_tests()
    validators["system-ui-regressions"] = message
    if not ok:
        errors.append(f"system-ui-regressions: {message}")

    return {
        "ok": not errors,
        "definitionFiles": parsed,
        "validators": validators,
        "errors": errors,
    }


def git_changes() -> list[str]:
    commands = (
        ["git", "diff", "--name-only", "HEAD"],
        ["git", "ls-files", "--others", "--exclude-standard"],
    )
    paths: set[str] = set()
    for command in commands:
        result = subprocess.run(
            command,
            cwd=REPO,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        paths.update(line for line in result.stdout.splitlines() if line)
    return sorted(paths)


def impacted_collections(paths: Iterable[str]) -> list[str]:
    impacted: set[str] = set()
    all_collections = False
    for value in paths:
        path = Path(value)
        if path.name in {"manifest.json", "system.json"}:
            impacted.add("System package details")
            continue
        if path.parts and path.parts[0] in {"styles", "themes", "scripts"}:
            all_collections = True
            continue
        if path.name in {
            "config.json",
            "entities.json",
            "types.json",
            "collections.json",
            "filters.json",
        }:
            all_collections = True
            continue
        if path.parts and path.parts[0] in {"forms", "views"}:
            if "partials" in path.parts:
                all_collections = True
                continue
            label = path.stem.removesuffix("-compact")
            collection = LABEL_TO_COLLECTION.get(label)
            if collection:
                impacted.add(collection)
            continue
    if all_collections:
        return ["All compendium views"]
    return [COLLECTION_TITLES.get(name, name) for name in sorted(impacted)]


def sync_status(target: Path) -> dict[str, Any]:
    changed: list[str] = []
    missing: list[str] = []
    same = 0
    for source in sync_files():
        relative = source.relative_to(REPO)
        destination = target / relative
        if not destination.is_file():
            missing.append(relative.as_posix())
        elif sha256(source) != sha256(destination):
            changed.append(relative.as_posix())
        else:
            same += 1
    candidates = sorted(changed + missing)
    return {
        "target": str(target),
        "changed": sorted(changed),
        "missing": sorted(missing),
        "unchanged": same,
        "uiTargets": impacted_collections(candidates),
    }


def verify_target(target: Path) -> None:
    if not target.is_dir():
        raise RuntimeError(f"installed system folder not found: {target}")
    installed = load_json5(target / "system.json")
    if installed.get("id") != SYSTEM_ID:
        raise RuntimeError(f"refusing to sync into a different system: {target}")


def sync_system(target: Path, apply: bool) -> dict[str, Any]:
    check = validate_project()
    if not check["ok"]:
        return {"ok": False, "applied": False, "errors": check["errors"]}
    verify_target(target)
    status = sync_status(target)
    copied: list[str] = []
    if apply:
        for relative in status["changed"] + status["missing"]:
            source = REPO / relative
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            copied.append(relative)
    return {
        "ok": True,
        "applied": apply,
        "copied": sorted(copied),
        "pending": [] if apply else sorted(status["changed"] + status["missing"]),
        "unchanged": status["unchanged"],
        "uiTargets": status["uiTargets"],
        "note": "No files are ever deleted by sync-system.",
    }


def clean_zip_names(names: Iterable[str]) -> list[str]:
    return sorted(
        name
        for name in names
        if "__MACOSX" in Path(name).parts
        or any(part.startswith("._") for part in Path(name).parts)
        or Path(name).name == ".DS_Store"
    )


def inspect_release(dist: Path) -> dict[str, Any]:
    """Check the release archive holds the system definitions and no content.

    Rules content ships in the pf2e-content module; a collection file in the
    system archive would install records twice.
    """
    errors: list[str] = []
    system_path = dist / f"{SYSTEM_ID}.system"
    for path in (system_path, dist / "manifest.json", dist / "release-summary.json", dist / "SHA256SUMS.txt"):
        if not path.is_file():
            errors.append(f"missing release file: {path.name}")

    file_count = 0
    if system_path.is_file():
        with zipfile.ZipFile(system_path) as bundle:
            names = set(bundle.namelist())
            file_count = len(names)
            junk = clean_zip_names(names)
            if junk:
                errors.append(f"system archive contains macOS junk: {junk[:3]}")
            for required_name in ("system.json", "manifest.json"):
                if required_name not in names:
                    errors.append(f"system archive missing {required_name}")
            try:
                for name in package_notices():
                    if name not in names or bundle.read(name) != (REPO / name).read_bytes():
                        errors.append(f"missing or changed package notice: {name}")
                for name, evidence in component_inventory().items():
                    if name not in names or hashlib.sha256(bundle.read(name)).hexdigest() != evidence["sha256"]:
                        errors.append(f"check license for missing or changed component: {name}")
            except (OSError, ValueError) as exc:
                errors.append(str(exc))
            if "module.json" in names:
                errors.append("system archive contains module installer metadata")
            content = sorted(
                name for name in names
                if name in {f"{label}.json" for label in COLLECTION_TITLES}
                or name in {"pages.json", "groups.json"}
            )
            if content:
                errors.append(f"system archive contains content collections: {content[:5]}")
            if "system.json" in names:
                packaged = json.loads(bundle.read("system.json"))
                manifest = load_json(dist / "manifest.json") if (dist / "manifest.json").is_file() else {}
                if packaged.get("id") != SYSTEM_ID:
                    errors.append(f"packaged system id is {packaged.get('id')!r}, expected {SYSTEM_ID}")
                if manifest and packaged.get("version") != manifest.get("version"):
                    errors.append("packaged system.json and manifest.json versions differ")

    return {
        "ok": not errors,
        "files": file_count,
        "systemBytes": system_path.stat().st_size if system_path.is_file() else 0,
        "errors": errors,
    }


def emit(result: dict[str, Any], compact: bool) -> None:
    if compact:
        print(json.dumps(result, separators=(",", ":"), ensure_ascii=False))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)

    check = commands.add_parser("check", help="run local syntax, metadata, and license checks")
    check.add_argument("--json", action="store_true", help="emit one compact JSON line")

    status = commands.add_parser("status", help="show changed files and targeted UI checks")
    status.add_argument("--target", type=Path, default=DEFAULT_TARGET)
    status.add_argument("--json", action="store_true", help="emit one compact JSON line")

    sync = commands.add_parser("sync-system", help="checksum-sync system definition files")
    sync.add_argument("--target", type=Path, default=DEFAULT_TARGET)
    sync.add_argument("--apply", action="store_true", help="copy files; default is dry-run")
    sync.add_argument("--json", action="store_true", help="emit one compact JSON line")

    inspect = commands.add_parser("inspect-release", help="inspect generated release archives")
    inspect.add_argument("--dist", type=Path, default=REPO / "dist")
    inspect.add_argument("--json", action="store_true", help="emit one compact JSON line")
    return root


def main() -> int:
    args = parser().parse_args()
    if args.command == "check":
        result = validate_project()
    elif args.command == "status":
        verify_target(args.target)
        changes = git_changes()
        result = {
            "ok": True,
            "gitChanges": changes,
            "gitUiTargets": impacted_collections(changes),
            "sync": sync_status(args.target),
        }
    elif args.command == "sync-system":
        result = sync_system(args.target, args.apply)
    else:
        result = inspect_release(args.dist)
    emit(result, args.json)
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
