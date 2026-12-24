#!/usr/bin/env python3
"""Inventory exactly what the current packager reads, without writing a system."""

import csv
import json
import zipfile
from collections import Counter

from package_public_release import (
    REPO, add_bytes, component_inventory, json_bytes, sha256, system_source_files,
)

OUTPUT = REPO / "generated" / "license-review"


def review_reason(name):
    if name == "ORC-NOTICE.md":
        return "adapted rules notice"
    if name.startswith("licenses/"):
        return "third-party notice"
    if name == "pf2e-banner.png":
        return "banner and marks"
    if name.startswith("fonts/"):
        return "font permission"
    if name.startswith(("images/", "icons/")):
        return "art or icon provenance"
    if name in {"manifest.json", "system.json", "COMMUNITY-USE-NOTICE.md"}:
        return "branding and distribution basis"
    if name == "scripts/xp-calculator.js":
        return "code rights and encounter rules"
    return "project code or definitions"


def stage():
    files = {name: path for path, name in system_source_files()}
    receipts = component_inventory()
    missing = receipts.keys() - files.keys()
    if not receipts or missing:
        raise ValueError(f"Recheck the component inventory. Missing files: {sorted(missing)}")
    rows = []
    staged = {}
    for name, path in sorted(files.items()):
        digest = sha256(path)
        evidence = receipts.get(name)
        if evidence and evidence["sha256"] == digest:
            notices = evidence["notices"]
            for notice in notices:
                staged["licenses/" + notice] = files["licenses/" + notice]
            staged[name] = path
            reason = "matched"
        else:
            notices = []
            reason = "component changed" if evidence else review_reason(name)
        rows.append([name, digest, reason, ", ".join(notices)])

    summary = {
        "publication": "HOLD",
        "packagedFiles": len(files),
        "review": dict(Counter(row[2] for row in rows)),
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / "inventory.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["File", "SHA-256", "Review", "Notices"])
        writer.writerows(rows)
    # Deliberately omit the installer metadata, application code and all unaudited assets.
    with zipfile.ZipFile(OUTPUT / "components.zip", "w") as bundle:
        add_bytes(bundle, "REVIEW.json", json_bytes(summary))
        add_bytes(bundle, "licenses/README.md", files["licenses/README.md"].read_bytes())
        for name, source in sorted(staged.items()):
            add_bytes(bundle, name, source.read_bytes())
    return summary


if __name__ == "__main__":
    print(json.dumps(stage(), indent=2))
