#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ID_LINE_RE = re.compile(r'(?m)^\s*"?id"?\s*:\s*"?([A-Za-z0-9_.-]+)"?')
HULL_ID_RE = re.compile(r'(?m)^\s*"hullId"\s*:\s*"([^"]+)"')
SKIN_ID_RE = re.compile(r'(?m)^\s*"skinHullId"\s*:\s*"([^"]+)"')


@dataclass
class Finding:
    level: str
    path: Path
    message: str


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def strip_json_comments(text: str) -> str:
    result: list[str] = []
    in_string = False
    escaped = False
    i = 0
    while i < len(text):
        char = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""

        if in_string:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            i += 1
            continue

        if char == '"':
            in_string = True
            result.append(char)
            i += 1
            continue
        if char == "#":
            while i < len(text) and text[i] not in "\r\n":
                i += 1
            continue
        if char == "/" and nxt == "/":
            i += 2
            while i < len(text) and text[i] not in "\r\n":
                i += 1
            continue
        if char == "/" and nxt == "*":
            i += 2
            while i + 1 < len(text) and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            continue

        result.append(char)
        i += 1

    return "".join(result)


def remove_trailing_commas(text: str) -> str:
    result: list[str] = []
    in_string = False
    escaped = False
    i = 0
    while i < len(text):
        char = text[i]

        if in_string:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            i += 1
            continue

        if char == '"':
            in_string = True
            result.append(char)
            i += 1
            continue

        if char == ",":
            j = i + 1
            while j < len(text) and text[j].isspace():
                j += 1
            if j < len(text) and text[j] in "]}":
                i += 1
                continue

        result.append(char)
        i += 1

    return "".join(result)


def load_relaxed_json(path: Path, findings: list[Finding] | None = None) -> object | None:
    try:
        raw = read_text(path)
        return json.loads(raw)
    except json.JSONDecodeError as strict_exc:
        try:
            relaxed = remove_trailing_commas(strip_json_comments(raw))
            return json.loads(relaxed)
        except json.JSONDecodeError as relaxed_exc:
            if findings is not None:
                findings.append(
                    Finding(
                        "ERROR",
                        path,
                        "Starsector-relaxed parse failed after strict JSON failed: "
                        f"{relaxed_exc.msg} at line {relaxed_exc.lineno} col {relaxed_exc.colno}; "
                        f"strict error was {strict_exc.msg} at line {strict_exc.lineno} col {strict_exc.colno}",
                    )
                )
    except OSError as exc:
        if findings is not None:
            findings.append(Finding("ERROR", path, f"could not read file: {exc}"))
    return None


def resolve_root(mod_path: Path, root_arg: str | None) -> Path:
    if root_arg:
        root = Path(root_arg).resolve()
    else:
        resolved = mod_path.resolve()
        root = resolved
        for parent in [resolved, *resolved.parents]:
            if (parent / "starsector-core").is_dir():
                root = parent
                break
    if not (root / "starsector-core").is_dir():
        raise SystemExit("Could not find starsector-core. Pass --root /path/to/Starsector.")
    return root


def csv_ids(path: Path, column: str = "id") -> set[str]:
    ids: set[str] = set()
    if not path.exists():
        return ids
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            value = (row.get(column) or "").strip()
            if value and not value.startswith("#"):
                ids.add(value)
    return ids


def first_csv_column_ids(path: Path) -> set[str]:
    ids: set[str] = set()
    if not path.exists():
        return ids
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        for row in reader:
            if row and row[0].strip() and not row[0].strip().startswith("#"):
                ids.add(row[0].strip())
    return ids


def regex_ids(paths: list[Path], regex: re.Pattern[str]) -> set[str]:
    ids: set[str] = set()
    for path in paths:
        try:
            match = regex.search(read_text(path))
        except OSError:
            continue
        if match:
            ids.add(match.group(1))
    return ids


