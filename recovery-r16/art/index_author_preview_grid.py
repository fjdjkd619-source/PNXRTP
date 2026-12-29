#!/usr/bin/env python3
"""Metadata-only catalogue for a future disposable FLAT structure-view world.

Read an existing composer proof/manifest.json, not TESF or geometry files.
The proposed grid does not place anything, run a game server, remove guards,
or assert that a flat site is eligible. Wet, excavation, floating and other
lab aliases may need a custom prepared terrain/water fixture.
"""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path

WORLD_MIN=-64
WORLD_MAX=319
MARGIN=32
SHA1=re.compile(r"^[0-9a-f]{40}$")
SHA256=re.compile(r"^[0-9a-f]{64}$")
ALIAS=re.compile(r"^fantasy_r16_author_[a-z0-9_]+$")

def require(ok,message):
    if not ok:raise ValueError(message)

def bounds(value,label):
    require(isinstance(value,list) and len(value)==6 and all(type(n) is int for n in value),f"invalid {label}")
    require(all(value[i]<=value[i+3] for i in range(3)),f"inverted {label}")
    return value

def contains(outer,inner):
    return all(outer[i]<=inner[i] and outer[i+3]>=inner[i+3] for i in range(3))

def translated(box,origin):
    return [n+origin[i%3] for i,n in enumerate(box)]

def sha(data):return hashlib.sha256(data).hexdigest()

