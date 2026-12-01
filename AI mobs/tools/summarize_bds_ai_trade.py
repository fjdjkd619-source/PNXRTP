#!/usr/bin/env python3
"""Summarize BDS villager AI, trading, spawn and POI definitions without item-level payloads."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / "bds-audit/packs/extracted/behavior_packs"
OUT = ROOT / "bds-audit/BDS_AI_TRADE_PACK_CONTENT.md"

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

def component_keys(obj):
    out = set()
    for k, v in walk(obj):
        if isinstance(k, str) and (
            k.startswith("minecraft:behavior.") or k.startswith("minecraft:memory_") or
            k.startswith("minecraft:navigation.") or
            k in ("minecraft:brain", "minecraft:trade_table", "minecraft:economy_trade_table", "minecraft:trade_resupply")
        ):
            out.add(k)
    return sorted(out)

files = [p for p in PACKS.rglob("*.json") if p.is_file()]
rows = []
for p in files:
    obj = load_json(p)
    if obj is None:
        continue
    rel = p.relative_to(PACKS).as_posix()
    text = json.dumps(obj, ensure_ascii=False)
    is_villager = bool(re.search(r"villager|wandering_trader", rel + " " + text, re.I))
    is_trade = "trading/" in rel or any(k in text for k in ("economy_trade_table", "trade_table", '"tiers"', '"trades"'))
    is_spawn = "spawn_rules" in rel or "minecraft:spawn_rules" in text
    is_poi = "/poi/" in rel or "minecraft:poi_block" in text or "minecraft:poi_tag" in text
    if is_villager or is_trade or is_spawn or is_poi:
        rows.append((rel, obj, is_villager, is_trade, is_spawn, is_poi))

villagers = [r for r in rows if r[2]]
trades = [r for r in rows if r[3]]
spawns = [r for r in rows if r[4]]
pois = [r for r in rows if r[5]]
lines = [
    "# BDS 1.26.66.1 — AI / villager / trading / spawn pack analysis", "",
    "Source: exact behavior-pack files extracted from the BDS ZIP. Versioned vanilla layers are kept distinct. Compiled MCB files are summarized only after matching-schema decoding succeeds.", "",
    "## Coverage",
    "- JSON files inspected: {}".format(len(files)),
    "- Villager-related definitions: {}".format(len(villagers)),
    "- Trade-table/trading definitions: {}".format(len(trades)),
    "- Spawn-rule definitions: {}".format(len(spawns)),
    "- POI definitions: {}".format(len(pois)), "",
    "## Villager entity definitions"
]
for rel, obj, *_ in villagers:
    ident = None
    for k, v in walk(obj):
        if k == "identifier" and isinstance(v, str) and ("villager" in v or "wandering_trader" in v):
            ident = v
            break
    keys = component_keys(obj)
    lines += [
        "### {}".format(rel),
        "- Identifier: {}".format(ident or "not found"),
        "- AI/trade component keys: {}".format(", ".join(keys[:80]) or "none detected")
    ]
    root = obj.get("minecraft:entity", obj) if isinstance(obj, dict) else {}
    if isinstance(root, dict):
        groups = root.get("component_groups", {})
        events = root.get("events", {})
        if isinstance(groups, dict): lines.append("- Component groups: {}".format(", ".join(sorted(groups)[:80]) or "none"))
        if isinstance(events, dict): lines.append("- Events: {}".format(", ".join(sorted(events)[:80]) or "none"))
    lines.append("")

lines += ["## Trading definition structure"]
tier_total = 0
offer_total = 0
structured_tables = 0
for _, obj, *_ in trades:
    if isinstance(obj, dict):
        tiers = obj.get("tiers")
        trades_node = obj.get("trades")
        tier_count = len(tiers) if isinstance(tiers, (list, dict)) else 0
        offer_count = len(trades_node) if isinstance(trades_node, (list, dict)) else 0
        tier_total += tier_count
        offer_total += offer_count
        structured_tables += 1
lines += [
    "- Structured trade documents: {}".format(structured_tables),
    "- Total tier containers: {}".format(tier_total),
    "- Direct trade groups/offers across decoded documents: {}".format(offer_total),
    "- Item-level identifiers and per-offer contents are intentionally not enumerated.",
    ""
]

lines += ["## Spawn and POI coverage"]
for rel, *_ in spawns[:150]: lines.append("- Spawn rules: {}".format(rel))
for rel, *_ in pois[:150]: lines.append("- POI definition: {}".format(rel))
lines += [
    "", "## Interpretation limits",
    "- These files describe data-driven definitions and parameters; they do not reveal native C++ execution order by themselves.",
    "- Missing entries can be in another version layer, an MCB file that did not decode, or a non-JSON binary asset.",
    "- The report summarizes trade structure without enumerating item identifiers."
]
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("files={} villagers={} trades={} spawn={} poi={}".format(len(files),len(villagers),len(trades),len(spawns),len(pois)))
