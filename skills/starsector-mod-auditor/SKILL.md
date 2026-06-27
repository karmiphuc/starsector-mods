---
name: starsector-mod-auditor
description: Audit Starsector mod folders against local vanilla data and common data-reference mistakes. Use when working in `/mnt/e/Starsector` on a mod folder under `mods/` that needs `mod_info.json` checks, variant loadout validation, hull/weapon/hullmod/system id checks, CSV/JSON sanity checks, or conservative pre-edit/post-edit verification.
---

# Starsector Mod Auditor

## Overview

Use this skill to inspect a Starsector mod folder without guessing. It is intentionally conservative: it catches common reference and parse problems, then leaves game-loader-only behavior for in-game testing.

## Workflow

1. Identify the target mod directory under `mods/`. If the user has not named a mod and multiple candidates exist, ask.
2. Inspect current files before editing:

```bash
find mods/<mod-folder> -maxdepth 3 -type f | sort | sed -n '1,200p'
```

3. Run the auditor before and after non-trivial data edits:

```bash
python3 skills/starsector-mod-auditor/scripts/audit_mod.py mods/<mod-folder>
```

4. For failures, inspect the exact file and id. Compare against vanilla using `skills/starsector-core-explorer` when needed.
5. Make narrow edits only in the requested mod folder. Do not alter neighboring mods or vanilla files unless asked.
6. After edits, rerun the auditor and report remaining warnings separately from confirmed errors.

## What To Check

- `mod_info.json`: strict JSON parse, expected metadata fields, game version, jars, and mod plugin names.
- CSV files: parseability and headers, especially rows that introduce ids.
- `.variant` files: Starsector-relaxed parse, `variantId`, `hullId`, weapon ids, fighter wing ids, station module variant ids, hullmods, perma mods, s-mods, and weapon/module slot ids when hull slot data is available.
- `.ship`, `.skin`, `.wpn`, `.system`, and `.faction` files: Starsector relaxed JSON-like syntax is common, so use regex/id checks unless a strict parse is known to be safe.
- Assets and scripts: check referenced ids first; only chase file-path assets when the user is changing graphics, sounds, or sprites.

## Guardrails

- Do not treat a clean script audit as proof the game will load the mod. It is a narrow sanity check.
- Do not rewrite relaxed Starsector data files through a strict JSON formatter; that can destroy comments and accepted syntax.
- Preserve user edits. If a file is already being manually changed, report findings before broad cleanup.
- Keep validation local: compare against `starsector-core/` from this install, not online examples unless explicitly requested.

## Resources

- `references/mod-data-checks.md`: checklist for common Starsector mod data relationships.
- `scripts/audit_mod.py`: local vanilla-aware mod sanity checker.
