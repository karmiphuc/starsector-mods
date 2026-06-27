# Starsector Mod Data Checks

Use this checklist for future `mods/<mod-folder>` work.

## Mod Structure

Common top-level mod files and directories:

- `mod_info.json`: required metadata and optional plugin/jar declarations.
- `data/`: data tables, specs, scripts, factions, missions, campaign files, hulls, variants, weapons, hullmods, and systems.
- `jars/`: compiled Java mod jars, when the mod uses compiled code.
- `graphics/` and `sounds/`: mod assets referenced by data specs.

## Metadata Checks

For `mod_info.json`, verify:

- Strict JSON parses.
- `id`, `name`, `version`, and `gameVersion` exist.
- `gameVersion` is intentional for this local install, currently `0.98a-RC8`.
- `jars` entries exist when declared.
- `modPlugin` names are fully qualified and likely present in source or jar when used.

## Data Relationship Checks

- New hull:
  - Add/verify `data/hulls/ship_data.csv` row.
  - Add/verify `data/hulls/<id>.ship`.
  - Add/verify variants under `data/variants/`.
  - Add faction availability in `.faction` files or blueprint/tag data if needed.
- New skin:
  - Add/verify `data/hulls/skins/<id>.skin`.
  - Check `baseHullId`, `skinHullId`, built-in mods/weapons, and removed slots.
- New weapon:
  - Add/verify `data/weapons/weapon_data.csv` row.
  - Add/verify `data/weapons/<id>.wpn`.
  - Add projectile specs under `data/weapons/proj/` when referenced.
  - Check sounds and sprites when graphics/sound changes are part of the task.
- New ship system:
  - Add/verify `data/shipsystems/ship_systems.csv` row.
  - Add/verify `data/shipsystems/<id>.system`.
  - Check `statsScript` and AI script names against Java source or jars.
- New hullmod:
  - Add/verify `data/hullmods/hull_mods.csv` row.
  - Check the `script` class exists in Java source or jar.
- New faction:
  - Add/verify `data/world/factions/factions.csv`.
  - Add/verify `data/world/factions/<id>.faction`.
  - Validate known hulls, variants, weapons, fighters, tags, ranks, doctrine, and relationships.

## Audit Command

Run:

```bash
python3 skills/starsector-mod-auditor/scripts/audit_mod.py mods/<mod-folder>
```

The script checks common ids against local vanilla data plus ids introduced in the target mod. It does not fully emulate Starsector's loader.

Current script coverage is strongest for `mod_info.json`, CSV parse sanity, and `.variant` hull, weapon, wing, hullmod, slot, and module references. Faction `.faction` lists such as `knownFighters` and `priorityFighters` are still checklist/manual coverage unless the task specifically adds parser support.

## Reporting Style

- Separate confirmed errors from warnings.
- Include exact file paths and ids.
- If the user is already manually editing files, report findings first and avoid broad cleanup unless asked.
