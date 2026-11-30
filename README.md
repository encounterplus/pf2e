# Pathfinder 2E game system for Encounter+

The Pathfinder Second Edition Remaster game system (`pf2e`) for Encounter+:
entity and type definitions, character and creature sheets, native editors,
views, styles, scripts and migrations.

The system contains no rules content. Rules, creatures, spells, items, the GM
Operations Center and the Encounter XP Planner are in the
[pf2e-content](https://github.com/encounterplus/pf2e-content) module. The
system's combat status menu, for example, lists the module's conditions, so
install the module alongside the system. *Rage of Elements* (OGL 1.0a) is
distributed separately as its own module.

## Features

- Four-tab creature and character editors with structured skills/Lore, Recall
  Knowledge, senses, inventory references, attacks, abilities, and spellcasting.
- Editable item categories, craft requirements, additional details, activations,
  and variants, with corresponding native previews and statblocks.
- Variable-action spell casting, printed casting/range/defense/duration fields,
  map area templates, and native timed, turn-relative, or manual token effects.
- Editable hazard, vehicle, deity, and ritual mechanics with internal rule links.

## Build and check

Use Python 3.12+ and Node.js 22+:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python tools/eplus_dev.py check --json
.venv/bin/python tools/package_public_release.py
.venv/bin/python tools/eplus_dev.py inspect-release --json
```

The check parses every definition, validates form types and metadata, and
runs the Node regression tests in `tests/`. The builder produces
`dist/pf2e.system`, a manifest, a summary and checksums. `inspect-release`
fails if the archive contains any content collection. CI runs the same steps.

The content module's contract tests read this system's forms, views and
types, so a change here can break them: run `python3 tools/check.py` in
`pf2e-content` after changing a form, view, type or the XP calculator.

## Release

Pushing a `major.minor.patch` tag (no `v` prefix) runs the Release workflow. It
checks that the tag matches the versions in `system.json` and `manifest.json`
and the download URL, runs the checks above, builds the package, and publishes
`pf2e.system`, `manifest.json` and `SHA256SUMS.txt` as a GitHub release.

```sh
tools/bump-version.sh 0.9.5 --tag
git push origin main && git push origin 0.9.5
```

To rebuild a release for an existing tag, run the workflow by hand from the
Actions tab.

## Attribution

See [COMMUNITY-USE-NOTICE.md](COMMUNITY-USE-NOTICE.md) and
[LEGAL-REVIEW.md](LEGAL-REVIEW.md). The Remaster implementation was
contributed by Saharory and contributors.
