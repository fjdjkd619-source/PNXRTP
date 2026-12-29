#!/usr/bin/env python3
"""Static validator for R16 author-side loot companions (not a runtime acceptance test).

Run from repository root:
  python3 recovery-r16/art/loot_tables/validate_authoring.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REGISTRY = HERE / "registry.v1.json"
ITEM_IDS = REPO / "src/main/java/org/powernukkitx/item/ItemID.java"
BLOCK_IDS = REPO / "src/main/java/org/powernukkitx/block/BlockID.java"
# Matches DeterministicStructureLoot.validateId; feature roots are un-namespaced.
ID_RE = re.compile(r"^[a-z0-9_.:-]{1,96}$")
TABLE_RE = ID_RE
ENTRY_RE = ID_RE
NATIVE_ENTRY_KEYS = {"Id", "Slot", "Chance", "Min", "Max", "Item"}
NATIVE_ITEM_KEYS = {"Name", "Damage", "tag"}
REQUIRED_BASELINE_FILES = {
    "astral_sky_citadel.v1.authoring.json", "boreal_crown.v1.authoring.json",
    "dawnwater_capital.v1.authoring.json", "dragon_oath.v1.authoring.json",
    "eclipse_necropolis.v1.authoring.json", "everbloom_city.v1.authoring.json",
    "hollow_star_abyss.v1.authoring.json", "hourglass_gardens.v1.authoring.json",
    "leviathan_cage.v1.authoring.json", "obsidian_crown.v1.authoring.json",
    "prism_colossus.v1.authoring.json", "stormglass_observatory.v1.authoring.json",
    "worldheart_forge.v1.authoring.json", "worldheart_suspended.v1.authoring.json",
}
TAG_KEYS = {"display", "ench"}
ENCHANTABLE_TYPES = {
    "sword": ((9, 3), (17, 2)),
    "pickaxe": ((15, 5), (17, 3)),
    "bow": ((19, 3), (17, 2)),
    "trident": ((29, 3), (17, 2)),
    "crossbow": ((35, 2), (17, 2)),
    "armor": ((0, 4), (17, 3)),
    "enchanted_book": ((17, 3),),
}


def fail(errors: list[str], where: str, message: str) -> None:
    errors.append(f"{where}: {message}")


def is_unstackable(item: str) -> bool:
    tail = item.removeprefix("minecraft:")
    return (tail in {"bow", "crossbow", "trident", "spyglass", "enchanted_book",
                     "fishing_rod", "shears", "shield", "elytra", "flint_and_steel"}
            or tail.endswith(("_sword", "_pickaxe", "_axe", "_shovel", "_hoe",
                              "_helmet", "_chestplate", "_leggings", "_boots")))


def expected_enchants(item: str) -> tuple[tuple[int, int], ...]:
    tail = item.removeprefix("minecraft:")
    if tail.endswith("_sword"):
        return ENCHANTABLE_TYPES["sword"]
    if tail.endswith("_pickaxe"):
        return ENCHANTABLE_TYPES["pickaxe"]
    if tail == "bow":
        return ENCHANTABLE_TYPES["bow"]
    if tail == "trident":
        return ENCHANTABLE_TYPES["trident"]
    if tail == "crossbow":
        return ENCHANTABLE_TYPES["crossbow"]
    if tail.endswith("_helmet") or tail.endswith("_chestplate"):
        return ENCHANTABLE_TYPES["armor"]
    if tail == "enchanted_book":
        return ENCHANTABLE_TYPES["enchanted_book"]
    return ()


def main() -> int:
    errors: list[str] = []
    if not REGISTRY.is_file():
        print(f"missing registry: {REGISTRY}", file=sys.stderr)
        return 2
    if not ITEM_IDS.is_file() or not BLOCK_IDS.is_file():
        print(f"missing native ID registry: {ITEM_IDS} or {BLOCK_IDS}", file=sys.stderr)
        return 2

    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    files = registry.get("files", [])
    if registry.get("schema") != "pnxterra.author-side-loot-registry" or registry.get("schemaVersion") != 1:
        fail(errors, str(REGISTRY), "unsupported registry schema/version")
    if len(files) != registry.get("expectedFileCount"):
        fail(errors, str(REGISTRY), f"expected {registry.get('expectedFileCount')} listed files, got {len(files)}")

    source = ITEM_IDS.read_text(encoding="utf-8") + "\\n" + BLOCK_IDS.read_text(encoding="utf-8")
    valid_items = set(re.findall(r'"(minecraft:[a-z0-9_]+)"', source))
    if not valid_items:
        fail(errors, str(ITEM_IDS), "could not extract any native Minecraft item IDs")

    # Cross-check three independent inventories, rather than a frozen list
    # that rejects every legitimate new authored concept. Keep the original
    # mandatory set as a subset so a missing flagship cannot silently vanish.
    profile_path = HERE.parent / 'source_profiles.v1.json'
    profile_doc = json.loads(profile_path.read_text(encoding='utf-8'))
    if profile_doc.get('schema') != 'pnxterra.r16.authoring-source-profiles' or profile_doc.get('schemaVersion') != 1:
        fail(errors, str(profile_path), 'unsupported source profile schema/version')
    profiles = {}
    for p in profile_doc.get('profiles', []):
        rel = p.get('lootCompanionPath')
        if not isinstance(rel, str) or rel in profiles:
            fail(errors, str(profile_path), f'malformed or duplicate lootCompanionPath {rel!r}')
            continue
        profiles[rel] = p
    expected_paths = set(profiles)
    disk_paths = {p.relative_to(REPO).as_posix() for p in HERE.glob('*.v1.authoring.json') if p.is_file()}
    baseline_paths = {f'recovery-r16/art/loot_tables/{name}' for name in REQUIRED_BASELINE_FILES}
    if not baseline_paths <= expected_paths:
        fail(errors, str(profile_path), f'mandatory baseline missing: {sorted(baseline_paths-expected_paths)}')
    if disk_paths != expected_paths:
        fail(errors, str(profile_path), f'companion files vs profiles mismatch; missing={sorted(expected_paths-disk_paths)}, extra={sorted(disk_paths-expected_paths)}')
    seen_paths: set[str] = set()
    seen_table_ids: set[str] = set()
    seen_entry_ids: set[str] = set()
    total_chests = 0
    total_entries = 0

    for record in files:
        rel = record.get("path", "")
        if rel in seen_paths:
            fail(errors, rel, "duplicate registry path")
            continue
        seen_paths.add(rel)
        profile = profiles.get(rel)
        if profile is not None:
            if record.get('sourcePath') != profile.get('sourcePath') or record.get('structureId') != profile.get('featureRootId') or record.get('tableCount') != profile.get('expectedChestCount'):
                fail(errors, rel, 'registry source/structure/chest count differs from source profile')
        if not rel.startswith("recovery-r16/art/loot_tables/") or ".." in Path(rel).parts:
            fail(errors, rel, "path escapes the loot-table directory")
            continue
        source_rel = record.get("sourcePath", "")
        if not source_rel.startswith("recovery-r16/art/flagship_") or not source_rel.endswith(".py") or ".." in Path(source_rel).parts:
            fail(errors, rel, "invalid sourcePath in registry")
        elif not (REPO / source_rel).is_file():
            fail(errors, rel, f"source file listed in registry is missing: {source_rel}")
        path = REPO / rel
        if not path.is_file():
            fail(errors, rel, "listed companion file is missing")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            fail(errors, rel, f"invalid JSON/read error: {exc}")
            continue

        if data.get("schema") != "pnxterra.author-side-loot-table" or data.get("schemaVersion") != 1:
            fail(errors, rel, "unsupported author-side loot schema/version")
        if data.get("status", "").startswith("author-side companion only") is False:
            fail(errors, rel, "file is not clearly marked author-side only")
        structure = data.get("structure", {})
        sid = structure.get("id", "")
        if not ID_RE.fullmatch(sid):
            fail(errors, rel, f"invalid structure identity {sid!r}")
        if sid != record.get("structureId"):
            fail(errors, rel, f"structure id differs from registry ({sid!r})")
        tables = data.get("tables", [])
        if len(tables) != record.get("tableCount"):
            fail(errors, rel, "table count differs from registry")
        if sum(len(t.get("entries", [])) for t in tables) != record.get("entryCount"):
            fail(errors, rel, "entry count differs from registry")
        total_chests += len(tables)

        for table in tables:
            tid = table.get("id", "")
            where = f"{rel}::{tid}"
            version = table.get("version")
            if not TABLE_RE.fullmatch(tid) or not isinstance(version, int) or version < 1:
                fail(errors, where, "invalid table id/version")
            if tid in seen_table_ids:
                fail(errors, where, "table id duplicates another file")
            seen_table_ids.add(tid)
            chest = table.get("chest", {})
            pos = chest.get("pos")
            if not isinstance(pos, list) or len(pos) != 3 or any(type(n) is not int for n in pos):
                fail(errors, where, "chest position must be three integers")
            marker = table.get("nativeMarker", {})
            if marker.get("Table") != f"{tid}:v{version}":
                fail(errors, where, "native marker Table does not match id/version")
            entries = table.get("entries", [])
            native = marker.get("Entries", [])
            if len(entries) != len(native):
                fail(errors, where, "authoring entries and native marker entries differ in length")
                continue
            slots: set[int] = set()

            for entry, ne in zip(entries, native):
                eid = entry.get("id", "")
                ew = f"{where}/{eid}"
                if not ENTRY_RE.fullmatch(eid):
                    fail(errors, ew, "invalid stable entry id")
                if eid in seen_entry_ids:
                    fail(errors, ew, "stable entry id duplicates another entry")
                seen_entry_ids.add(eid)
                item = entry.get("item", "")
                if not ID_RE.fullmatch(item) or item not in valid_items:
                    fail(errors, ew, f"item id absent from native ItemID.java: {item!r}")
                slot, chance = entry.get("slot"), entry.get("chance")
                count = entry.get("count")
                if type(slot) is not int or not 0 <= slot <= 26:
                    fail(errors, ew, "slot must be an integer in 0..26")
                elif slot in slots:
                    fail(errors, ew, f"duplicate slot {slot} in one chest")
                else:
                    slots.add(slot)
                if type(chance) is not int or not 0 <= chance <= 10000:
                    fail(errors, ew, "chance must be integer basis points in 0..10000")
                if not isinstance(count, list) or len(count) != 2 or any(type(n) is not int for n in count):
                    fail(errors, ew, "count must be [integer min, integer max]")
                    count = [0, 0]
                if count[0] < 1 or count[1] < count[0] or count[1] > 64:
                    fail(errors, ew, "count range must satisfy 1 <= min <= max <= 64")
                if is_unstackable(item) and count[1] > 1:
                    fail(errors, ew, "non-stackable item count exceeds one")

                if set(ne) != NATIVE_ENTRY_KEYS:
                    fail(errors, ew, f"native entry keys must be exactly {sorted(NATIVE_ENTRY_KEYS)}")
                if ne.get("Id") != eid or ne.get("Slot") != slot or ne.get("Chance") != chance:
                    fail(errors, ew, "native entry Id/Slot/Chance differs from authoring entry")
                if count != [ne.get("Min"), ne.get("Max")]:
                    fail(errors, ew, "native entry Min/Max differs from authoring count")
                native_item = ne.get("Item", {})
                if set(native_item) - NATIVE_ITEM_KEYS or not {"Name", "Damage"} <= set(native_item):
                    fail(errors, ew, "native Item has missing/unknown top-level NBT keys")
                if native_item.get("Name") != item:
                    fail(errors, ew, "native Item.Name must exactly equal the valid item id")
                if native_item.get("Damage") != "0s":
                    fail(errors, ew, 'native Item.Damage must be typed short "0s"')

                tag = native_item.get("tag")
                display_name = entry.get("displayName")
                enchantments = entry.get("enchantments", [])
                if tag is None:
                    if display_name or enchantments:
                        fail(errors, ew, "displayName/enchantments missing from native tag")
                    native_enchants = []
                else:
                    if not isinstance(tag, dict) or set(tag) - TAG_KEYS:
                        fail(errors, ew, "native tag may contain only display and ench")
                        tag = {}
                    display = tag.get("display")
                    if display is not None and (not isinstance(display, dict) or set(display) != {"Name"} or not isinstance(display.get("Name"), str)):
                        fail(errors, ew, "native tag.display must contain exactly a string Name")
                    if (display or {}).get("Name") != display_name:
                        fail(errors, ew, "native display.Name differs from authoring displayName")
                    native_enchants = tag.get("ench", [])
                    if not isinstance(native_enchants, list):
                        fail(errors, ew, "native tag.ench must be a list")
                        native_enchants = []
                    for ench in native_enchants:
                        if not isinstance(ench, dict) or set(ench) != {"id", "lvl"}:
                            fail(errors, ew, "each native enchant compound must contain exactly id and lvl")
                            continue
                        if not all(isinstance(ench[k], str) and re.fullmatch(r"[0-9]+s", ench[k]) for k in ("id", "lvl")):
                            fail(errors, ew, "enchant ids/levels must be typed-short strings like 9s and 3s")
                expected = expected_enchants(item)
                expected_authoring = [{"id": a, "level": [b, b]} for a, b in expected]
                expected_native = [{"id": f"{a}s", "lvl": f"{b}s"} for a, b in expected]
                if expected and display_name:
                    if enchantments != expected_authoring or native_enchants != expected_native:
                        fail(errors, ew, "item-specific enchantment contract mismatch")
                elif enchantments:
                    fail(errors, ew, "item type is not in this companion's enchantable set")

                total_entries += 1

    if len(seen_paths) != registry.get("expectedFileCount"):
        fail(errors, str(REGISTRY), "listed path count does not equal expectedFileCount")
    if seen_paths != expected_paths:
        missing = sorted(expected_paths - seen_paths)
        extra = sorted(seen_paths - expected_paths)
        fail(errors, str(REGISTRY), f"registered file set mismatch; missing={missing}, extra={extra}")
    if total_chests != registry.get("expectedChestCount"):
        fail(errors, str(REGISTRY), "chest/table total differs from registry")
    if total_entries != registry.get("expectedEntryCount"):
        fail(errors, str(REGISTRY), "entry total differs from registry")

    summary = f"authoring-only: files={len(seen_paths)} chests={total_chests} entries={total_entries}"
    if errors:
        print(summary + f" errors={len(errors)}")
        print("\n".join(errors))
        return 1
    print(summary + " errors=0")
    print("No TerraScript/native/client/runtime acceptance is implied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