def variant_ids(paths: list[Path]) -> set[str]:
    ids: set[str] = set()
    for path in paths:
        data = load_relaxed_json(path)
        if isinstance(data, dict) and isinstance(data.get("variantId"), str):
            ids.add(data["variantId"])
        else:
            ids.add(path.stem)
    return ids


def build_ids(root: Path, mod_path: Path) -> dict[str, set[str]]:
    core_data = root / "starsector-core" / "data"
    mod_data = mod_path / "data"

    ship_ids = set()
    ship_ids |= csv_ids(core_data / "hulls" / "ship_data.csv")
    ship_ids |= csv_ids(mod_data / "hulls" / "ship_data.csv")
    ship_ids |= regex_ids(list((core_data / "hulls").glob("*.ship")), HULL_ID_RE)
    ship_ids |= regex_ids(list((mod_data / "hulls").glob("*.ship")), HULL_ID_RE)
    ship_ids |= regex_ids(list((core_data / "hulls" / "skins").glob("*.skin")), SKIN_ID_RE)
    ship_ids |= regex_ids(list((mod_data / "hulls" / "skins").glob("*.skin")), SKIN_ID_RE)

    weapon_ids = set()
    weapon_ids |= csv_ids(core_data / "weapons" / "weapon_data.csv")
    weapon_ids |= csv_ids(mod_data / "weapons" / "weapon_data.csv")
    weapon_ids |= regex_ids(list((core_data / "weapons").glob("*.wpn")), ID_LINE_RE)
    weapon_ids |= regex_ids(list((mod_data / "weapons").glob("*.wpn")), ID_LINE_RE)

    hullmod_ids = set()
    hullmod_ids |= csv_ids(core_data / "hullmods" / "hull_mods.csv")
    hullmod_ids |= csv_ids(mod_data / "hullmods" / "hull_mods.csv")

    wing_ids = set()
    wing_ids |= csv_ids(core_data / "hulls" / "wing_data.csv")
    wing_ids |= csv_ids(mod_data / "hulls" / "wing_data.csv")

    variant_id_set = set()
    variant_id_set |= variant_ids(list((core_data / "variants").rglob("*.variant")))
    variant_id_set |= variant_ids(list((mod_data / "variants").rglob("*.variant")))

    system_ids = set()
    system_ids |= csv_ids(core_data / "shipsystems" / "ship_systems.csv")
    system_ids |= csv_ids(mod_data / "shipsystems" / "ship_systems.csv")
    system_ids |= regex_ids(list((core_data / "shipsystems").glob("*.system")), ID_LINE_RE)
    system_ids |= regex_ids(list((mod_data / "shipsystems").glob("*.system")), ID_LINE_RE)

    faction_ids = set()
    faction_ids |= first_csv_column_ids(core_data / "world" / "factions" / "factions.csv")
    faction_ids |= first_csv_column_ids(mod_data / "world" / "factions" / "factions.csv")
    faction_ids |= regex_ids(list((core_data / "world" / "factions").glob("*.faction")), ID_LINE_RE)
    faction_ids |= regex_ids(list((mod_data / "world" / "factions").glob("*.faction")), ID_LINE_RE)

    return {
        "ship": ship_ids,
        "weapon": weapon_ids,
        "hullmod": hullmod_ids,
        "wing": wing_ids,
        "variant": variant_id_set,
        "system": system_ids,
        "faction": faction_ids,
    }


def load_json(path: Path, findings: list[Finding]) -> object | None:
    try:
        return json.loads(read_text(path))
    except json.JSONDecodeError as exc:
        findings.append(Finding("ERROR", path, f"strict JSON parse failed: {exc.msg} at line {exc.lineno} col {exc.colno}"))
    except OSError as exc:
        findings.append(Finding("ERROR", path, f"could not read file: {exc}"))
    return None


