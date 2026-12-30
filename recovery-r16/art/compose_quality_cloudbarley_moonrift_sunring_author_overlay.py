#!/usr/bin/env python3
"""Compose the 151-profile quality successor after Cloudbarley, Moonrift and Sunring. Preserve frozen QUALITY56. No native/final site acceptance."""
import argparse
import hashlib
import json
from pathlib import Path
import compose_initial_author_overlay as initial

SOURCE_COUNT=151
CHEST_COUNT=654
ENTRY_COUNT=1970
BASE_NATURAL_COUNT=31
NATURAL_COUNT=58
LAB_COUNT=93
PROFILE_SHA256="7e958e4b394ba014029ada6b5dce986098da581d4ec6afa71b557321732ac0c9"
REGISTRY_SHA256="c3543ae496675a02ad377d04307d852fdda8beeed6aec96e40b861253b765168"
INITIAL_COMPOSER_GIT_BLOB="dbd6bae4e0d8820bed5e1128c70430cc5be72ebe"
PREVIOUS_COMPOSER_GIT_BLOB="f02fd64c8c8f7150b1306d2c7e44a46ced9ff477"
ABYSSAL_COMPOSER_GIT_BLOB="de4dc35d98422e983fac34c9db07a3fe46be68fb"
CHOIR_CRANE_COMPOSER_GIT_BLOB="ba3fc733d60dc95712a12fad10cb7e202ec2debc"
STARFALL_VELVETSTAR_COMPOSER_GIT_BLOB="06d3410d3ff879d6168abc519d5db180b0282815"
AUREWIND_MARIGOLD_COMPOSER_GIT_BLOB="4e06f5f8c206706de59792ce801dd509a7d20acc"
INKSPIRE_ROSETHORN_COMPOSER_GIT_BLOB="92cb4bb791a611f52e28378aeb0133b5519aa31d"
VALEWINE_ASHENBELL_COMPOSER_GIT_BLOB="e3a4cb2cd2a2cb3452f4737b1e9282d192775185"
MARBLEWAKE_ZEPHYRA_COMPOSER_GIT_BLOB="e500299e8c2042c8be7773838220a5a1a3d9ff03"
OPALINE_DUSKPETAL_COMPOSER_GIT_BLOB="024e27a786dd2a8b2a210155070a21b2733251fd"
ONYX_HEARTHROOT_COMPOSER_GIT_BLOB="8c67ab064623880d16cbad7236b64a7953fb74b0"
MOONLIT_COPPERLEAF_COMPOSER_GIT_BLOB="62d0030cafe628d28e0e46505b5324389ba3bfc1"
PEARLWARD_ROSEGLASS_COMPOSER_GIT_BLOB="ecf041613c5072f80028778f2ceb04b735b80884"
SABLEFIRE_CELADON_COMPOSER_GIT_BLOB="133cebee8430ee643af05f595605e76b3bc3be82"
GOSSAMER_WINTER_CROWN_COMPOSER_GIT_BLOB="973e6db0eeda419e8a2a58235bc661d3c136e697"
NIMBUS_OCHRE_FALCON_COMPOSER_GIT_BLOB="9b9f1bb885194dc65675b5509051736cb6ff319d"
MIDSUMMER_ASHWOOD_COMPOSER_GIT_BLOB="636e5674b28c88548da4d3d1ea736dd31f97e9d8"
MOSSBACK_THISTLEWICK_COMPOSER_GIT_BLOB="075ff8cdf0cdd0417bc6f425bdce3a5c4b77ae80"
BLACKGLASS_STARLING_COMPOSER_GIT_BLOB="a5b7d9209ff0ffd00769badec4775c8fc834817e"
PEACOCK_QUILLSTONE_COMPOSER_GIT_BLOB="948897348f2fe487dfbe7781df5f2f765cac453c"
CODEX_STARFISH_COMPOSER_GIT_BLOB="8dfb5fb3466c4b7216043fea7261f23425c99d4b"
CYPRESS_DAWNFORGE_COMPOSER_GIT_BLOB="f0f3d8784ac2cb6e5289a1bb77af2eeb016a3811"
CRESCENT_BLACKAMBER_COMPOSER_GIT_BLOB="28ea62485358a459edce35587ef295f3015dc1ec"
AURELIA_MORROWVEIL_COMPOSER_GIT_BLOB="e62063bd2f3053bda895a7094cd5331bf76f7487"
FROSTFALL_VIOLETGEODE_COMPOSER_GIT_BLOB="e70ab5f91cf9440c2971de36f4f397e348aa9758"
SERPENTCOIL_HELIODOR_COMPOSER_GIT_BLOB="97e5f4d89c8c1c53923b96e108dda485ac6d3f19"
SPIRAL_NORTHWIND_COMPOSER_GIT_BLOB="ead5274c62e29866d15e9696456f207a763440d2"
ROSEWOOD_DUSKGLASS_COMPOSER_GIT_BLOB="5772482637543db3464b0e01ddf066755688d621"
FIVEFOLD_WINDCATCHER_COMPOSER_GIT_BLOB="0fe2ce6c5713833ded6b1cb7f70d82506513b86f"
ELEPHANT_RESONANCE_COMPOSER_GIT_BLOB="1c05348de08291dc4264d38f0369f89ecd1e09cf"
SLUICES_FORUM_COMPOSER_GIT_BLOB="af9d58ec89304d29e71895f0ec63b0671c87d556"
STAGHORN_SCARAB_COMPOSER_GIT_BLOB="f0d7c9d39c23ec45af11ebda72b881f1c1c47362"
HONEYCOMB_GABLE_COMPOSER_GIT_BLOB="9bdbfb2c5404d37505a5bb1f0fdfa6ae6d04ecaf"
SILVERBIRCH_JADERAIN_COMPOSER_GIT_BLOB="422d56bcda6db39cb5f74f4ab76b9fe90c97f4ef"
FROSTCLOCK_SCORPION_COMPOSER_GIT_BLOB="423d20914dd7886a0f24178ca61df09afc2c0a9b"
SUNSTONE_CLOUDSEED_COMPOSER_GIT_BLOB="3fcac41944da50edab3e28d03d7f2b6773a20b38"
WINDGLASS_FALCON_COMPOSER_GIT_BLOB="c6f04aad14f59e05e81aec1b0a070f3480867173"
SILKCROWN_ARTIFICER_COMPOSER_GIT_BLOB="6617b4ccdb2ffd10fbf5b6c2378563a2946cf1db"
SHELL_ROOTSHAFT_COMPOSER_GIT_BLOB="2c549c905d314d04c85a2161666c783ec4a4b26d"
SLED_MYCELIAL_COMPOSER_GIT_BLOB="ba2a3874bec2945acde5414ff21aecfd12f5af77"
SUNDIAL_AMMONITE_COMPOSER_GIT_BLOB="dbf272d3c47cffbfebc8c890141a3daa0e62b318"
SAWYER_LOTUS_COMPOSER_GIT_BLOB="06477fa807a164f16ee626febcc156fcc0a6a209"
CAMEL_OCTOPUS_COMPOSER_GIT_BLOB="fc2c056e5cdddc9b2d736f37375f0efaf05a6f9b"
RUBY_LAPIS_COMPOSER_GIT_BLOB="9d4d5606eb69217c464697f9a82572c02f4a59c7"
ICEBOUND_BLACKROSE_COMPOSER_GIT_BLOB="4b0416b0007e3ae52ea7c02cdd121e20e89398e1"
MOSAIC_STARVINE_COMPOSER_GIT_BLOB="d3401add3dff167d3cbec4788ab80655f2d339a2"
RAINLEAF_SEVEN_GATE_COMPOSER_GIT_BLOB="accf0e9cec92caa61e82dba884bdd26c04b90a92"
PHOENIX_NINEFOLD_COMPOSER_GIT_BLOB="1132ceb0224e66b867f7bfd5d9a8c3322a994706"
QUALITY_PASS1_COMPOSER_GIT_BLOB="7f0bc5f32502f09b4453c110f485a840f40c20d3"
QUALITY_PASS2_COMPOSER_GIT_BLOB="43f72eb20754b9c74d86ceae0493937130605b26"
QUALITY_PASS3_COMPOSER_GIT_BLOB="c62770b48d748f72b1aaa186527679d562e931e5"
QUALITY_PASS4_COMPOSER_GIT_BLOB="5f69969344277c5da722540232900300abc3ecae"
QUALITY_PASS5_COMPOSER_GIT_BLOB="14517fa9ea218a830799e93616772fdc2d89a48a"
QUALITY_PASS6_COMPOSER_GIT_BLOB="2ecbfccfe89b161827437af287cbf2950b7c4732"
QUALITY_PASS7_COMPOSER_GIT_BLOB="40ed08b8f34bfaa4ba1fed22b1d9a8aa5a628c6a"
QUALITY_PASS8_COMPOSER_GIT_BLOB="1743ad33560c7ed48b1869ff31b4ea2420fe9b9c"
QUALITY_PASS9_COMPOSER_GIT_BLOB="968cf1371f3864d173796f64b62308fbef7faf4f"
QUALITY_PASS10_COMPOSER_GIT_BLOB="787e47a62f75362755ef6de267dddd46b8663b20"
QUALITY_PASS11_COMPOSER_GIT_BLOB="d12c23505659c86f651a5409db0725a2e54111b9"
QUALITY_PASS12_COMPOSER_GIT_BLOB="c048d587037a381d03682c45bb6eb524e9111d2b"
QUALITY_PASS13_COMPOSER_GIT_BLOB="2f3d0b5ab9c3059601a8a6a5db1bfb962fde9834"
QUALITY_PASS14_COMPOSER_GIT_BLOB="ac040b9d2c6433f52588de5ea88d26b5e6815e5f"
QUALITY_PASS15_COMPOSER_GIT_BLOB="a9b45975b30def6acdd60083ab93ba275f2f1e44"
QUALITY_PASS16_COMPOSER_GIT_BLOB="188208a55f745208144fcb20051bb9b646de7eb2"
QUALITY_PASS17_COMPOSER_GIT_BLOB="c60de0dcbfbe3a6061db0d6ddc196cf91b6bc369"
QUALITY_PASS18_COMPOSER_GIT_BLOB="f013a852849ecb658f22f07e347e788a21a4835d"
QUALITY_PASS19_COMPOSER_GIT_BLOB="c82a80ad62b96a293168bcae08c053f15244af99"
QUALITY_PASS20_COMPOSER_GIT_BLOB="068872ebb2703ae68611df6a37ce2ba4319992e4"
NEW_PROFILES={
    "golden_phoenix_ascension_citadel":("73d5af7f8d726cace7a1cd1af8ccc4c8b94f1a34322335be1cec714614f88e96",6,18,"excavation_lab"),
    "ivory_ninefold_bridge_city":("03cbf304b2ef188ee7c175a98579e153e286f9eba047c9d20074f77aa89b8e74",8,24,"excavation_lab"),
}

