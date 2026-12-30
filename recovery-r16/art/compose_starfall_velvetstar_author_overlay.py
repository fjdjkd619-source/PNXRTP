#!/usr/bin/env python3
"""Compose the 65-profile Starfall and Velvetstar author candidate over exact Study11.

The initial overlay composer is intentionally unchanged. This successor pins
the complete source registry after art revisions and extends only registry
counts and site-selection modes. Starfall remains a crater-specific lab candidate.
Velvetstar gets one conservative dry candidate route on the exact Study11
BROADLEAF_FOREST biome; no origin suitability or placement success is asserted.
No natural generation/client/quality acceptance is asserted.
"""
import argparse
import hashlib
import json
from pathlib import Path
import compose_initial_author_overlay as initial

SOURCE_COUNT=65
CHEST_COUNT=269
ENTRY_COUNT=815
BASE_NATURAL_COUNT=31
NATURAL_COUNT=32
LAB_COUNT=33
PROFILE_SHA256="e5db6cd31fa4e4892d67c9d4f3880373ff125551a4fb01598ad8b70b4d06adb4"
REGISTRY_SHA256="1c7a1596752ceacba25c3138f343868ed9fa766294a10f6183643a7ac5dc2921"
INITIAL_COMPOSER_GIT_BLOB="dbd6bae4e0d8820bed5e1128c70430cc5be72ebe"
PREVIOUS_COMPOSER_GIT_BLOB="f02fd64c8c8f7150b1306d2c7e44a46ced9ff477"
ABYSSAL_COMPOSER_GIT_BLOB="de4dc35d98422e983fac34c9db07a3fe46be68fb"
CHOIR_CRANE_COMPOSER_GIT_BLOB="ba3fc733d60dc95712a12fad10cb7e202ec2debc"
NEW_PROFILES={
    "starfall_shard_sanctuary":("dc2dd9ae7af1f370988969a3322cc54f6e9c8fac13d3b1232659979e63dc7324",4,12,"site_specific_lab"),
    "velvetstar_marionette_theatre":("8199acaa6fc6f4d32b01e807cfb0d5a19df5e4088ba08b052515ded8d95d4216",4,12,"dry_natural"),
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
    pmap=validate_pins((art/"source_profiles.v1.json").read_bytes(),(art/"loot_tables/registry.v1.json").read_bytes(),{pid:(art/"loot_tables"/(pid+".v1.authoring.json")).read_bytes() for pid in NEW_PROFILES})
    # Existing route/guard logic and conservative reach are not altered.
    require(not (set(NEW_PROFILES)&set(initial.NATURAL)) and len(initial.NATURAL)==BASE_NATURAL_COUNT,"initial natural mapping changed")
    require(set(initial.NATURAL)<=set(pmap),"missing natural profile")
    initial.SOURCE_COUNT=SOURCE_COUNT
    initial.CHEST_COUNT=CHEST_COUNT
    initial.ENTRY_COUNT=ENTRY_COUNT
    for pid in ("siltreed_canal_gateworks","abyssal_lantern_exchange","umbral_choir_labyrinth","windlace_crane_court"):
        require(pid in pmap and pid not in initial.NATURAL,"previous lab route drift "+pid)
    require("BROADLEAF_FOREST" not in set(initial.NATURAL.values()),"new natural route duplicates an existing biome")
    initial.NATURAL=dict(initial.NATURAL,velvetstar_marionette_theatre="BROADLEAF_FOREST")
    require(len(initial.NATURAL)==NATURAL_COUNT and len(set(initial.NATURAL.values()))==NATURAL_COUNT,"new natural route count drift")
    initial.FUNCTIONS=dict(initial.FUNCTIONS,**{"siltreed_canal_gateworks":"siltreed_gateworks","abyssal_lantern_exchange":"abyssal_lantern_exchange","umbral_choir_labyrinth":"umbral_choir_labyrinth","windlace_crane_court":"windlace_crane_court","starfall_shard_sanctuary":"starfall_shard_sanctuary","velvetstar_marionette_theatre":"velvetstar_theatre"})
    initial.SITE_TEST=set(initial.SITE_TEST)|{"siltreed_canal_gateworks","windlace_crane_court","starfall_shard_sanctuary"}
    initial.WET_TEST=set(initial.WET_TEST)|{"abyssal_lantern_exchange"}
    initial.EXCAVATION_TEST=set(initial.EXCAVATION_TEST)|{"umbral_choir_labyrinth"}
    require(initial.mode_for("siltreed_canal_gateworks")=="site_specific_lab","wrong Siltreed site mode")
    require(initial.mode_for("abyssal_lantern_exchange")=="wet_lab","wrong Abyssal mode")
    require(initial.mode_for("umbral_choir_labyrinth")=="excavation_lab","wrong Umbral mode")
    require(initial.mode_for("windlace_crane_court")=="site_specific_lab","wrong Windlace mode")
    require(all(initial.mode_for(pid)==mode for pid,(_,_,_,mode) in NEW_PROFILES.items()) and SOURCE_COUNT-len(initial.NATURAL)==LAB_COUNT,"new mode or lab count drift")
    require(not initial.validate(),"exact source-profile/companion validation failed")
    print("R16_STARFALL_VELVETSTAR_OVERLAY_REGISTRY",SOURCE_COUNT,CHEST_COUNT,ENTRY_COUNT,NATURAL_COUNT,LAB_COUNT,{pid:initial.mode_for(pid) for pid in NEW_PROFILES},flush=True)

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
