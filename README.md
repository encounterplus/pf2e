![Pathfinder 2E game system for Encounter+](pf2e-banner.png)

# Pathfinder 2E game system for Encounter+

Saharory and other community volunteers maintain this free, unofficial
game system independently of the Encounter+ app team. Paizo does not
publish, sponsor or endorse it. [Report a system issue](https://github.com/encounterplus/pf2e/issues)
or see the [Community Use notice](COMMUNITY-USE-NOTICE.md).

The `pf2e.system` download provides character and creature sheets, native
editors, views, scripts and migrations for the Remaster rules. It has
its own release and requires no paid Encounter+ features to install.

The system implements [rules for sheets and encounter calculations](ORC-NOTICE.md).
The compendium records for rules, creatures, spells, items, the GM
Operations Center and the Encounter XP Planner are in the
[Pathfinder 2E Remaster Content](https://github.com/encounterplus/pf2e-content)
module (`pf2e-content`).

## Installing

Install the system from **Settings → Package Manager → Systems**, or download
`pf2e.system` from the
[latest release](https://github.com/encounterplus/pf2e/releases/latest) and
import it with **Settings → Import**.

The system's package recommends the content module, so the system's screen in
the System Manager lists it under **Additional Content**, where it can be
installed and updated. Install it alongside the system: the combat status
menu, for example, lists the module's conditions and is empty without it.

*Rage of Elements* is OGL 1.0a content and is not in the content module. It is
maintained separately as its own module.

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
types, and its CI checks out this repository's `main` branch. A change here
can break them: run `python3 tools/check.py` in `pf2e-content` after changing
a form, view, type or the XP calculator.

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

The `recommends` entry in `manifest.json` points at the content module's
latest manifest, so it doesn't change between releases. When a release
changes the shape of content records, push `main` first, release a matching
`pf2e-content` version (its `systemVersion` set to this release), then push
this tag.

## Attribution

See the [rules credits](ORC-NOTICE.md), [third-party notices](licenses/README.md)
and [distribution review](LEGAL-REVIEW.md). For issues with the app itself,
contact [Encounter+ support](https://www.encounter.plus/support/).
