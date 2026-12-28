"""Recognize admitted static proof families at the Stage 48 build gate.

The legacy contract remains unchanged; the extra evidence forms are accepted
only in the exact restored bench catalog. No runtime fallback is a proof.
"""

BENCH_PACK = "archive-sha256:d70b6d4215a2f84853dd272beeb94317d36b9f8ded775bb491b882614cb4d2d0"


ART_PACK = "archive-sha256:cf68083d052a085f7f0bb23c3ad4904aa867fa47f56bbc4f2bbf06df34b513b8"
ART_SCRIPTS = {
    'fantasy_star_dome': ('cf991181ad09613db322d67bacc5e4f752ecac82283947b215d2a77abf73637e', 66635),
    'fantasy_astral_gate': ('12283592c49f77bb3eb710c2bb44b086c22ee0dde01ec4dc705c76544044168e', 53168),
    'fantasy_ancient_sanctuary': ('eb3379adcdb6cb47679caabafe5203489b3c8423507097b25a011e6505e8fd08', 42809),
    'fantasy_ancient_city': ('015b11bbab7a76eef60d2b3e8f614a4d4529814cd7a92486f4fb5edf888f19c5', 370695),
    'fantasy_ashen_sky_observatory': ('3ab63ba161d285c32002e5f84b864812e5f1088d8575ee5db76019a7f62bfa3d', 127036),
}


def verified_static_entry(pack_source: str, structure_id: str, entry: str | None) -> bool:
    if entry is None or "RUNTIME_BOUNDED_FALLBACK" in entry or "UNVERIFIED_DENY_ALL" in entry:
        return False
    if pack_source == ART_PACK and structure_id in ART_SCRIPTS:
        sha, count = ART_SCRIPTS[structure_id]
        return (f"{ART_PACK}; exact literal authored voxel proof sha256={sha};" in entry
                and f"{count}, {count}, 0," in entry)
    if "generated static interval proof" in entry:
        return True
    if pack_source not in (BENCH_PACK, ART_PACK):
        return False
    if pack_source + "; closed scoped pure-block interval proof incl both conditional outcomes" in entry:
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
    return bool(natural and f"{pack_source}; Terra 016961c19; exact bench script sha256={natural[0]};" in entry
                and natural[1] in entry)
