# Pathfinder 2E Remaster for Encounter+

Play Pathfinder Second Edition Remaster in Encounter+ with editable character
sheets and statblocks, a searchable compendium, and GM tools you can open
during a session.

## Install

1. Download [`pf2e-remaster.system`](https://github.com/Saharory/pf2e_remasterd/releases/download/v0.9.02/pf2e-remaster.system).
2. In Encounter+, open **Settings → Import** and select the downloaded file.
3. Open **Settings → Systems** and select **Pathfinder 2E Remaster**.

## Features

- **Characters and creatures.** Edit skills and Lore, senses, inventory,
  attacks, abilities, and spellcasting in structured sheets. Creature
  statblocks include Recall Knowledge and links to related rules and spells.
- **Spells and token effects.** Record variable casting actions, range, defense,
  and duration. Place map templates for supported spells and configure token
  effects to expire on a timer, at a turn boundary, or when removed manually.
- **Items and other statblocks.** Edit item categories, crafting requirements,
  activations, and variants. Hazards, vehicles, deities, and rituals have
  dedicated editors and links to related rules.
- **Compendium and tables.** Look up creatures, spells, items, feats, conditions,
  and rules in the library. Use 24 reference tables for topics such as DCs,
  creature building, and treasure, or roll directly from 30 native roll tables.
- **GM tools.** Use the **PF2E Operations Center** for quick rules lookups and
  the **Encounter XP Planner** to calculate party budgets and XP, account for
  weak or elite creatures and hazards, and open Encounter+'s XP award screen.

## Open the Operations Center during play

In **Library → System → Content → PF2E Operations Center**, open the home page
named **PF2E Operations Center** and tap its bookmark icon. It will then be
available from **Bookmarks** on the game screen.

## Build and check

Use Python 3.12+ and Node.js 22+.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python tools/eplus_dev.py check --json
.venv/bin/python tools/package_public_release.py
.venv/bin/python tools/eplus_dev.py inspect-release --json
```

The build creates `dist/pf2e-remaster.system` from the checked-in compendium
packs. Converters and source catalogs live under `tools/`. Full compendium
regeneration uses the source tree supplied with `--source` (default
`../structured-modules`).

## Licensing and attribution

ORC content and the OGL material from *Rage of Elements* carry separate notices.
See the [content license map](CONTENT-LICENSES.md), the
[Community Use notice](COMMUNITY-USE-NOTICE.md), and the source notices in
[`compendium/`](compendium/).
