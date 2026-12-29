#!/usr/bin/env python3
"""Compose the 61-profile Abyssal author candidate over exact Study11.

The initial overlay composer is intentionally unchanged. This successor pins
the complete source registry after art revisions and extends only registry
counts and site-selection mode. Siltreed and Abyssal remain unreferenced lab-only
candidates: graded canals and submerged habitats require native site witnesses.
No natural generation/client/quality acceptance is asserted.
"""
import argparse
import hashlib
import json
from pathlib import Path
import compose_initial_author_overlay as initial

SOURCE_COUNT=61
CHEST_COUNT=254
ENTRY_COUNT=770
NATURAL_COUNT=31
LAB_COUNT=30
PROFILE_SHA256="067b7e82f51675aa570cdb009fd97db7d37ba45c19d2316235919d841331edf3"
REGISTRY_SHA256="6b8188ed5551c1dd6af40e256ce8d455d296abe7d69fb8e8e8dd57a7f382f15b"
INITIAL_COMPOSER_GIT_BLOB="dbd6bae4e0d8820bed5e1128c70430cc5be72ebe"
PREVIOUS_COMPOSER_GIT_BLOB="f02fd64c8c8f7150b1306d2c7e44a46ced9ff477"
NEW_PROFILE="abyssal_lantern_exchange"
NEW_COMPANION_SHA256="a10582bb46282786f8cbeabfca573196eee29dc446c673c845e30fafb875b88f"

def require(condition,message):
    if not condition:raise ValueError(message)

def sha256(data):return hashlib.sha256(data).hexdigest()

def validate_pins(profiles_bytes,registry_bytes,new_companion_bytes):
    require(sha256(profiles_bytes)==PROFILE_SHA256,"wrong pinned source profile manifest")
    require(sha256(registry_bytes)==REGISTRY_SHA256,"wrong pinned author loot registry")
    require(sha256(new_companion_bytes)==NEW_COMPANION_SHA256,"wrong pinned Abyssal companion")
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
    require(NEW_PROFILE in pmap and pmap[NEW_PROFILE]["expectedChestCount"]==4,"Abyssal profile absent")
    companion=json.loads(new_companion_bytes)
    require(companion["structure"]["id"]==pmap[NEW_PROFILE]["featureRootId"] and len(companion["tables"])==4,"Abyssal identity drift")
    require(sum(len(t["entries"]) for t in companion["tables"])==12,"Abyssal probability count drift")
    return pmap

def configure():
    art=initial.ART
    require(initial.git_blob_sha1(Path(initial.__file__).read_bytes())==INITIAL_COMPOSER_GIT_BLOB,"immutable e7eb composer changed")
    require(initial.git_blob_sha1((art/"compose_siltreed_author_overlay.py").read_bytes())==PREVIOUS_COMPOSER_GIT_BLOB,"immutable Siltreed composer changed")
    pmap=validate_pins((art/"source_profiles.v1.json").read_bytes(),(art/"loot_tables/registry.v1.json").read_bytes(),(art/"loot_tables/abyssal_lantern_exchange.v1.authoring.json").read_bytes())
    # Existing route/guard logic and conservative reach are not altered.
    require(NEW_PROFILE not in initial.NATURAL and len(initial.NATURAL)==NATURAL_COUNT,"initial natural mapping changed")
    require(set(initial.NATURAL)<=set(pmap),"missing natural profile")
    initial.SOURCE_COUNT=SOURCE_COUNT
    initial.CHEST_COUNT=CHEST_COUNT
    initial.ENTRY_COUNT=ENTRY_COUNT
    require("siltreed_canal_gateworks" in pmap and "siltreed_canal_gateworks" not in initial.NATURAL,"Siltreed route drift")
    initial.FUNCTIONS=dict(initial.FUNCTIONS,**{"siltreed_canal_gateworks":"siltreed_gateworks",NEW_PROFILE:"abyssal_lantern_exchange"})
    initial.SITE_TEST=set(initial.SITE_TEST)|{"siltreed_canal_gateworks"}
    initial.WET_TEST=set(initial.WET_TEST)|{NEW_PROFILE}
    require(initial.mode_for("siltreed_canal_gateworks")=="site_specific_lab","wrong Siltreed site mode")
    require(initial.mode_for(NEW_PROFILE)=="wet_lab" and SOURCE_COUNT-len(initial.NATURAL)==LAB_COUNT,"wrong Abyssal mode or lab count")
    require(not initial.validate(),"exact source-profile/companion validation failed")
    print("R16_ABYSSAL_OVERLAY_REGISTRY",SOURCE_COUNT,CHEST_COUNT,ENTRY_COUNT,NATURAL_COUNT,LAB_COUNT,initial.mode_for(NEW_PROFILE),flush=True)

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