def parse_csv_files(mod_path: Path, findings: list[Finding]) -> None:
    data_dir = mod_path / "data"
    if not data_dir.exists():
        return
    for path in sorted(data_dir.rglob("*.csv")):
        try:
            with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
                reader = csv.reader(handle)
                header = next(reader, None)
                if not header:
                    findings.append(Finding("WARN", path, "CSV is empty"))
                    continue
                for _ in reader:
                    pass
        except csv.Error as exc:
            findings.append(Finding("ERROR", path, f"CSV parse failed: {exc}"))
        except OSError as exc:
            findings.append(Finding("ERROR", path, f"could not read CSV: {exc}"))


def collect_hull_slots(root: Path, mod_path: Path) -> dict[str, set[str]]:
    slots: dict[str, set[str]] = {}
    for base in [root / "starsector-core" / "data" / "hulls", mod_path / "data" / "hulls"]:
        for path in sorted(base.glob("*.ship")):
            data = load_relaxed_json(path)
            if not isinstance(data, dict):
                continue
            hull_id = data.get("hullId")
            weapon_slots = data.get("weaponSlots", [])
            if isinstance(hull_id, str) and isinstance(weapon_slots, list):
                slot_ids = {slot.get("id") for slot in weapon_slots if isinstance(slot, dict) and isinstance(slot.get("id"), str)}
                slots[hull_id] = slot_ids
    return slots


def local_game_version(root: Path) -> str:
    log = root / "starsector-core" / "starsector.log"
    if not log.exists():
        return "unknown"
    for line in read_text(log).splitlines():
        match = re.search(r"Starting Starsector\s+(.+?)\s+launcher", line)
        if match:
            return match.group(1)
    return "unknown"


def check_mod_info(mod_path: Path, root: Path, findings: list[Finding]) -> None:
    path = mod_path / "mod_info.json"
    if not path.exists():
        findings.append(Finding("ERROR", path, "missing mod_info.json"))
        return
    data = load_json(path, findings)
    if not isinstance(data, dict):
        return
    for key in ["id", "name", "version", "gameVersion"]:
        if not data.get(key):
            findings.append(Finding("WARN", path, f"missing or empty `{key}`"))
    local_version = local_game_version(root)
    game_version = data.get("gameVersion")
    if isinstance(game_version, str) and local_version != "unknown" and game_version != local_version:
        findings.append(Finding("WARN", path, f"gameVersion is `{game_version}`, local install is `{local_version}`"))
    jars = data.get("jars", [])
    if isinstance(jars, list):
        for jar in jars:
            if isinstance(jar, str) and not (mod_path / jar).exists():
                findings.append(Finding("ERROR", path, f"declared jar does not exist: {jar}"))


