#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

TEXT_EXTS = {
    ".csv",
    ".json",
    ".java",
    ".faction",
    ".ship",
    ".skin",
    ".variant",
    ".wpn",
    ".proj",
    ".system",
    ".skill",
    ".txt",
}

KEY_TABLES = [
    "data/hulls/ship_data.csv",
    "data/hulls/wing_data.csv",
    "data/weapons/weapon_data.csv",
    "data/shipsystems/ship_systems.csv",
    "data/hullmods/hull_mods.csv",
    "data/world/factions/factions.csv",
    "data/campaign/commodities.csv",
    "data/campaign/industries.csv",
    "data/campaign/market_conditions.csv",
    "data/campaign/rules.csv",
    "data/config/settings.json",
]


def resolve_root(value: str) -> Path:
    root = Path(value).resolve()
    if (root / "starsector-core").is_dir():
        return root
    if root.name == "starsector-core" and root.is_dir():
        return root.parent
    raise SystemExit(f"Could not find starsector-core under {root}")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def version_from_log(core: Path) -> str:
    log = core / "starsector.log"
    if not log.exists():
        return "unknown"
    for line in read_text(log).splitlines():
        match = re.search(r"Starting Starsector\s+(.+?)\s+launcher", line)
        if match:
            return match.group(1)
    return "unknown"


def print_inventory(root: Path) -> None:
    core = root / "starsector-core"
    print(f"root: {root}")
    print(f"version: {version_from_log(core)}")
    print()

    data = core / "data"
    print("data families:")
    family_counts: Counter[str] = Counter()
    ext_counts: Counter[str] = Counter()
    for path in data.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(data)
        family = rel.parts[0] if rel.parts else "."
        family_counts[family] += 1
        ext_counts[path.suffix or "(none)"] += 1
    for family, count in family_counts.most_common():
        print(f"  {family}: {count}")
    print()

    print("common extensions:")
    for ext, count in ext_counts.most_common(20):
        print(f"  {ext}: {count}")
    print()

    print("key tables/spec roots:")
    for rel in KEY_TABLES:
        path = core / rel
        status = "ok" if path.exists() else "missing"
        detail = ""
        if path.exists() and path.suffix == ".csv":
            with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
                try:
                    row = next(csv.reader(handle))
                    detail = " | " + ", ".join(row[:8])
                except StopIteration:
                    detail = " | empty"
        print(f"  {status}: starsector-core/{rel}{detail}")


def iter_text_files(core: Path):
    for path in (core / "data").rglob("*"):
        if path.is_file() and path.suffix in TEXT_EXTS:
            yield path


def search_text(core: Path, query: str, limit: int) -> int:
    query_lower = query.lower()
    hits = 0
    for path in iter_text_files(core):
        try:
            lines = read_text(path).splitlines()
        except OSError:
            continue
        for number, line in enumerate(lines, 1):
            if query_lower in line.lower():
                print(f"{path.relative_to(core)}:{number}: {line[:240]}")
                hits += 1
                if hits >= limit:
                    print(f"... stopped at limit {limit}")
                    return hits
    return hits


def search_api(core: Path, term: str, limit: int) -> int:
    term_lower = term.lower()
    hits = 0
    for rel in ["starfarer.api.zip", "starfarer.api.jar", "starfarer_obf.jar"]:
        archive = core / rel
        if not archive.exists():
            continue
        print(f"== {rel} entries")
        with zipfile.ZipFile(archive) as zipped:
            for name in zipped.namelist():
                if name.endswith("/"):
                    continue
                if term_lower in name.lower():
                    print(name)
                    hits += 1
                    if hits >= limit:
                        print(f"... stopped at limit {limit}")
                        return hits

    api_zip = core / "starfarer.api.zip"
    if api_zip.exists():
        print("== starfarer.api.zip source")
        with zipfile.ZipFile(api_zip) as zipped:
            for name in zipped.namelist():
                if not name.endswith(".java"):
                    continue
                try:
                    text = zipped.read(name).decode("utf-8", errors="replace")
                except OSError:
                    continue
                for number, line in enumerate(text.splitlines(), 1):
                    if term_lower in line.lower():
                        print(f"{name}:{number}: {line[:240]}")
                        hits += 1
                        if hits >= limit:
                            print(f"... stopped at limit {limit}")
                            return hits
    return hits


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Inventory and search a local Starsector core install.")
    parser.add_argument("root", nargs="?", default=".", help="Starsector root or starsector-core directory")
    parser.add_argument("--query", help="Case-insensitive text search under starsector-core/data")
    parser.add_argument("--api", help="Case-insensitive API/jar entry search")
    parser.add_argument("--limit", type=int, default=80, help="Maximum search hits to print")
    args = parser.parse_args(argv)

    root = resolve_root(args.root)
    core = root / "starsector-core"

    if not args.query and not args.api:
        print_inventory(root)

    if args.query:
        hits = search_text(core, args.query, args.limit)
        print(f"query hits: {hits}")

    if args.api:
        hits = search_api(core, args.api, args.limit)
        print(f"api hits: {hits}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
