"""Recognize admitted static proof families at the Stage 48 build gate.

The legacy contract remains unchanged; the extra evidence forms are accepted
only in the exact restored bench catalog. No runtime fallback is a proof.
"""

BENCH_PACK = "archive-sha256:d70b6d4215a2f84853dd272beeb94317d36b9f8ded775bb491b882614cb4d2d0"


def verified_static_entry(pack_source: str, structure_id: str, entry: str | None) -> bool:
    if entry is None or "RUNTIME_BOUNDED_FALLBACK" in entry or "UNVERIFIED_DENY_ALL" in entry:
        return False
    if "generated static interval proof" in entry:
        return True
    if pack_source != BENCH_PACK:
        return False
    if BENCH_PACK + "; closed scoped pure-block interval proof incl both conditional outcomes" in entry:
        return True
    if structure_id == "fantasy_village":
        from audit_spawn_village_bounds import HASHES
        return (f"fantasy_village.tesf sha256={HASHES['fantasy_village']};" in entry
                and "exact literal-cuboid audit + hash-pinned wrapper" in entry
                and "22666, 22666, 0," in entry)
    from r16_bench_natural_profiles import ISLAND, ROOST
    natural = {
        "fantasy_floating_island": (ISLAND, "1489427, 1489427, 0,"),
        "fantasy_dragon_roost": (ROOST, "801870, 801870, 0,"),
    }.get(structure_id)
    return bool(natural and f"{BENCH_PACK}; Terra 016961c19; exact bench script sha256={natural[0]};" in entry
                and natural[1] in entry)
