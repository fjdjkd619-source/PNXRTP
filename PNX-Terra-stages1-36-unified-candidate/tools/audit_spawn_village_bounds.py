#!/usr/bin/env python3
"""Reproduce the two pinned spawn-candidate profiles; no generic-script fallback.

The village grammar is deliberately restricted to literal, inclusive cuboids.
The wrapper is hash-pinned: its formula is NOT an analyzer for arbitrary scripts.
Terra 016961c19 BlockFunction.setBlock reads once even for overwrite=true.
Adapter old-state inspections are charged to writes, not explicit reads.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "validation/fixtures/spawn-village"
CATALOG = ROOT / "source/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java"
HASHES = {
    "fantasy_village": "df2f5f1c1bbcd994bab58c3d8b39973ab2f39d82d0661df1416f3f16ffc90a51",
    "fantasy_spawn_village": "25fc77f09711574671cf4bce5027c74ac28320726c82a79c56362a22f296fcd3",
}
LOOP = r"for \(num {a} = (?P<{a}lo>-?\d+); {a} <= (?P<{a}hi>-?\d+); {a} = {a} \+ 1\) \{{ "
CUBOID = re.compile(
    "".join(LOOP.format(a=a) for a in "xyz")
    + r'block\(x,y,z,"minecraft:[a-z0-9_]+",true\); \} \} \}'
)


def audit_sources(paths: dict[str, Path]) -> dict:
    """Audit the actual resolved script files, not a fixture substituted for them."""
    sources = {}
    if "fantasy_village" not in paths or not paths.keys() <= HASHES.keys():
        raise ValueError("An exact village source is required; unknown source IDs are not admitted")
    for name, path in paths.items():
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != HASHES[name]:
            raise ValueError(f"{name}: unaudited source bytes; re-audit before admission")
        sources[name] = data.decode("utf-8")
    count = 0
    low = [10000] * 3
    high = [-10000] * 3
    lines = sources["fantasy_village"].splitlines()
    for line in lines:
        match = CUBOID.fullmatch(line)
        if match is None:
            raise ValueError("Village is outside the audited literal-cuboid grammar")
        lengths = []
        for i, axis in enumerate("xyz"):
            lo, hi = int(match[axis + "lo"]), int(match[axis + "hi"])
            if lo > hi:
                raise ValueError("Inverted inclusive loop")
            low[i], high[i] = min(low[i], lo), max(high[i], hi)
            lengths.append(hi - lo + 1)
        count += math.prod(lengths)
    if len(lines) != 429:
        raise ValueError("Unexpected village statement count")
    village_bounds = low + high
    # At one foundation block: at most three OR operands + one BlockFunction read;
    # one forced write. Lava attains all four reads and the write.
    # At one clearance block: one condition read + one forced-write read.
    columns, foundation, clearance = 95 * 95, 8, 253
    wrapper_writes = columns * (foundation + 2 + clearance)
    wrapper_reads = columns * (foundation * 4 + 2 + clearance * 2)
    profiles = {
        "fantasy_village": {
            "bounds": village_bounds, "writes": count, "reads": count,
            "dependencies": ["fantasy_village"],
        },
    }
    if "fantasy_spawn_village" in sources:
        profiles["fantasy_spawn_village"] = {
            "bounds": [-47, -8, -47, 47, 253, 47],
            "writes": wrapper_writes + count, "reads": wrapper_reads + count,
            "dependencies": ["fantasy_spawn_village", "fantasy_village"],
        }
    return profiles


def audit(fixtures: Path = FIXTURES) -> dict:
    return audit_sources({name: fixtures / (name + ".tesf") for name in HASHES})


def evidence(profile: dict) -> str:
    return (
        "PNXRTP R16 spawn candidate 87245c3a9f240e041f3b9ebe2bf16a0a61623dab0d4ea468e396f4c2a6f75144; "
        + "; ".join(f"{n}.tesf sha256={HASHES[n]}" for n in profile["dependencies"])
        + "; exact literal-cuboid audit + hash-pinned wrapper; "
        "Terra 016961c19 BlockFunction explicit read per forced write; "
        "tools/audit_spawn_village_bounds.py"
    )


def entry(name: str, profile: dict) -> str:
    bounds = ", ".join(map(str, profile["bounds"]))
    deps = ", ".join(json.dumps(d) for d in profile["dependencies"])
    return (
        f'            Map.entry("{name}", profile("{name}", {bounds}, {bounds}, '
        f'{profile["writes"]}, {profile["reads"]}, 0, List.of({deps}), {json.dumps(evidence(profile))})),'
    )


def update_catalog(source: str, profiles: dict) -> str:
    village = re.compile(r'^            Map\.entry\("fantasy_village",.*$', re.MULTILINE)
    if len(village.findall(source)) != 1:
        raise ValueError("Expected exactly one original village entry")
    source = re.sub(
        r'^            Map\.entry\("fantasy_spawn_village",.*\n', "", source, flags=re.MULTILINE
    )
    replacement = "\n".join(entry(name, profiles[name]) for name in sorted(profiles))
    return village.sub(lambda _: replacement, source)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-catalog", action="store_true")
    args = parser.parse_args()
    profiles = audit()
    before = CATALOG.read_text()
    after = update_catalog(before, profiles)
    if args.write_catalog:
        CATALOG.write_text(after)
    elif before != after:
        raise SystemExit("Catalog is stale; run tools/audit_spawn_village_bounds.py --write-catalog")
    print(json.dumps(profiles, indent=2))


if __name__ == "__main__":
    main()
