# Starsector Workspace Instructions

## Project Context
- This workspace is a Starsector install and modding workspace at `/mnt/e/Starsector`.
- The local launcher log identifies the install as Starsector `0.98a-RC8`.
- There is no active Git repository here; treat the tree as a shared game install, not a normal source checkout.
- Prefer creating or editing mods under `mods/`. Do not edit `starsector-core/`, `jre/`, `saves/`, or `screenshots/` unless the user explicitly asks.

## Core Layout
- `starsector-core/` contains vanilla game data, public API jars, runtime jars, scripts, graphics, sounds, and logs.
- `starsector-core/data/` is the main vanilla data source for modding research:
  - `data/hulls/ship_data.csv`, `wing_data.csv`, `*.ship`, and `skins/*.skin` define hull stats, fighter wings, geometry, slots, sprites, and skins.
  - `data/variants/**/*.variant` defines ship loadouts, fighter wings, and station modules.
  - `data/weapons/weapon_data.csv`, `*.wpn`, and `proj/*.proj` define weapons and projectiles.
  - `data/shipsystems/ship_systems.csv`, `*.system`, and `scripts/**/*.java` define ship systems.
  - `data/hullmods/hull_mods.csv` and `*.java` define hullmod metadata and behavior.
  - `data/world/factions/` defines faction ids, doctrine, roles, known hulls/weapons/fighters, and ranks.
  - `data/campaign/` contains economy, industries, rules, procgen, terrain, abilities, commodities, and market data.
  - `data/scripts/world/` contains vanilla sector/system generation examples.
- `starsector-core/starfarer.api.zip` is the best source for public API `.java` references.
- `starsector-core/starfarer.api.jar` is useful for class/package inventory and compile-time references.
- `starsector-core/starfarer_obf.jar`, `fs.common_obf.jar`, and `fs.sound_obf.jar` are obfuscated runtime internals; inspect only when public API and vanilla data are insufficient.

## Project Skills
- For requests that ask to research vanilla files, locate ids, map data relationships, inspect the API, or explain how core files connect, read `skills/starsector-core-explorer/SKILL.md` first.
- For requests that ask to validate a mod folder, check loadouts, find broken ids, inspect `mod_info.json`, or compare mod data against vanilla, read `skills/starsector-mod-auditor/SKILL.md` first.
- The `.codex/` and `.agents/` directories are read-only in this workspace, so the local skills live in `skills/`.

## Working Rules
- Ground Starsector answers in local files before proposing edits. Use `rg` first, then targeted file reads.
- When researching an id, check the table row, the spec file, and any script/class that implements behavior.
- Starsector uses relaxed JSON-like formats in several data files, including comments, trailing commas, and unquoted keys. Do not assume Python `json` can parse every `.variant`, `.wpn`, `.system`, `.faction`, or `.skin` file.
- For API research, prefer `starfarer.api.zip`; use Python `zipfile` if `jar` or `unzip` is unavailable.
- Before changing mod data, identify the exact files and ids involved, then make narrow edits only in the requested mod.
- For verification, run the narrowest useful checks:
  - `python3 skills/starsector-core-explorer/scripts/core_inventory.py .`
  - `python3 skills/starsector-core-explorer/scripts/core_inventory.py . --query <text>`
  - `python3 skills/starsector-core-explorer/scripts/core_inventory.py . --api <ClassOrTerm>`
  - `python3 skills/starsector-mod-auditor/scripts/audit_mod.py mods/<mod-folder>`
- Running the game, launcher, or GUI tools requires user approval.
