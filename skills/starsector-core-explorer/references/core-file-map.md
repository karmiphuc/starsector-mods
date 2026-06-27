# Starsector Core File Map

Use this map for `/mnt/e/Starsector` before making Starsector modding claims. It reflects the local install inspected during initialization.

## Install Baseline

- Version observed in `starsector-core/starsector.log`: `Starsector 0.98a-RC8`.
- Runtime path in log: `E:\Starsector\starsector-core`.
- Bundled Java: `jre/`, log reports Java `17.0.10`.
- Mods live under `mods/`; this directory was empty at initialization.

## Core Jars

- `starsector-core/starfarer.api.zip`: public API source files. Prefer this for exact method/class signatures.
- `starsector-core/starfarer.api.jar`: API and implementation classes, useful for package/class inventory.
- `starsector-core/starfarer_obf.jar`: obfuscated runtime classes. Use only as a fallback.
- `starsector-core/fs.common_obf.jar` and `fs.sound_obf.jar`: common/sound runtime internals.
- If `jar` and `unzip` are missing, use Python `zipfile` or `scripts/core_inventory.py --api`.

## Data Families

| Domain | Primary files | Notes |
| --- | --- | --- |
| Global config | `data/config/settings.json`, `sounds.json`, `custom_entities.json`, `engine_styles.json`, `hull_styles.json`, `planets.json`, `tag_data.json` | Global ids, tags, visuals, sounds, and entity specs. |
| Hulls and wings | `data/hulls/ship_data.csv`, `data/hulls/wing_data.csv`, `data/hulls/*.ship`, `data/hulls/skins/*.skin` | CSVs have ship and fighter wing stats; `.ship` has slots, bounds, sprites; `.skin` adds skin ids and overrides. |
| Variants | `data/variants/**/*.variant` | Loadouts refer to hull/skin ids, weapon ids, slot ids, fighter wing ids, station module variant ids, hullmods, and s-mods. |
| Weapons | `data/weapons/weapon_data.csv`, `data/weapons/*.wpn`, `data/weapons/proj/*.proj` | CSV has weapon stats; `.wpn` links sprites, sounds, and projectile ids. |
| Ship systems | `data/shipsystems/ship_systems.csv`, `data/shipsystems/*.system`, `data/shipsystems/scripts/**/*.java` | CSV/spec data plus stat and AI scripts. |
| Hullmods | `data/hullmods/hull_mods.csv`, `data/hullmods/*.java` | CSV metadata points at behavior scripts/classes. |
| Factions | `data/world/factions/factions.csv`, `data/world/factions/*.faction`, defaults JSON files | Doctrine, roles, known ships/weapons/fighters, ranks, relation defaults. |
| Campaign data | `data/campaign/*.csv`, `data/campaign/*.json`, `data/campaign/econ/*.json`, `data/campaign/procgen/*.csv` | Economy, commodities, industries, market conditions, abilities, rules, procgen. |
| Worldgen scripts | `data/scripts/world/**/*.java` | Vanilla sector and system generation examples. |
| Characters | `data/characters/*.csv`, `data/characters/skills/*.skill`, `skill_data.csv` | Names, personalities, skills, aptitudes. |
| Codex/text | `data/codex/*.txt`, `data/codex/text_codex_entries.csv`, `data/strings/*` | UI text, descriptions, tips, names. |
| Assets | `graphics/`, `sounds/` | Referenced by data specs; do not move or rename vanilla assets. |

## Search Recipes

Start with exact id searches:

```bash
rg -n '"wolf"|wolf' starsector-core/data/hulls starsector-core/data/variants
rg -n '"heavyblaster"|heavyblaster' starsector-core/data/weapons starsector-core/data/variants
rg -n '"fluxdistributor"|fluxdistributor' starsector-core/data/hullmods starsector-core/data/variants
```

Use the helper for broad orientation:

```bash
python3 skills/starsector-core-explorer/scripts/core_inventory.py .
python3 skills/starsector-core-explorer/scripts/core_inventory.py . --query "wolf_Assault"
python3 skills/starsector-core-explorer/scripts/core_inventory.py . --api "CampaignFleetAPI"
```

When researching behavior, follow this order:

1. Data table row.
2. Spec file.
3. Vanilla Java example.
4. Public API source.
5. Obfuscated runtime classes only if all of the above are insufficient.

## Format Notes

- Many Starsector data files are JSON-like but not strict JSON. Comments, trailing commas, unquoted keys, and symbolic constants appear in vanilla files.
- Some `.variant` files in this local install are not strict JSON; do not assume Python `json` can parse or safely reformat them.
- Avoid automatic formatting that removes comments or rewrites file ordering unless the user asks.
