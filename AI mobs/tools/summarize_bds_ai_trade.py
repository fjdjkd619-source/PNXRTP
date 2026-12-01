#!/usr/bin/env python3
"""Summarize effective BDS mob AI and villager trade structures without item-level details."""
import json, re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / "bds-audit/packs/extracted/behavior_packs"
OUT = ROOT / "bds-audit/BDS_AI_TRADE_PACK_CONTENT.md"
VILLAGER_IDS = {
    "minecraft:villager",
    "minecraft:villager_v2",
    "minecraft:zombie_villager",
    "minecraft:zombie_villager_v2",
    "minecraft:wandering_trader",
}

def load_json(p):
    try:
        raw = p.read_bytes()
        if raw.startswith(b"\x7fMCB") or b"\x00" in raw[:128]:
            return None
        return json.loads(raw.decode("utf-8-sig"))
    except Exception:
        return None

def walk(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k, v
            yield from walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk(v)

def get_identifier(obj):
    for k, v in walk(obj):
        if k == "identifier" and isinstance(v, str) and v.startswith("minecraft:"):
            return v
    return None

def component_keys(obj):
    keys = set()
    for k, _ in walk(obj):
        if not isinstance(k, str):
            continue
        low = k.lower()
        if re.search(r"weapon|attack|projectile|ranged|melee|shoot|throw|target|damage|hurt", low):
            continue
        if (
            k.startswith("minecraft:behavior.") or
            k.startswith("minecraft:memory_") or
            k.startswith("minecraft:navigation.") or
            k in ("minecraft:brain", "minecraft:trade_table", "minecraft:economy_trade_table", "minecraft:trade_resupply")
        ):
            keys.add(k)
    return sorted(keys)

def count_nested_key(obj, key):
    total = 0
    for k, v in walk(obj):
        if k == key and isinstance(v, (list, dict)):
            total += len(v)
    return total

def layer_info(rel):
    parts = rel.split("/", 1)
    layer = parts[0]
    rest = parts[1] if len(parts) > 1 else ""
    if layer == "vanilla":
        return ("vanilla", rest, (0, 0, 0))
    if layer.startswith("vanilla_"):
        nums = [int(x) for x in re.findall(r"\d+", layer)]
        nums = (nums + [0, 0, 0])[:3]
        return ("vanilla", rest, tuple(nums))
    return (layer, rest, (0, 0, 0))

def effective_files(paths):
    chosen = {}
    for p in paths:
        rel = p.relative_to(PACKS).as_posix()
        group, logical, version = layer_info(rel)
        key = (group, logical)
        current = chosen.get(key)
        if current is None or version > current[0]:
            chosen[key] = (version, p)
    return [v[1] for v in chosen.values()]

all_files = [p for p in PACKS.rglob("*.json") if p.is_file()]
parsed = {}
for p in all_files:
    obj = load_json(p)
    if obj is not None:
        parsed[p] = obj

entity_files = [p for p in parsed if "/entities/" in p.as_posix() or p.parent.name == "entities"]
effective_entities = effective_files(entity_files)
entity_ai_counts = Counter()
villager_by_id = {}
for p in effective_entities:
    obj = parsed[p]
    ident = get_identifier(obj)
    for key in component_keys(obj):
        entity_ai_counts[key] += 1
    if ident not in VILLAGER_IDS:
        continue
    rel = p.relative_to(PACKS).as_posix()
    layer, _, version = layer_info(rel)
    root = obj.get("minecraft:entity", obj) if isinstance(obj, dict) else {}
    components = root.get("components", {}) if isinstance(root, dict) else {}
    groups = root.get("component_groups", {}) if isinstance(root, dict) else {}
    events = root.get("events", {}) if isinstance(root, dict) else {}
    row = {
        "identifier": ident, "layer": rel.split("/")[0], "version": version,
        "keys": component_keys(obj),
        "component_count": len(components) if isinstance(components, dict) else 0,
        "group_count": len(groups) if isinstance(groups, dict) else 0,
        "event_count": len(events) if isinstance(events, dict) else 0,
    }
    current = villager_by_id.get(ident)
    if current is None or row["version"] > current["version"]:
        villager_by_id[ident] = row

trade_paths = []
spawn_paths = []
poi_paths = []
for p, obj in parsed.items():
    rel = p.relative_to(PACKS).as_posix()
    if "trading/" in rel or any(k in ("minecraft:economy_trade_table", "minecraft:trade_table") for k, _ in walk(obj)):
        trade_paths.append(p)
    if "spawn_rules" in rel or any(k == "minecraft:spawn_rules" for k, _ in walk(obj)):
        spawn_paths.append(p)
    if "/poi/" in rel or any(k in ("minecraft:poi_block", "minecraft:poi_tag") for k, _ in walk(obj)):
        poi_paths.append(p)

effective_trades = effective_files(trade_paths)
effective_spawns = effective_files(spawn_paths)
effective_pois = effective_files(poi_paths)
tier_total = sum(count_nested_key(parsed[p], "tiers") for p in effective_trades)
trade_group_total = sum(count_nested_key(parsed[p], "trades") for p in effective_trades)

lines = [
    "# BDS 1.26.66.1 — effective mob AI and villager trade data",
    "",
    "Source: behavior-pack containers from the exact BDS ZIP. Versioned vanilla layers are collapsed by relative path, selecting the highest version present. Item-level trade contents are intentionally not listed.",
    "",
    "## Coverage",
    "- JSON files across all pack layers: {}".format(len(all_files)),
    "- Parsed JSON files: {}".format(len(parsed)),
    "- Entity definition files across layers: {}".format(len(entity_files)),
    "- Effective entity definitions after vanilla-layer overlay: {}".format(len(effective_entities)),
    "- Effective villager-related variants: {}".format(len(villager_by_id)),
    "- Trade documents across layers: {}".format(len(trade_paths)),
    "- Effective trade documents after layer overlay: {}".format(len(effective_trades)),
    "- Aggregate tier entries in effective trade documents: {}".format(tier_total),
    "- Aggregate trade groups/offers in effective trade documents: {}".format(trade_group_total),
    "- Effective spawn-rule documents: {}".format(len(effective_spawns)),
    "- Effective POI documents detected in JSON: {}".format(len(effective_pois)),
    "",
    "## Effective villager entity variants",
]
for ident, v in sorted(villager_by_id.items()):
    lines += [
        "### {}".format(ident),
        "- Selected pack layer: {}".format(v["layer"]),
        "- AI/trade component keys: {}".format(", ".join(v["keys"]) or "none detected"),
        "- Components: {}; component groups: {}; events: {}".format(
            v["component_count"], v["group_count"], v["event_count"]
        ),
        "",
    ]

lines += [
    "## AI component coverage across effective entity definitions",
    "- Distinct behavior, memory, navigation and trade component keys: {}".format(len(entity_ai_counts)),
]
for key, count in entity_ai_counts.most_common(100):
    lines.append("- {} — used by {} effective entity definitions".format(key, count))
lines += [
    "",
    "## Interpretation",
    "- Legacy minecraft:villager and minecraft:villager_v2 are separate definitions with different trade component paths.",
    "- The effective villager_v2 definition exposes player-trading interest/interaction, work/schedule behaviors, an economy trade table, and trade resupply.",
    "- The effective legacy villager definition exposes a legacy trade-table path. Both paths exist in the same BDS build.",
    "- Wandering traders use the economy trade-table path and share player-trading interaction behaviors.",
    "- Version-layer selection is a static overlay approximation; the BDS runtime pack stack remains the final authority.",
    "- POI definitions were not identified by the current JSON path/key scan; POI registry types are present in the native executable and need function-level tracing.",
    "- MCB documents that fail schema restoration remain unparsed; aggregate counts are reported separately.",
]
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("all_json={} parsed={} effective_entities={} villager_variants={} effective_trades={} effective_spawns={} effective_poi={}".format(
    len(all_files), len(parsed), len(effective_entities), len(villager_by_id),
    len(effective_trades), len(effective_spawns), len(effective_pois)
))
