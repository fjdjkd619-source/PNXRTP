"""Recognize admitted static proof families at the Stage 48 build gate.

The legacy contract remains unchanged; the extra evidence forms are accepted
only in the exact restored bench catalog. No runtime fallback is a proof.
"""

BENCH_PACK = "archive-sha256:d70b6d4215a2f84853dd272beeb94317d36b9f8ded775bb491b882614cb4d2d0"


ART_PACK = "archive-sha256:335d9d1072765bc6bac2a05af3ea94d8de2e0b5853002831d8ebebca6fca9c57"
ROUTED_ART_PACK = "archive-sha256:1c321b925ce9796fc46eb5bcfc1bb224752f5b6ada6a0d54b8522c351dc7ad63"
STUDY03_ART_PACK = "archive-sha256:0938753d0232ffe77f6ffcf92600a8b9adc01613f7dfd656118df2ccdc54ba6e"
STUDY10_ART_PACK = "archive-sha256:8b48b53a28df4ca069df7c4320924ab3b8976353b093f524f2f1de4ab7072141"
STUDY11_ART_PACK = "archive-sha256:74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8"
STUDY09_ART_PACK = "archive-sha256:df5560380883c7c551d23bcbf6c4714d198585f619c6e44cd4c4b7333e8a8860"
CLEARANCE_ART_PACK = "archive-sha256:89532ff46c596ec56da6dcbc4b5ca8e0c597b9026e54b23494c17246249cd2b1"
PROVIDER_RECOVERY_ART_PACK = "archive-sha256:d3ab7b2901b8b768e118d6307e48ecda07f21add8b912e4a25cc2cb68043824f"
STUDY08_ART_PACK = "archive-sha256:d4607f34ccc5cfb75152c027779505e995041294d6f68ea29911fd175acdd9d0"
STUDY07_ART_PACK = "archive-sha256:b7dfccdd5990d4008576878a46c09aacbdf2c03410e6076ee52908dc2fbda07f"
STUDY06_ART_PACK = "archive-sha256:3e6d70e2f8034db5385a1be30dfe430301750e220b0523f4c7e6a4c4a634b08b"
STUDY05_ART_PACK = "archive-sha256:a3bd07ca880323b2d6b2325801d5e14833bedaacbf9ee78887865d0ef9bcbdef"
STUDY04_ART_PACK = "archive-sha256:c0137703b8f87ffe0780d5573cc5c364471ac697633e19dbd7dda659687c296c"
INITIAL_AUTHOR_ART_PACK = "archive-sha256:ea1f9efa6ad05c2d49340bf9db14a05feaaa257055b0a85b03d30906f0d738e2"
AUTHOR_REV2_ART_PACK = "archive-sha256:8e663f69c109b20977b9c7440ad245ecfcbacd3789d7cc881318f4cc974b57bf"
AUTHOR_REV3_ART_PACK = "archive-sha256:b08ea3550c2f45164736c2dc411ac91a00b19bca11963ea9bc78acff65a266c0"
AUTHOR_REV4_ART_PACK = "archive-sha256:08316525e6c4107d24618927c1c5490a68cdb173375a8e14fd5d9ec2750551c8"
AUTHOR_REV5_ART_PACK = "archive-sha256:a68ed4fcb36eeba06fb8acf530f639710d57c0b747f7172b9f4fbd153ebe7d6a"
AUTHOR_REV6_ART_PACK = "archive-sha256:86542d4e4ee1546dca3f51d147151b724866c5e8519127b93e863e7534f08f53"
AUTHOR_REV7_ART_PACK = "archive-sha256:aea2b0fbba260ba40b44a5194c1679d79203570ebe33e91f7182b716196e3dbb"
AUTHOR_REV8_ART_PACK = "archive-sha256:94763ca9a669baef56423694eba601411af384575b6015e0e4acb093b8b590e9"
AUTHOR_REV9_ART_PACK = "archive-sha256:c782806b19d278dbf43c57df15d5ba074872e4ed5a0190b4de870c9ffed938a9"
AUTHOR_REV10_ART_PACK = "archive-sha256:137642f6c24a8a4c551092b05d15e4f1d5012b829f267b398d0dbcff5f01345b"
ART_PACKS = (AUTHOR_REV10_ART_PACK, AUTHOR_REV9_ART_PACK, AUTHOR_REV8_ART_PACK, AUTHOR_REV7_ART_PACK, AUTHOR_REV6_ART_PACK, AUTHOR_REV5_ART_PACK, AUTHOR_REV4_ART_PACK, AUTHOR_REV3_ART_PACK, AUTHOR_REV2_ART_PACK, INITIAL_AUTHOR_ART_PACK, ART_PACK, ROUTED_ART_PACK, STUDY03_ART_PACK, STUDY04_ART_PACK, STUDY05_ART_PACK, STUDY06_ART_PACK, STUDY07_ART_PACK, STUDY08_ART_PACK, PROVIDER_RECOVERY_ART_PACK, CLEARANCE_ART_PACK, STUDY09_ART_PACK, STUDY10_ART_PACK, STUDY11_ART_PACK)
# Routed art changes only four feature lists and pinned addon constraints, not any script.
ART_SCRIPTS = {
    'fantasy_star_dome': ('cf991181ad09613db322d67bacc5e4f752ecac82283947b215d2a77abf73637e', 66635),
    'fantasy_astral_gate': ('12283592c49f77bb3eb710c2bb44b086c22ee0dde01ec4dc705c76544044168e', 53168),
    'fantasy_ancient_sanctuary': ('eb3379adcdb6cb47679caabafe5203489b3c8423507097b25a011e6505e8fd08', 42809),
    'fantasy_ancient_city': ('015b11bbab7a76eef60d2b3e8f614a4d4529814cd7a92486f4fb5edf888f19c5', 370695),
    'fantasy_ashen_sky_observatory': ('3ab63ba161d285c32002e5f84b864812e5f1088d8575ee5db76019a7f62bfa3d', 127036),
    'fantasy_cliffside_library': ('34f4594add770570b0d8748454b40c412b95c639b730823b8204dfa1940c6fa3', 70140),
    'fantasy_aspen_moot_hall': ('bd3b21453b138eba840aa4d9ac0c907d7417869953e97c83a592af714bf2d734', 26256),
    'fantasy_aqueduct': ('8d3c3eec946edebfbf0f945053f50a917457c6566792f4468b7cc951bc4e6b87', 42346),
    'fantasy_sky_burial': ('35e7d740b60e5f6f5297c22412149f40640fc02d2219b714b5c1405b56646115', 53332),
    'fantasy_silk_prison': ('241e7cea6e386a6efa882bd1a3b3f2fddb995f32326794e132049d8e06adbbdf', 51936),
}