def require(condition,message):
    if not condition:raise ValueError(message)

def sha256(data):return hashlib.sha256(data).hexdigest()

def validate_pins(profiles_bytes,registry_bytes,new_companions):
    require(sha256(profiles_bytes)==PROFILE_SHA256,"wrong pinned source profile manifest")
    require(sha256(registry_bytes)==REGISTRY_SHA256,"wrong pinned author loot registry")
    require(set(new_companions)==set(NEW_PROFILES),"wrong new companion set")
    profiles=json.loads(profiles_bytes)["profiles"]
    registry=json.loads(registry_bytes)
    records=registry["files"]
    require(len(profiles)==len(records)==SOURCE_COUNT,"source/registry count drift")
    pmap={p["profileId"]:p for p in profiles}
    lmap={r["path"]:r for r in records}
    require(len(pmap)==len(lmap)==SOURCE_COUNT,"duplicate source or loot path")
    require(set(p["lootCompanionPath"] for p in profiles)==set(lmap),"profile/registry path divergence")
    for p in profiles:
        r=lmap[p["lootCompanionPath"]]
        require(p["sourcePath"]==r["sourcePath"] and p["featureRootId"]==r["structureId"] and p["expectedChestCount"]==r["tableCount"],"mismatched source/loot identity")
    require(sum(p["expectedChestCount"] for p in profiles)==sum(r["tableCount"] for r in records)==CHEST_COUNT==registry["expectedChestCount"],"chest count drift")
    require(sum(r["entryCount"] for r in records)==ENTRY_COUNT==registry["expectedEntryCount"],"entry count drift")
    require(registry["expectedFileCount"]==SOURCE_COUNT,"registry file count drift")
    for pid,(pin,chests,entries,mode) in NEW_PROFILES.items():
        data=new_companions[pid]
        require(sha256(data)==pin,"wrong pinned "+pid+" companion")
        require(pid in pmap and pmap[pid]["expectedChestCount"]==chests,"new profile absent "+pid)
        companion=json.loads(data)
        require(companion["structure"]["id"]==pmap[pid]["featureRootId"] and len(companion["tables"])==chests,"identity drift "+pid)
        require(sum(len(t["entries"]) for t in companion["tables"])==entries,"probability count drift "+pid)
    return pmap

