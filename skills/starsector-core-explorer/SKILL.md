---
name: starsector-core-explorer
description: Explore and explain local Starsector vanilla core files, public API entries, data ids, and cross-file relationships. Use when working in `/mnt/e/Starsector` on Starsector modding tasks that need core-file research, vanilla examples, ids for hulls/weapons/systems/hullmods/factions/campaign data, API class lookup, or careful grounding before edits.
---

# Starsector Core Explorer

## Overview

Use this skill to ground Starsector modding answers in the local vanilla install before proposing code or data edits. Treat `starsector-core/` as the reference source and prefer exact file/id evidence over memory.

## Workflow

1. Confirm the workspace root is `/mnt/e/Starsector` or a directory containing `starsector-core/`.
2. Run the inventory helper when orientation is useful:

```bash
python3 skills/starsector-core-explorer/scripts/core_inventory.py .
```

3. Identify the relevant domain: hull, variant, weapon, projectile, ship system, hullmod, faction, campaign economy/rules, worldgen, skill/person data, graphics/sounds, or API class.
4. Read `references/core-file-map.md` for the relevant file family before making claims about where data lives.
5. Search narrowly with `rg` or the helper:

```bash
rg -n "<id-or-term>" starsector-core/data
python3 skills/starsector-core-explorer/scripts/core_inventory.py . --query "<id-or-term>"
python3 skills/starsector-core-explorer/scripts/core_inventory.py . --api "<ClassOrTerm>"
```

6. For a specific id, check all three layers when present:
   - Table row, such as `ship_data.csv`, `weapon_data.csv`, `ship_systems.csv`, or `hull_mods.csv`.
   - Spec file, such as `.ship`, `.skin`, `.variant`, `.wpn`, `.proj`, `.system`, or `.faction`.
   - Java/API behavior, such as hullmod scripts, ship system scripts, worldgen scripts, or API classes.
7. Report exact local file paths and ids before editing. If a file format is relaxed JSON-like, say so and avoid claiming strict JSON validity.

## Guardrails

- Do not edit `starsector-core/` unless the user explicitly asks to modify vanilla files.
- Prefer adding or changing files under `mods/<mod-folder>/`.
- Do not treat obfuscated runtime jars as the first source of truth. Use public API and vanilla data first.
- If `jar` or `unzip` are unavailable, inspect `.jar` and `.zip` files with Python `zipfile`.
- Keep findings concrete: quote paths, ids, class names, and the search command or helper output used.

## Resources

- `references/core-file-map.md`: local map of important vanilla directories, tables, spec files, and API jars.
- `scripts/core_inventory.py`: inventory, text search, and API entry lookup helper.