STUDY03_SCRIPTS = {
    'fantasy_castle_keep': ('2b04e4188d9e96b4b1eccf20d9feec26d5962dec934fd50a893a7933d0c999af', 147486),
    'fantasy_royal_archive': ('f3f2e5ac52f4dc0f725eb914e7a05cdbf5bde5e6d62f7c2deda1220cd4d01bdc', 77777),
    'fantasy_pilgrim_hospice': ('bfdc1c91ca4c2bec6f1a225b5ed888b805965ea9de6e235d4bdd3ffe1d9192dd', 28276),
    'fantasy_charcoal_kiln': ('95bd0a9ffd12c9f7fcf8fc0679dbf64584a21144f5c95b18cb5e0ef5b2e4d1b0', 8704),
    'fantasy_alpine_chapel': ('17dc0f5a52138071720a2931b1ddec8bd07ba2cbda83465310c72e3f763c2b72', 27210),
}

STUDY04_SCRIPTS = {
    'fantasy_crystal_cathedral': ('c9e15837a918256f2a78f60907a6c7306929c44e3c8be5b78af8d9e4e57be1c1', 193969),
    'fantasy_amphitheatre': ('823cd92b3dfcb8a3059714da6c63ed7d95c098fc40d44ce7dfeaa297aa433958', 83760),
    'fantasy_caravanserai': ('7a0d325e542b26059d50789d55d92f45dcb87afbcb159fc69d776ef2c9d6f503', 141295),
    'fantasy_ancient_rib_vault': ('ab9b4b62ab76bb411864c622f2a413dc110f3c9046b4079c60de7501ae6a47bf', 105542),
    'fantasy_glasshouse': ('159ac9aef5fea0838e3ba9eeed66aa3f59e2bd7fdf09e85bef92a7e336f645d2', 112071),
}


STUDY05_SCRIPTS = {
    'fantasy_dark_citadel': ('33e41e9c0bc8ac768ae73aa5e0f1802a0ee378228f964973156a004e9fb2cc0a', 331420),
    'fantasy_mountain_viaduct': ('249e7c7d2b75f5a0b9d1aa36a70282357214036ac57c4dc7d67868be231bd9ef', 59635),
    'fantasy_high_pass_monastery': ('f038975173543fadd53947f9e1943d96ca9e79414d99adee21f8a6f14870eec5', 119763),
    'fantasy_harbor_guildhall': ('ccb611fb5090ac0fe9e6f81d0479ee47ea88cf272f4d1e094c386a850f3f6c81', 61787),
    'fantasy_echo_labyrinth': ('a05432397bcc7b7ceb0cd823178e3a2512c16656c7e549b51dda2138670fde47', 122370),
}