def build(proof,source=None,preferred_origin_y=64,columns=8):
    require(type(columns) is int and 1<=columns<=64,"invalid grid width")
    require(type(preferred_origin_y) is int,"invalid origin")
    records=proof["records"]
    require(isinstance(records,dict) and records and len(records)==proof["new_aliases"],"proof profile count mismatch")
    require(SHA256.fullmatch(proof["output_tree"]) is not None,"missing exact output tree pin")
    if source is not None:
        pmap={p["profileId"]:p for p in source["profiles"]}
        require(len(pmap)==len(source["profiles"])==len(records),"source count drift")
    else:pmap=None
    entries=[];seen=set();max_r=0
    for alias,r in sorted(records.items()):
        pid=r["profile_id"]
        require(pid not in seen and ALIAS.fullmatch(alias) and alias=="fantasy_r16_author_"+pid,"duplicate or invalid alias")
        seen.add(pid)
        require(SHA1.fullmatch(r["source_blob_sha1"]) is not None and SHA256.fullmatch(r["script_sha256"]) is not None,"missing exact source/script pin")
        if pmap is not None:
            require(pid in pmap and pmap[pid]["gitBlobSha1"]==r["source_blob_sha1"] and pmap[pid]["sourcePath"]==r["source_path"],"source pin mismatch "+pid)
        occupied=bounds(r["metrics"]["bounds_nonair"],"occupied bounds")
        written=bounds(r["bounds_all_writes"],"write bounds")
        read=bounds(r["guard"]["bounds"],"read bounds")
        require(contains(written,occupied),"occupied bounds outside writes")
        extent=[min(written[i],read[i]) for i in range(3)]+[max(written[i],read[i]) for i in range(3,6)]
        radius=max(abs(extent[i]) for i in (0,2,3,5))
        require(radius<=256,"read/write radius exceeds integration reach")
        max_r=max(max_r,radius)
        lo=max(WORLD_MIN-extent[1],r["origin_min"])
        hi=min(WORLD_MAX-extent[4],r["origin_max"])
        require(lo<=hi,"no in-world permitted preview origin "+pid)
        y=max(lo,min(hi,preferred_origin_y))
        entries.append(dict(profileId=pid,alias=alias,historicalRoot=r["historical_source_root"],mode=r["mode"],naturalCandidate=r["natural_candidate"],
            sourceBlobSha1=r["source_blob_sha1"],scriptSha256=r["script_sha256"],dimensions=[occupied[i+3]-occupied[i]+1 for i in range(3)],
            occupiedBounds=occupied,writeBounds=written,readBounds=read,combinedEnvelope=extent,rotationSafeHorizontalRadius=radius,
            legalOriginY=[lo,hi],proposedOriginY=y,terrainEligibility="UNVERIFIED; requires guarded site or explicit disposable lab fixture"))
    if pmap is not None:require(seen==set(pmap),"missing source profile")
    # Use rotation-expanded square footprints, not merely visual dimensions.
    spacing=((2*max_r+MARGIN+15)//16)*16
    for i,e in enumerate(entries):
        x=(i%columns)*spacing+8;z=(i//columns)*spacing+8;y=e["proposedOriginY"]
        e["proposedOrigin"]=[x,y,z];e["rotation0OccupiedWorldBounds"]=translated(e["occupiedBounds"],[x,y,z])
        rr=e["rotationSafeHorizontalRadius"]
        e["allRotationReadWriteXZ"]=[x-rr,z-rr,x+rr,z+rr]
    for i,a in enumerate(entries):
        aa=a["allRotationReadWriteXZ"]
        for b in entries[i+1:]:
            bb=b["allRotationReadWriteXZ"]
            gap=max(bb[0]-aa[2],aa[0]-bb[2],bb[1]-aa[3],aa[1]-bb[3])
            require(gap>=MARGIN,"preview envelopes collide")
    return dict(schema="pnxr16.preview-grid-metadata.v1",scope="geometry metadata only; no FLAT render, placement, terrain suitability, native/client admission",
        proofOutputTree=proof["output_tree"],sourcePinsVerified=source is not None,count=len(entries),worldY=[WORLD_MIN,WORLD_MAX],
        preferredOriginY=preferred_origin_y,columns=columns,gridSpacing=spacing,minimumEnvelopeGap=MARGIN,entries=entries)

def self_test():
    from copy import deepcopy
    def rec(pid,box,lo=64,hi=260):
        return dict(profile_id=pid,historical_source_root="fantasy_"+pid,source_path=pid+".py",source_blob_sha1="a"*40,script_sha256="b"*64,
            mode="site_specific_lab",natural_candidate=False,origin_min=lo,origin_max=hi,metrics={"bounds_nonair":box},bounds_all_writes=box,guard={"bounds":box})
    one=rec("one",[-17,-10,-20,17,85,20])
    two=rec("two",[-110,-8,-10,20,45,20],-20,20)
    p=dict(output_tree="c"*64,new_aliases=2,records={"fantasy_r16_author_one":one,"fantasy_r16_author_two":two})
    s=dict(profiles=[dict(profileId=x["profile_id"],gitBlobSha1=x["source_blob_sha1"],sourcePath=x["source_path"]) for x in (one,two)])
    out=build(p,s);assert out["count"]==2 and out["gridSpacing"]==256 and out["entries"][0]["proposedOriginY"]==64 and out["entries"][1]["proposedOriginY"]==20
    assert out["entries"][1]["dimensions"]==[131,54,31] and out["sourcePinsVerified"]
    bad=deepcopy(p);bad["new_aliases"]=3
    bad2=deepcopy(p);bad2["records"]["fantasy_r16_author_one"]["guard"]["bounds"]=[-17,-10,-20,17,400,20]
    bad3=deepcopy(p);bad3["records"]["fantasy_r16_author_one"]["source_blob_sha1"]="d"*40
    bad4=deepcopy(p);bad4["records"]["fantasy_r16_author_one"]["guard"]["bounds"]=[-257,-10,-20,17,85,20]
    for value in (bad,bad2,bad3,bad4):
        try:build(value,s)
        except ValueError:pass
        else:raise AssertionError("invalid proof accepted")
    print("PREVIEW_INDEX_SELF_TEST 1 positive / 4 negatives")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("proof",type=Path,nargs="?");p.add_argument("--source-profiles",type=Path);p.add_argument("--output",type=Path)
    p.add_argument("--preferred-origin-y",type=int,default=64);p.add_argument("--columns",type=int,default=8);p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:self_test()
    else:
        require(a.proof is not None,"existing composer proof manifest required")
        data=a.proof.read_bytes();source=a.source_profiles.read_bytes() if a.source_profiles else None
        index=build(json.loads(data),json.loads(source) if source else None,a.preferred_origin_y,a.columns)
        index["proofManifestSha256"]=sha(data)
        index["sourceManifestSha256"]=sha(source) if source else None
        out=json.dumps(index,ensure_ascii=False,indent=2)+"\n"
        if a.output:
            with a.output.open("x",encoding="utf-8") as f:f.write(out)
        else:print(out,end="")
