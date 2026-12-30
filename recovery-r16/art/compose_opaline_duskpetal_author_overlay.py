#!/usr/bin/env python3
"""Compose the 75-profile Opaline and Duskpetal author candidate over exact Study11.

Preserve prior 34 natural routes. Duskpetal is a single additional dry
candidate for MAPLE_GROVE, no duplicate biome mapping. Opaline remains a
registered site-specific lab alias. No native/site/quality acceptance.
All earlier composer versions remain immutable.
"""
import argparse
import hashlib
import json
from pathlib import Path
import compose_initial_author_overlay as initial

SOURCE_COUNT=75
CHEST_COUNT=311
ENTRY_COUNT=941
BASE_NATURAL_COUNT=31
NATURAL_COUNT=35
LAB_COUNT=40
PROFILE_SHA256="b1cb02dcb7402dd7cf4f1e48d6e373fc0e0f91088083fc3d6d2552ea06320f7b"
REGISTRY_SHA256="a739eebdd749bf4cf544d44c93d2e1362533a50ceb9b64f83010ea26a0c7f0bd"
INITIAL_COMPOSER_GIT_BLOB="dbd6bae4e0d8820bed5e1128c70430cc5be72ebe"
PREVIOUS_COMPOSER_GIT_BLOB="f02fd64c8c8f7150b1306d2c7e44a46ced9ff477"
ABYSSAL_COMPOSER_GIT_BLOB="de4dc35d98422e983fac34c9db07a3fe46be68fb"
CHOIR_CRANE_COMPOSER_GIT_BLOB="ba3fc733d60dc95712a12fad10cb7e202ec2debc"
STARFALL_VELVETSTAR_COMPOSER_GIT_BLOB="06d3410d3ff879d6168abc519d5db180b0282815"
AUREWIND_MARIGOLD_COMPOSER_GIT_BLOB="4e06f5f8c206706de59792ce801dd509a7d20acc"
INKSPIRE_ROSETHORN_COMPOSER_GIT_BLOB="92cb4bb791a611f52e28378aeb0133b5519aa31d"
VALEWINE_ASHENBELL_COMPOSER_GIT_BLOB="e3a4cb2cd2a2cb3452f4737b1e9282d192775185"
MARBLEWAKE_ZEPHYRA_COMPOSER_GIT_BLOB="e500299e8c2042c8be7773838220a5a1a3d9ff03"
NEW_PROFILES={
    "opaline_shell_court":("79da61696cb07321896c10b9aef4c4d4f83dd52cb8797d39b0359b1be658b75d",4,12,"site_specific_lab"),
    "duskpetal_lantern_district":("9a15cb7a09a7f3e2ac447473e5682a44ec12e2e99b59ae3dd84363cfa68f21e2",5,15,"dry_natural"),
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
    pmap=validate_pins((art/"source_profiles.v1.json").read_bytes(),(art/"loot_tables/registry.v1.json").read_bytes(),{pid:(art/"loot_tables"/(pid+".v1.authoring.json")).read_bytes() for pid in NEW_PROFILES})
    # Existing route/guard logic and conservative reach are not altered.
    require(not (set(NEW_PROFILES)&set(initial.NATURAL)) and len(initial.NATURAL)==BASE_NATURAL_COUNT,"initial natural mapping changed")
    require(set(initial.NATURAL)<=set(pmap),"missing natural profile")
    initial.SOURCE_COUNT=SOURCE_COUNT
    initial.CHEST_COUNT=CHEST_COUNT
    initial.ENTRY_COUNT=ENTRY_COUNT
    for pid in ("siltreed_canal_gateworks","abyssal_lantern_exchange","umbral_choir_labyrinth","windlace_crane_court","starfall_shard_sanctuary","aurewind_skyport","marigold_archive_stepwell"):
        require(pid in pmap and pid not in initial.NATURAL,"previous lab route drift "+pid)
    additions={"velvetstar_marionette_theatre":"BROADLEAF_FOREST","inkspire_arcane_academy":"OAK_FOREST","rosethorn_labyrinth":"BIRCH_FOREST","duskpetal_lantern_district":"MAPLE_GROVE"}
    require(not (set(additions.values())&set(initial.NATURAL.values())) and len(set(additions.values()))==len(additions),"new natural route duplicates an existing biome")
    initial.NATURAL=dict(initial.NATURAL,**additions)
    require(len(initial.NATURAL)==NATURAL_COUNT and len(set(initial.NATURAL.values()))==NATURAL_COUNT,"new natural route count drift")
    initial.FUNCTIONS=dict(initial.FUNCTIONS,**{"siltreed_canal_gateworks":"siltreed_gateworks","abyssal_lantern_exchange":"abyssal_lantern_exchange","umbral_choir_labyrinth":"umbral_choir_labyrinth","windlace_crane_court":"windlace_crane_court","starfall_shard_sanctuary":"starfall_shard_sanctuary","velvetstar_marionette_theatre":"velvetstar_theatre","aurewind_skyport":"aurewind_skyport","marigold_archive_stepwell":"marigold_stepwell","inkspire_arcane_academy":"inkspire_academy","rosethorn_labyrinth":"rosethorn_labyrinth","valewine_estate":"valewine_estate","ashenbell_foundry":"ashenbell_foundry","marblewake_quarry":"marblewake_quarry","zephyra_singing_arch":"zephyra_singing_arch","opaline_shell_court":"opaline_shell_court","duskpetal_lantern_district":"duskpetal_lantern_district"})
    initial.SITE_TEST=set(initial.SITE_TEST)|{"siltreed_canal_gateworks","windlace_crane_court","starfall_shard_sanctuary","valewine_estate","ashenbell_foundry","zephyra_singing_arch","opaline_shell_court"}
    initial.WET_TEST=set(initial.WET_TEST)|{"abyssal_lantern_exchange"}
    initial.EXCAVATION_TEST=set(initial.EXCAVATION_TEST)|{"umbral_choir_labyrinth","marigold_archive_stepwell","marblewake_quarry"}
    initial.FLYING_TEST=set(initial.FLYING_TEST)|{"aurewind_skyport"}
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
    print("R16_OPALINE_DUSKPETAL_OVERLAY_REGISTRY",SOURCE_COUNT,CHEST_COUNT,ENTRY_COUNT,NATURAL_COUNT,LAB_COUNT,{pid:initial.mode_for(pid) for pid in NEW_PROFILES},flush=True)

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