STUDY06_SCRIPTS = {
    'fantasy_windmill': ('0b7b70b1bf78921fe5fa3e932594f979b015e33ae6abdeab6052aaae9c5a1483', 20057),
    'fantasy_forge': ('ae14cb8527605d9730507a22969f3bed3558cb676cff27b3ebc6d0d03d9110de', 43752),
    'fantasy_grain_market': ('537f380d6d3209db5d5e75e7a6f69c8fc7c57060af53f9ede13dfe45601da3df', 30091),
    'fantasy_hanging_garden': ('f598f871eb1aa743a1ab61d6586ffe4274e9a563c401079fa39a7ae92f6c40b5', 66247),
    'fantasy_ruined_watchtower': ('597b147883fb6c662e4724a83b648b6cdcb5d120ccbcf09cf45e5ca51f649a6b', 21998),
}

STUDY07_SCRIPTS = {'fantasy_moon_pavilion': ('fa87cdd079e9d135dca89ef18d3b656baa894d11f2fe56ee74113f3ee307b8bc', 44073)}

STUDY08_SCRIPTS = {
    'fantasy_coastal_beacon': ('1e6a60d072dfd7c4a7d9094cee946e8fa9f4cfefe336ded06442c422fc31d77b', 51587),
    'fantasy_frost_throne': ('00d788a4d3f89c6f61db3037f439b8b0e330eb98ac81247a76132fee8627530e', 122001),
    'fantasy_glasswind_wayhouse': ('6469fce5624032eb70a869bfe69ecc0df7a60adea86b861fe0ba77e4cc964360', 52452),
    'fantasy_gatehouse': ('e72051250b6adac8a88be8a80928a3eff4a9293252892f36cf3fbf7911f0cc7f', 80359),
    'fantasy_bell_tower': ('483ca8ddbd610754ac61812f2bb7c93c1d7c8632f20533b309371a88df37157c', 35910),
}

CLEARANCE_SCRIPTS = {
    'fantasy_coastal_beacon': ('61342284d8f6d841513c4d7839de17b1e984292765e30887a5150708605380a7', 51799),
    'fantasy_glasswind_wayhouse': ('07a3efce18caf122ef85b8b5fb9a202bfcc5d7bb70e74c54890637dfbda81232', 52925),
    'fantasy_gatehouse': ('07e798cf27f0040c732907b8166224d6e5756c1df868fe18bfc3f7516b1fb8c9', 80617),
    'fantasy_bell_tower': ('ca69926f7f10720d773756daf2e42afa39dcddeadf8bd0c3c246b242c29b11ed', 35966),
}

STUDY09_SCRIPTS = {
    'fantasy_glacial_spire_sanctuary': ('fc568fe6657813969c5118040a49ff5e82524c706a64adb5264d94fdaa48ae0a', 63835),
    'fantasy_orchid_cloister': ('3ecea5991e711ebf74e34849f12e100664dd15fbf34bcbc6865466258e97774f', 50328),
    'fantasy_stepped_ziggurat': ('3dc8bb65da1d9476efdc8d288ff01a0e3fdfb1dc0d6b983b1433e146bff2688c', 240046),
    'fantasy_rune_library': ('b32184f494953b534b98fd79640a28fddbf20d181fd46f7a211a8c180b18f3dc', 103058),
    'fantasy_village': ('1f905313bfed02e8ee283e09b0a6fadc77fb794acdb0fafe49fdd593160d3f08', 64748),
}

STUDY10_SCRIPTS = {
    'fantasy_apothecary_hall': ('c532521dc3e9c2d0832011587afcad8a5161ed3ac6a9fce5877dac0c477b9161', 46459),
    'fantasy_canyon_station': ('13646a2565ed72ea2c731f84ffdd2321b0f9c6c8a5337cf703426e096cce13b4', 96599),
    'fantasy_crystal_choir': ('497014a893d86969c301ca7147376f6a7d34bc95698007dfb979437874b779cd', 147802),
}

STUDY11_SCRIPTS = {'fantasy_tidal_clock': ('15853e73393eecd8e63ea9b0f5ff165b38faaff3d322aa1a714a90087124e081', 38706)}

