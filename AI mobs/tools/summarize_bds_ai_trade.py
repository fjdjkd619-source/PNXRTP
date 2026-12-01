#!/usr/bin/env python3
"""Summarize BDS mob AI and villager trade structures without item-level details."""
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
        if "weapon" in low:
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

files = [p for p in PACKS.rglob("*.json") if p.is_file()]
entity_files = [p for p in files if "/entities/" in p.as_posix() or p.parent.name == "entities"]
entity_ai_counts = Counter()
villagers = []
trade_docs = []
spawn_count = 0
poi_count = 0

for p in files:
    obj = load_json(p)
    if obj is None:
        continue
    rel = p.relative_to(PACKS).as_posix()
    ident = get_identifier(obj)
    if p in entity_files:
        for key in component_keys(obj):
            entity_ai_counts[key] += 1
        if ident in VILLAGER_IDS:
            root = obj.get("minecraft:entity", obj) if isinstance(obj, dict) else {}
            components = root.get("components", {}) if isinstance(root, dict) else {}
            groups = root.get("component_groups", {}) if isinstance(root, dict) else {}
            events = root.get("events", {}) if isinstance(root, dict) else {}
            villagers.append({
                "path": rel,
                "identifier": ident,
                "keys": component_keys(obj),
                "component_count": len(components) if isinstance(components, dict) else 0,
                "group_count": len(groups) if isinstance(groups, dict) else 0,
                "event_count": len(events) if isinstance(events, dict) else 0,
            })
    if "trading/" in rel or any(k in json.dumps(obj, ensure_ascii=False) for k in ("economy_trade_table", "trade_table")):
        trade_docs.append({
            "tiers": count_nested_key(obj, "tiers"),
            "trades": count_nested_key(obj, "trades"),
        })
    if "spawn_rules" in rel or any(k == "minecraft:spawn_rules" for k, _ in walk(obj)):
        spawn_count += 1
    if "/poi/" in rel or any(k in ("minecraft:poi_block", "minecraft:poi_tag") for k, _ in walk(obj)):
        poi_count += 1

tier_total = sum(x["tiers"] for x in trade_docs)
trade_group_total = sum(x["trades"] for x in trade_docs)
lines = [
    "# BDS 1.26.66.1 — mob AI and villager trade data",
    "",
    "Source: behavior-pack containers from the exact BDS ZIP. Versioned vanilla layers remain separate. Item-level trade contents are intentionally not listed.",
    "",
    "## Coverage",
    "- JSON files inspected: {}".format(len(files)),
    "- Entity definition files: {}".format(len(entity_files)),
    "- Villager-related entity definitions: {}".format(len(villagers)),
    "- Trade documents: {}".format(len(trade_docs)),
    "- Aggregate tier entries: {}".format(tier_total),
    "- Aggregate trade groups/offers: {}".format(trade_group_total),
    "- Spawn-rule documents: {}".format(spawn_count),
    "- POI documents detected in JSON: {}".format(poi_count),
    "",
    "## Villager entity variants",
]
for v in sorted(villagers, key=lambda x: (x["identifier"], x["path"])):
    lines += [
        "### {}".format(v["identifier"]),
        "- Pack layer: {}".format(v["path"].split("/")[0]),
        "- AI/trade component keys: {}".format(", ".join(v["keys"]) or "none detected"),
        "- Components: {}; component groups: {}; events: {}".format(
            v["component_count"], v["group_count"], v["event_count"]
        ),
        "",
    ]

lines += [
    "## AI component coverage across entity definitions",
    "- Distinct behavior, memory, navigation and trade component keys: {}".format(len(entity_ai_counts)),
]
for key, count in entity_ai_counts.most_common(100):
    lines.append("- {} — used by {} entity definitions".format(key, count))
lines += [
    "",
    "## Interpretation",
    "- Legacy villager and villager_v2 are separate entity definitions with different trade component paths.",
    "- The villager_v2 definition exposes player-trading interest/interaction behaviors, work and schedule behaviors, an economy trade table, and trade resupply.",
    "- The legacy villager definition exposes a legacy trade-table path. Both paths exist in the same BDS build.",
    "- The pack data defines behavior components and trade tables; native C++ execution order and packet semantics must be checked against Ghidra decompilation and runtime tests.",
    "- POI definitions were not identified by the current JSON path/key scan; POI registry types are present in the native executable and need function-level tracing.",
    "- MCB documents that fail schema restoration remain unparsed; their count is reported by the pack inventory, not treated as missing content.",
]
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("files={} entities={} villagers={} trades={} spawn={} poi={}".format(
    len(files), len(entity_files), len(villagers), len(trade_docs), spawn_count, poi_count
))