def configure():
    art=initial.ART
    require(initial.git_blob_sha1(Path(initial.__file__).read_bytes())==INITIAL_COMPOSER_GIT_BLOB,"immutable e7eb composer changed")
    require(initial.git_blob_sha1((art/"compose_siltreed_author_overlay.py").read_bytes())==PREVIOUS_COMPOSER_GIT_BLOB,"immutable Siltreed composer changed")
    require(initial.git_blob_sha1((art/"compose_abyssal_author_overlay.py").read_bytes())==ABYSSAL_COMPOSER_GIT_BLOB,"immutable Abyssal composer changed")
    require(initial.git_blob_sha1((art/"compose_choir_crane_author_overlay.py").read_bytes())==CHOIR_CRANE_COMPOSER_GIT_BLOB,"immutable Choir/Crane composer changed")
    require(initial.git_blob_sha1((art/"compose_starfall_velvetstar_author_overlay.py").read_bytes())==STARFALL_VELVETSTAR_COMPOSER_GIT_BLOB,"immutable Starfall/Velvetstar composer changed")
    require(initial.git_blob_sha1((art/"compose_aurewind_marigold_author_overlay.py").read_bytes())==AUREWIND_MARIGOLD_COMPOSER_GIT_BLOB,"immutable Aurewind/Marigold composer changed")
    require(initial.git_blob_sha1((art/"compose_inkspire_rosethorn_author_overlay.py").read_bytes())==INKSPIRE_ROSETHORN_COMPOSER_GIT_BLOB,"immutable Inkspire/Rosethorn composer changed")
    require(initial.git_blob_sha1((art/"compose_valewine_ashenbell_author_overlay.py").read_bytes())==VALEWINE_ASHENBELL_COMPOSER_GIT_BLOB,"immutable Valewine/Ashenbell composer changed")
    require(initial.git_blob_sha1((art/"compose_marblewake_zephyra_author_overlay.py").read_bytes())==MARBLEWAKE_ZEPHYRA_COMPOSER_GIT_BLOB,"immutable Marblewake/Zephyra composer changed")
    require(initial.git_blob_sha1((art/"compose_opaline_duskpetal_author_overlay.py").read_bytes())==OPALINE_DUSKPETAL_COMPOSER_GIT_BLOB,"immutable Opaline/Duskpetal composer changed")
    require(initial.git_blob_sha1((art/"compose_onyx_hearthroot_author_overlay.py").read_bytes())==ONYX_HEARTHROOT_COMPOSER_GIT_BLOB,"immutable Onyx/Hearthroot composer changed")
    require(initial.git_blob_sha1((art/"compose_moonlit_copperleaf_author_overlay.py").read_bytes())==MOONLIT_COPPERLEAF_COMPOSER_GIT_BLOB,"immutable Moonlit/Copperleaf composer changed")
    require(initial.git_blob_sha1((art/"compose_pearlward_roseglass_author_overlay.py").read_bytes())==PEARLWARD_ROSEGLASS_COMPOSER_GIT_BLOB,"immutable Pearlward/Roseglass composer changed")
    require(initial.git_blob_sha1((art/"compose_sablefire_celadon_author_overlay.py").read_bytes())==SABLEFIRE_CELADON_COMPOSER_GIT_BLOB,"immutable Sablefire/Celadon composer changed")
    require(initial.git_blob_sha1((art/"compose_gossamer_winter_crown_author_overlay.py").read_bytes())==GOSSAMER_WINTER_CROWN_COMPOSER_GIT_BLOB,"immutable Gossamer/Winter Crown composer changed")
    require(initial.git_blob_sha1((art/"compose_nimbus_ochre_falcon_author_overlay.py").read_bytes())==NIMBUS_OCHRE_FALCON_COMPOSER_GIT_BLOB,"immutable Nimbus/Ochre composer changed")
    require(initial.git_blob_sha1((art/"compose_midsummer_ashwood_author_overlay.py").read_bytes())==MIDSUMMER_ASHWOOD_COMPOSER_GIT_BLOB,"immutable Midsummer/Ashwood composer changed")
    require(initial.git_blob_sha1((art/"compose_mossback_thistlewick_author_overlay.py").read_bytes())==MOSSBACK_THISTLEWICK_COMPOSER_GIT_BLOB,"immutable Mossback/Thistlewick composer changed")
    require(initial.git_blob_sha1((art/"compose_blackglass_starling_author_overlay.py").read_bytes())==BLACKGLASS_STARLING_COMPOSER_GIT_BLOB,"immutable Blackglass/Starling composer changed")
    require(initial.git_blob_sha1((art/"compose_peacock_quillstone_author_overlay.py").read_bytes())==PEACOCK_QUILLSTONE_COMPOSER_GIT_BLOB,"immutable Peacock/Quillstone composer changed")
    require(initial.git_blob_sha1((art/"compose_codex_starfish_author_overlay.py").read_bytes())==CODEX_STARFISH_COMPOSER_GIT_BLOB,"immutable Codex/Starfish composer changed")
    require(initial.git_blob_sha1((art/"compose_cypress_dawnforge_author_overlay.py").read_bytes())==CYPRESS_DAWNFORGE_COMPOSER_GIT_BLOB,"immutable Cypress/Dawnforge composer changed")
    require(initial.git_blob_sha1((art/"compose_crescent_blackamber_author_overlay.py").read_bytes())==CRESCENT_BLACKAMBER_COMPOSER_GIT_BLOB,"immutable Crescent/Blackamber composer changed")
    require(initial.git_blob_sha1((art/"compose_aurelia_morrowveil_author_overlay.py").read_bytes())==AURELIA_MORROWVEIL_COMPOSER_GIT_BLOB,"immutable Aurelia/Morrowveil composer changed")
    require(initial.git_blob_sha1((art/"compose_frostfall_violetgeode_author_overlay.py").read_bytes())==FROSTFALL_VIOLETGEODE_COMPOSER_GIT_BLOB,"immutable Frostfall/Violetgeode composer changed")
    require(initial.git_blob_sha1((art/"compose_serpentcoil_heliodor_author_overlay.py").read_bytes())==SERPENTCOIL_HELIODOR_COMPOSER_GIT_BLOB,"immutable Serpentcoil/Heliodor composer changed")
    require(initial.git_blob_sha1((art/"compose_spiral_northwind_author_overlay.py").read_bytes())==SPIRAL_NORTHWIND_COMPOSER_GIT_BLOB,"immutable Spiral/Northwind composer changed")
    require(initial.git_blob_sha1((art/"compose_rosewood_duskglass_author_overlay.py").read_bytes())==ROSEWOOD_DUSKGLASS_COMPOSER_GIT_BLOB,"immutable Rosewood/Duskglass composer changed")
    require(initial.git_blob_sha1((art/"compose_fivefold_windcatcher_author_overlay.py").read_bytes())==FIVEFOLD_WINDCATCHER_COMPOSER_GIT_BLOB,"immutable Fivefold/Windcatcher composer changed")
    require(initial.git_blob_sha1((art/"compose_elephant_resonance_author_overlay.py").read_bytes())==ELEPHANT_RESONANCE_COMPOSER_GIT_BLOB,"immutable Elephant/Resonance composer changed")
    require(initial.git_blob_sha1((art/"compose_sluices_forum_author_overlay.py").read_bytes())==SLUICES_FORUM_COMPOSER_GIT_BLOB,"immutable Sluices/Forum composer changed")
    require(initial.git_blob_sha1((art/"compose_staghorn_scarab_author_overlay.py").read_bytes())==STAGHORN_SCARAB_COMPOSER_GIT_BLOB,"immutable Staghorn/Scarab composer changed")
    require(initial.git_blob_sha1((art/"compose_honeycomb_gable_author_overlay.py").read_bytes())==HONEYCOMB_GABLE_COMPOSER_GIT_BLOB,"immutable Honeycomb/Gable composer changed")
    require(initial.git_blob_sha1((art/"compose_silverbirch_jaderain_author_overlay.py").read_bytes())==SILVERBIRCH_JADERAIN_COMPOSER_GIT_BLOB,"immutable Silver Birch/Jade Rain composer changed")
    require(initial.git_blob_sha1((art/"compose_frostclock_scorpion_author_overlay.py").read_bytes())==FROSTCLOCK_SCORPION_COMPOSER_GIT_BLOB,"immutable Frostclock/Scorpion composer changed")
    require(initial.git_blob_sha1((art/"compose_sunstone_cloudseed_author_overlay.py").read_bytes())==SUNSTONE_CLOUDSEED_COMPOSER_GIT_BLOB,"immutable Sunstone/Cloudseed composer changed")
    require(initial.git_blob_sha1((art/"compose_windglass_falcon_author_overlay.py").read_bytes())==WINDGLASS_FALCON_COMPOSER_GIT_BLOB,"immutable Windglass/Falcon composer changed")
    require(initial.git_blob_sha1((art/"compose_silkcrown_artificer_author_overlay.py").read_bytes())==SILKCROWN_ARTIFICER_COMPOSER_GIT_BLOB,"immutable Silk Crown/Artificer composer changed")
    require(initial.git_blob_sha1((art/"compose_shell_rootshaft_author_overlay.py").read_bytes())==SHELL_ROOTSHAFT_COMPOSER_GIT_BLOB,"immutable Shell/Rootshaft composer changed")
    require(initial.git_blob_sha1((art/"compose_sled_mycelial_author_overlay.py").read_bytes())==SLED_MYCELIAL_COMPOSER_GIT_BLOB,"immutable Sled/Mycelial composer changed")
    require(initial.git_blob_sha1((art/"compose_sundial_ammonite_author_overlay.py").read_bytes())==SUNDIAL_AMMONITE_COMPOSER_GIT_BLOB,"immutable Sundial/Ammonite composer changed")
    require(initial.git_blob_sha1((art/"compose_sawyer_lotus_author_overlay.py").read_bytes())==SAWYER_LOTUS_COMPOSER_GIT_BLOB,"immutable Sawyer/Lotus composer changed")
    require(initial.git_blob_sha1((art/"compose_camel_octopus_author_overlay.py").read_bytes())==CAMEL_OCTOPUS_COMPOSER_GIT_BLOB,"immutable Camel/Octopus composer changed")
    require(initial.git_blob_sha1((art/"compose_ruby_lapis_author_overlay.py").read_bytes())==RUBY_LAPIS_COMPOSER_GIT_BLOB,"immutable Ruby/Lapis composer changed")
    require(initial.git_blob_sha1((art/"compose_icebound_blackrose_author_overlay.py").read_bytes())==ICEBOUND_BLACKROSE_COMPOSER_GIT_BLOB,"immutable Icebound/Blackrose composer changed")
    require(initial.git_blob_sha1((art/"compose_mosaic_starvine_author_overlay.py").read_bytes())==MOSAIC_STARVINE_COMPOSER_GIT_BLOB,"immutable Mosaic/Starvine composer changed")
    require(initial.git_blob_sha1((art/"compose_rainleaf_seven_gate_author_overlay.py").read_bytes())==RAINLEAF_SEVEN_GATE_COMPOSER_GIT_BLOB,"immutable Rainleaf/Seven Gate composer changed")
    require(initial.git_blob_sha1((art/"compose_phoenix_ninefold_author_overlay.py").read_bytes())==PHOENIX_NINEFOLD_COMPOSER_GIT_BLOB,"immutable Phoenix/Ninefold composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_aurelia_gloamvault_umbral_author_overlay.py").read_bytes())==QUALITY_PASS1_COMPOSER_GIT_BLOB,"immutable quality pass 1 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_everbloom_dawnwater_astral_author_overlay.py").read_bytes())==QUALITY_PASS2_COMPOSER_GIT_BLOB,"immutable quality pass 2 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_nimbus_ninefold_ammonite_author_overlay.py").read_bytes())==QUALITY_PASS3_COMPOSER_GIT_BLOB,"immutable quality pass 3 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_starvine_phoenix_jaderain_author_overlay.py").read_bytes())==QUALITY_PASS4_COMPOSER_GIT_BLOB,"immutable quality pass 4 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_asteria_blackrose_lapis_author_overlay.py").read_bytes())==QUALITY_PASS5_COMPOSER_GIT_BLOB,"immutable quality pass 5 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_hollow_amber_emberwadi_author_overlay.py").read_bytes())==QUALITY_PASS6_COMPOSER_GIT_BLOB,"immutable quality pass 6 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_heron_moonmoth_author_overlay.py").read_bytes())==QUALITY_PASS7_COMPOSER_GIT_BLOB,"immutable quality pass 7 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_artificer_sablefire_morrowveil_author_overlay.py").read_bytes())==QUALITY_PASS8_COMPOSER_GIT_BLOB,"immutable quality pass 8 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_violet_rosewood_mycelial_author_overlay.py").read_bytes())==QUALITY_PASS9_COMPOSER_GIT_BLOB,"immutable quality pass 9 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_heliodor_crescent_staghorn_author_overlay.py").read_bytes())==QUALITY_PASS10_COMPOSER_GIT_BLOB,"immutable quality pass 10 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_scorpion_mariner_sluices_author_overlay.py").read_bytes())==QUALITY_PASS11_COMPOSER_GIT_BLOB,"immutable quality pass 11 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_rimepass_winter_orrery_author_overlay.py").read_bytes())==QUALITY_PASS12_COMPOSER_GIT_BLOB,"immutable quality pass 12 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_scarab_honeycomb_rootshaft_author_overlay.py").read_bytes())==QUALITY_PASS13_COMPOSER_GIT_BLOB,"immutable quality pass 13 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_blackamber_blackthorn_frostfall_author_overlay.py").read_bytes())==QUALITY_PASS14_COMPOSER_GIT_BLOB,"immutable quality pass 14 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_serpent_spiral_northwind_author_overlay.py").read_bytes())==QUALITY_PASS15_COMPOSER_GIT_BLOB,"immutable quality pass 15 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_duskglass_elephant_resonance_author_overlay.py").read_bytes())==QUALITY_PASS16_COMPOSER_GIT_BLOB,"immutable quality pass 16 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_ravencrag_windcatcher_warden_author_overlay.py").read_bytes())==QUALITY_PASS17_COMPOSER_GIT_BLOB,"immutable quality pass 17 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_ochreforum_falcon_codex_author_overlay.py").read_bytes())==QUALITY_PASS18_COMPOSER_GIT_BLOB,"immutable quality pass 18 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_lotus_cypress_octopus_author_overlay.py").read_bytes())==QUALITY_PASS19_COMPOSER_GIT_BLOB,"immutable quality pass 19 composer changed")
    require(initial.git_blob_sha1((art/"compose_quality_silversong_deepglass_tidebreak_author_overlay.py").read_bytes())==QUALITY_PASS20_COMPOSER_GIT_BLOB,"immutable quality pass 20 composer changed")
    pmap=validate_pins((art/"source_profiles.v1.json").read_bytes(),(art/"loot_tables/registry.v1.json").read_bytes(),{pid:(art/"loot_tables"/(pid+".v1.authoring.json")).read_bytes() for pid in NEW_PROFILES})
    # Existing route/guard logic and conservative reach are not altered.
    require(not (set(NEW_PROFILES)&set(initial.NATURAL)) and len(initial.NATURAL)==BASE_NATURAL_COUNT,"initial natural mapping changed")
    require(set(initial.NATURAL)<=set(pmap),"missing natural profile")
    initial.SOURCE_COUNT=SOURCE_COUNT
    initial.CHEST_COUNT=CHEST_COUNT
    initial.ENTRY_COUNT=ENTRY_COUNT
    for pid in ("siltreed_canal_gateworks","abyssal_lantern_exchange","umbral_choir_labyrinth","windlace_crane_court","starfall_shard_sanctuary","aurewind_skyport","marigold_archive_stepwell"):
        require(pid in pmap and pid not in initial.NATURAL,"previous lab route drift "+pid)
    additions={"velvetstar_marionette_theatre":"BROADLEAF_FOREST","inkspire_arcane_academy":"OAK_FOREST","rosethorn_labyrinth":"BIRCH_FOREST","duskpetal_lantern_district":"MAPLE_GROVE","onyx_ivory_stratagem_court":"FANTASY_WHISPERING_VALLEYS","hearthroot_feast_hall":"ASPEN_FOREST","copperleaf_royal_mint":"YELLOW_MAPLE_GROVE","roseglass_herbal_cloister":"RED_MAPLE_GROVE","celadon_rice_shrine_village":"MONSOON_FOREST","gossamer_spire_silk_guild":"GALLERY_FOREST","winters_crown_ice_palace":"SNOWY_PLAINS","ochre_falcon_stair_sanctuary":"BADLANDS","frostclock_guild_market":"SNOWY_MEADOW","sunstone_kiln_district":"SAVANNA","cloudseed_arboreal_repository":"CLOUD_FOREST","diksam_windglass_beacon":"DIKSAM_PLATEAU","steppe_falcon_caravan_belfry":"COLD_STEPPE","steppe_silk_crown_bazaar":"STEPPE","pearlescent_tide_shell_theatre":"PEARLESCENT_DESERT","tundra_aurora_sled_refuge":"TUNDRA","savanna_sundial_caravan_court":"GRASS_SAVANNA","pine_barrens_sawyer_guild":"PINE_BARRENS","rocky_desert_camel_hospice":"ROCKY_DESERT","red_desert_ruby_gate_bazaar":"RED_DESERT","snowy_badlands_icebound_rampart":"SNOWY_BADLANDS","orange_desert_mosaic_guild":"ORANGE_DESERT","bamboo_rainleaf_tea_academy":"BAMBOO_JUNGLE"}
    require(not (set(additions.values())&set(initial.NATURAL.values())) and len(set(additions.values()))==len(additions),"new natural route duplicates an existing biome")
    initial.NATURAL=dict(initial.NATURAL,**additions)
    require(len(initial.NATURAL)==NATURAL_COUNT and len(set(initial.NATURAL.values()))==NATURAL_COUNT,"new natural route count drift")
    initial.FUNCTIONS=dict(initial.FUNCTIONS,**{"siltreed_canal_gateworks":"siltreed_gateworks","abyssal_lantern_exchange":"abyssal_lantern_exchange","umbral_choir_labyrinth":"umbral_choir_labyrinth","windlace_crane_court":"windlace_crane_court","starfall_shard_sanctuary":"starfall_shard_sanctuary","velvetstar_marionette_theatre":"velvetstar_theatre","aurewind_skyport":"aurewind_skyport","marigold_archive_stepwell":"marigold_stepwell","inkspire_arcane_academy":"inkspire_academy","rosethorn_labyrinth":"rosethorn_labyrinth","valewine_estate":"valewine_estate","ashenbell_foundry":"ashenbell_foundry","marblewake_quarry":"marblewake_quarry","zephyra_singing_arch":"zephyra_singing_arch","opaline_shell_court":"opaline_shell_court","duskpetal_lantern_district":"duskpetal_lantern_district","onyx_ivory_stratagem_court":"onyx_ivory_stratagem_court","hearthroot_feast_hall":"hearthroot_feast_hall","moonlit_aqueduct_gardens":"moonlit_aqueduct_gardens","copperleaf_royal_mint":"copperleaf_royal_mint","pearlward_sunken_observatory":"pearlward_sunken_observatory","roseglass_herbal_cloister":"roseglass_herbal_cloister","sablefire_caldera_fortress":"sablefire_caldera_fortress","celadon_rice_shrine_village":"celadon_rice_shrine_village","gossamer_spire_silk_guild":"gossamer_spire_silk_guild","winters_crown_ice_palace":"winters_crown_ice_palace","nimbus_hollow_flying_district":"nimbus_hollow_flying_district","ochre_falcon_stair_sanctuary":"ochre_falcon_stair_sanctuary"})
    initial.SITE_TEST=set(initial.SITE_TEST)|{"siltreed_canal_gateworks","windlace_crane_court","starfall_shard_sanctuary","valewine_estate","ashenbell_foundry","zephyra_singing_arch","opaline_shell_court","moonlit_aqueduct_gardens","sablefire_caldera_fortress"}
    initial.WET_TEST=set(initial.WET_TEST)|{"abyssal_lantern_exchange","pearlward_sunken_observatory"}
    initial.EXCAVATION_TEST=set(initial.EXCAVATION_TEST)|{"umbral_choir_labyrinth","marigold_archive_stepwell","marblewake_quarry","midsummer_carousel","ashwood_dragon_stave_church","mossback_turtle_caravan_hall","thistlewick_crooked_apothecary","blackglass_dragon_gate","starling_bellflower_hospice","emerald_peacock_court","quillstone_postal_exchange","ivory_codex_hall","coral_starfish_harbor_guild","cypress_nine_tier_pagoda","dawnforge_anvil_guild","silver_crescent_moon_palace","blackamber_cliff_mausoleum","aurelia_hanging_cliff_city","morrowveil_labyrinth_castle","frostfall_terrace_abbey","violet_geode_mountain_academy","serpentcoil_canal_citadel","heliodor_lantern_citadel","obsidian_spiral_archive","northwind_longship_mead_palace","rosewood_root_maze_sanctuary","duskglass_star_compass_citadel","fivefold_hand_sanctuary","saffron_windcatcher_palace","ivory_elephant_palace","black_opal_resonance_cathedral","seven_sluices_hydraulic_citadel","ochre_amphitheatre_forum","staghorn_crown_monastery","golden_scarab_tomb_city","amber_honeycomb_fortress","mariners_gable_canal_exchange","silver_birch_seven_cupola_monastery","jade_rain_pyramid_city","obsidian_scorpion_bastion","gilded_artificer_vault_labyrinth","amethyst_rootshaft_mining_city","mycelial_alchemy_undercity","ammonite_fossil_university","jade_lotus_water_sanctuary","cobalt_octopus_archive","lapis_cascading_garden_palace","blackrose_lantern_city","amber_seven_gate_labyrinth","golden_phoenix_ascension_citadel","ivory_ninefold_bridge_city"}
    initial.FLYING_TEST=set(initial.FLYING_TEST)|{"aurewind_skyport","nimbus_hollow_flying_district","starvine_hanging_vineyard"}
    require(initial.mode_for("siltreed_canal_gateworks")=="site_specific_lab","wrong Siltreed site mode")
    require(initial.mode_for("abyssal_lantern_exchange")=="wet_lab","wrong Abyssal mode")
    require(initial.mode_for("umbral_choir_labyrinth")=="excavation_lab","wrong Umbral mode")
    require(initial.mode_for("windlace_crane_court")=="site_specific_lab","wrong Windlace mode")
    require(initial.mode_for("starfall_shard_sanctuary")=="site_specific_lab","wrong Starfall mode")
    require(initial.mode_for("velvetstar_marionette_theatre")=="dry_natural","wrong Velvetstar mode")
    require(initial.mode_for("aurewind_skyport")=="floating_lab","wrong Aurewind mode")
    require(initial.mode_for("marigold_archive_stepwell")=="excavation_lab","wrong Marigold mode")
    require(all(initial.mode_for(pid)==mode for pid,(_,_,_,mode) in NEW_PROFILES.items()) and SOURCE_COUNT-len(initial.NATURAL)==LAB_COUNT,"new mode or lab count drift")
    require(not initial.validate(),"exact source-profile/companion validation failed")
    print("R16_QUALITY_151_PASS21_OVERLAY_REGISTRY",SOURCE_COUNT,CHEST_COUNT,ENTRY_COUNT,NATURAL_COUNT,LAB_COUNT,{pid:initial.mode_for(pid) for pid in NEW_PROFILES},flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-registry",action="store_true")
    for name in ("base","output","proof"):parser.add_argument(name,type=Path,nargs="?")
    parser.add_argument("--archive",type=Path)
    args=parser.parse_args()
    configure()
    if not args.check_registry:
        require(all((args.base,args.output,args.proof)),"base/output/proof required unless --check-registry")
        initial.compose(args.base,args.output,args.proof,args.archive)