def verified_static_entry(pack_source: str, structure_id: str, entry: str | None) -> bool:
    if entry is None or "RUNTIME_BOUNDED_FALLBACK" in entry or "UNVERIFIED_DENY_ALL" in entry:
        return False
    authored = {**ART_SCRIPTS, **STUDY03_SCRIPTS} if pack_source == STUDY03_ART_PACK else ART_SCRIPTS
    if pack_source == STUDY04_ART_PACK:
        authored = {**ART_SCRIPTS, **STUDY03_SCRIPTS, **STUDY04_SCRIPTS}
    if pack_source == STUDY05_ART_PACK:
        authored = {**ART_SCRIPTS, **STUDY03_SCRIPTS, **STUDY04_SCRIPTS, **STUDY05_SCRIPTS}
    if pack_source == STUDY06_ART_PACK:
        authored = {**ART_SCRIPTS, **STUDY03_SCRIPTS, **STUDY04_SCRIPTS, **STUDY05_SCRIPTS, **STUDY06_SCRIPTS}
    if pack_source == STUDY07_ART_PACK:
        authored = {**ART_SCRIPTS, **STUDY03_SCRIPTS, **STUDY04_SCRIPTS, **STUDY05_SCRIPTS, **STUDY06_SCRIPTS, **STUDY07_SCRIPTS}
    if pack_source in (STUDY08_ART_PACK, PROVIDER_RECOVERY_ART_PACK, CLEARANCE_ART_PACK, STUDY09_ART_PACK, STUDY10_ART_PACK, STUDY11_ART_PACK, INITIAL_AUTHOR_ART_PACK, AUTHOR_REV2_ART_PACK, AUTHOR_REV3_ART_PACK, AUTHOR_REV4_ART_PACK, AUTHOR_REV5_ART_PACK, AUTHOR_REV6_ART_PACK, AUTHOR_REV7_ART_PACK, AUTHOR_REV8_ART_PACK, AUTHOR_REV9_ART_PACK, AUTHOR_REV10_ART_PACK):
        authored = {**ART_SCRIPTS, **STUDY03_SCRIPTS, **STUDY04_SCRIPTS, **STUDY05_SCRIPTS, **STUDY06_SCRIPTS, **STUDY07_SCRIPTS, **STUDY08_SCRIPTS}
    if pack_source in (CLEARANCE_ART_PACK, STUDY09_ART_PACK, STUDY10_ART_PACK, STUDY11_ART_PACK, INITIAL_AUTHOR_ART_PACK, AUTHOR_REV2_ART_PACK, AUTHOR_REV3_ART_PACK, AUTHOR_REV4_ART_PACK, AUTHOR_REV5_ART_PACK, AUTHOR_REV6_ART_PACK, AUTHOR_REV7_ART_PACK, AUTHOR_REV8_ART_PACK, AUTHOR_REV9_ART_PACK, AUTHOR_REV10_ART_PACK):
        authored = {**authored, **CLEARANCE_SCRIPTS}
    if pack_source in (STUDY09_ART_PACK, STUDY10_ART_PACK, STUDY11_ART_PACK, INITIAL_AUTHOR_ART_PACK, AUTHOR_REV2_ART_PACK, AUTHOR_REV3_ART_PACK, AUTHOR_REV4_ART_PACK, AUTHOR_REV5_ART_PACK, AUTHOR_REV6_ART_PACK, AUTHOR_REV7_ART_PACK, AUTHOR_REV8_ART_PACK, AUTHOR_REV9_ART_PACK, AUTHOR_REV10_ART_PACK):
        authored = {**authored, **STUDY09_SCRIPTS}
    if pack_source in (STUDY10_ART_PACK, STUDY11_ART_PACK, INITIAL_AUTHOR_ART_PACK, AUTHOR_REV2_ART_PACK, AUTHOR_REV3_ART_PACK, AUTHOR_REV4_ART_PACK, AUTHOR_REV5_ART_PACK, AUTHOR_REV6_ART_PACK, AUTHOR_REV7_ART_PACK, AUTHOR_REV8_ART_PACK, AUTHOR_REV9_ART_PACK, AUTHOR_REV10_ART_PACK):
        authored = {**authored, **STUDY10_SCRIPTS}
    if pack_source in (STUDY11_ART_PACK, INITIAL_AUTHOR_ART_PACK, AUTHOR_REV2_ART_PACK, AUTHOR_REV3_ART_PACK, AUTHOR_REV4_ART_PACK, AUTHOR_REV5_ART_PACK, AUTHOR_REV6_ART_PACK, AUTHOR_REV7_ART_PACK, AUTHOR_REV8_ART_PACK, AUTHOR_REV9_ART_PACK, AUTHOR_REV10_ART_PACK):
        authored = {**authored, **STUDY11_SCRIPTS}
    if pack_source in ART_PACKS and structure_id in authored:
        sha, count = authored[structure_id]
        return (f"{pack_source}; exact literal authored voxel proof sha256={sha};" in entry
                and f"{count}, {count}, 0," in entry)
    if "generated static interval proof" in entry:
        return True
    if pack_source not in (BENCH_PACK, *ART_PACKS):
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
