#!/usr/bin/env python3
"""Compose the 60-profile Siltreed author's candidate over exact Study11.

The initial overlay composer is intentionally unchanged. This successor pins
the complete source registry after art revisions and extends only registry
counts and site-selection mode. Siltreed remains an unreferenced lab-only
candidate: graded multi-level canal terrain requires a native site witness.
No natural generation/client/quality acceptance is asserted.
"""
import argparse
import hashlib
import json
from pathlib import Path
import compose_initial_author_overlay as initial

SOURCE_COUNT=60
CHEST_COUNT=250
ENTRY_COUNT=758
NATURAL_COUNT=31
LAB_COUNT=29
PROFILE_SHA256="c75e30996c043095a4f78fce92e5e42ee6d7505ee537c6980601c10b07e28b98"
REGISTRY_SHA256="d198ff1702b43a79414311b4328f93cb27ac463757808b52d53c5c89093c12cc"
INITIAL_COMPOSER_GIT_BLOB="dbd6bae4e0d8820bed5e1128c70430cc5be72ebe"
NEW_PROFILE="siltreed_canal_gateworks"
NEW_COMPANION_SHA256="0950f23f6a9eff136c52cc992ac109c678a3f90e7948e9b701d8db342c90c136"

def require(condition,message):
    if not condition:raise ValueError(message)

def sha256(data):return hashlib.sha256(data).hexdigest()

def validate_pins(profiles_bytes,registry_bytes,new_companion_bytes):
    require(sha256(profiles_bytes)==PROFILE_SHA256,"wrong pinned source profile manifest")
    require(sha256(registry_bytes)==REGISTRY_SHA256,"wrong pinned author loot registry")
    require(sha256(new_companion_bytes)==NEW_COMPANION_SHA256,"wrong pinned Siltreed companion")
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
    require(NEW_PROFILE in pmap and pmap[NEW_PROFILE]["expectedChestCount"]==4,"Siltreed profile absent")
    companion=json.loads(new_companion_bytes)
    require(companion["structure"]["id"]==pmap[NEW_PROFILE]["featureRootId"] and len(companion["tables"])==4,"Siltreed identity drift")
    require(sum(len(t["entries"]) for t in companion["tables"])==12,"Siltreed probability count drift")
    return pmap

def configure():
    art=initial.ART
    require(initial.git_blob_sha1(Path(initial.__file__).read_bytes())==INITIAL_COMPOSER_GIT_BLOB,"immutable e7eb composer changed")
    pmap=validate_pins((art/"source_profiles.v1.json").read_bytes(),(art/"loot_tables/registry.v1.json").read_bytes(),(art/"loot_tables/siltreed_canal_gateworks.v1.authoring.json").read_bytes())
    # Existing route/guard logic and conservative reach are not altered.
    require(NEW_PROFILE not in initial.NATURAL and len(initial.NATURAL)==NATURAL_COUNT,"initial natural mapping changed")
    require(set(initial.NATURAL)<=set(pmap),"missing natural profile")
    initial.SOURCE_COUNT=SOURCE_COUNT
    initial.CHEST_COUNT=CHEST_COUNT
    initial.ENTRY_COUNT=ENTRY_COUNT
    initial.FUNCTIONS=dict(initial.FUNCTIONS,**{NEW_PROFILE:"siltreed_gateworks"})
    initial.SITE_TEST=set(initial.SITE_TEST)|{NEW_PROFILE}
    require(initial.mode_for(NEW_PROFILE)=="site_specific_lab" and SOURCE_COUNT-len(initial.NATURAL)==LAB_COUNT,"wrong Siltreed mode or lab count")
    require(not initial.validate(),"exact source-profile/companion validation failed")
    print("R16_SILTREED_OVERLAY_REGISTRY",SOURCE_COUNT,CHEST_COUNT,ENTRY_COUNT,NATURAL_COUNT,LAB_COUNT,initial.mode_for(NEW_PROFILE),flush=True)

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