def check_variants(mod_path: Path, ids: dict[str, set[str]], hull_slots: dict[str, set[str]], findings: list[Finding]) -> None:
    variants_dir = mod_path / "data" / "variants"
    if not variants_dir.exists():
        return
    for path in sorted(variants_dir.rglob("*.variant")):
        data = load_relaxed_json(path, findings)
        if not isinstance(data, dict):
            continue

        variant_id = data.get("variantId")
        if isinstance(variant_id, str) and variant_id != path.stem:
            findings.append(Finding("WARN", path, f"variantId `{variant_id}` does not match file stem `{path.stem}`"))

        hull_id = data.get("hullId")
        if not isinstance(hull_id, str):
            findings.append(Finding("ERROR", path, "missing string hullId"))
        elif hull_id not in ids["ship"]:
            findings.append(Finding("ERROR", path, f"unknown hullId `{hull_id}`"))

        known_slots = hull_slots.get(hull_id, set()) if isinstance(hull_id, str) else set()

        for field in ["mods", "hullMods", "permaMods", "sMods"]:
            values = data.get(field, [])
            if not isinstance(values, list):
                findings.append(Finding("ERROR", path, f"{field} is not a list"))
                continue
            for value in values:
                if isinstance(value, str) and value not in ids["hullmod"]:
                    findings.append(Finding("ERROR", path, f"unknown hullmod `{value}` in {field}"))

        wings = data.get("wings", [])
        if not isinstance(wings, list):
            findings.append(Finding("ERROR", path, "wings is not a list"))
        else:
            for value in wings:
                if isinstance(value, str) and value not in ids["wing"]:
                    findings.append(Finding("ERROR", path, f"unknown wing id `{value}` in wings"))

        groups = data.get("weaponGroups", [])
        if not isinstance(groups, list):
            findings.append(Finding("ERROR", path, "weaponGroups is not a list"))
        else:
            for index, group in enumerate(groups):
                if not isinstance(group, dict):
                    findings.append(Finding("ERROR", path, f"weaponGroups[{index}] is not an object"))
                    continue
                weapons = group.get("weapons", {})
                if not isinstance(weapons, dict):
                    findings.append(Finding("ERROR", path, f"weaponGroups[{index}].weapons is not an object"))
                    continue
                for slot_id, weapon_id in weapons.items():
                    if isinstance(slot_id, str) and known_slots and slot_id not in known_slots:
                        findings.append(Finding("ERROR", path, f"slot `{slot_id}` is not present on hull `{hull_id}`"))
                    if isinstance(weapon_id, str) and weapon_id not in ids["weapon"]:
                        findings.append(Finding("ERROR", path, f"unknown weapon id `{weapon_id}` in slot `{slot_id}`"))

        modules = data.get("modules", {})
        module_entries: list[tuple[object, object]] = []
        if isinstance(modules, dict):
            module_entries = list(modules.items())
        elif isinstance(modules, list):
            for index, module_map in enumerate(modules):
                if not isinstance(module_map, dict):
                    findings.append(Finding("ERROR", path, f"modules[{index}] is not an object"))
                    continue
                module_entries.extend(module_map.items())
        elif modules:
            findings.append(Finding("ERROR", path, "modules is not an object or list"))

        for slot_id, module_variant in module_entries:
            if isinstance(slot_id, str) and known_slots and slot_id not in known_slots:
                findings.append(Finding("ERROR", path, f"module slot `{slot_id}` is not present on hull `{hull_id}`"))
            if isinstance(module_variant, str) and module_variant not in ids["variant"]:
                findings.append(Finding("ERROR", path, f"unknown module variant `{module_variant}` in slot `{slot_id}`"))


def print_summary(mod_path: Path, root: Path, ids: dict[str, set[str]], findings: list[Finding]) -> int:
    print(f"mod: {mod_path}")
    print(f"root: {root}")
    print(f"local game version: {local_game_version(root)}")
    print("known ids:")
    for key in ["ship", "weapon", "wing", "hullmod", "system", "faction", "variant"]:
        print(f"  {key}: {len(ids[key])}")
    print()

    if not findings:
        print("No errors or warnings found by this narrow audit.")
        return 0

    for finding in findings:
        print(f"{finding.level}: {finding.path}: {finding.message}")
    errors = sum(1 for finding in findings if finding.level == "ERROR")
    warnings = sum(1 for finding in findings if finding.level == "WARN")
    print()
    print(f"summary: {errors} error(s), {warnings} warning(s)")
    return 1 if errors else 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Conservative Starsector mod sanity audit.")
    parser.add_argument("mod_path", help="Path to a Starsector mod folder")
    parser.add_argument("--root", help="Path to Starsector root, if not discoverable from mod path")
    args = parser.parse_args(argv)

    mod_path = Path(args.mod_path).resolve()
    if not mod_path.is_dir():
        raise SystemExit(f"Mod folder does not exist: {mod_path}")

    root = resolve_root(mod_path, args.root)
    findings: list[Finding] = []
    ids = build_ids(root, mod_path)
    hull_slots = collect_hull_slots(root, mod_path)

    check_mod_info(mod_path, root, findings)
    parse_csv_files(mod_path, findings)
    check_variants(mod_path, ids, hull_slots, findings)

    return print_summary(mod_path, root, ids, findings)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
