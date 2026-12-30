#!/usr/bin/env python3
"""Deterministic author-geometry/route/water checks for four pass29 landmarks."""
from __future__ import annotations
import copy,hashlib,importlib,json,sys
from pathlib import Path
ART=Path(__file__).resolve().parent
if str(ART) not in sys.path:sys.path.insert(0,str(ART))
from architecture import metrics
from compose_natural_draft import check_geometry
from preview import render,route_audit
from terrain_clearance import clear_supported_paths
from validate_source_profiles import git_blob_sha1,validate
import compose_quality_pass29_landmark_interiors as composer
import quality_pass29_landmark_interiors as details
CASES={"prism_colossus":("colossus",26),"worldheart_suspended":("suspended_worldheart",29),
 "gilded_artificer_vault_labyrinth":("gilded_artificer_vault_labyrinth",20),
 "obsidian_scorpion_bastion":("obsidian_scorpion_bastion",17)}
def rows(v):return "".join(f"{x}\t{y}\t{z}\t{m}\n" for x,y,z,m in sorted(v.entries()))
def make(key):
 fn,n=CASES[key];m=importlib.import_module("flagship_"+key);v=getattr(m,fn)();getattr(details, {"prism_colossus":"colossus","worldheart_suspended":"worldheart","gilded_artificer_vault_labyrinth":"artificer","obsidian_scorpion_bastion":"scorpion"}[key])(v)
 clear=clear_supported_paths(v);assert clear["applied"] and not clear["failed"],(key,clear)
 geom=check_geometry(v);route=route_audit(v);assert len(route["goals"])==n,(key,len(route["goals"]))
 assert all(g["walkable"] and g["reachable"] for g in route["goals"]),(key,[g for g in route["goals"] if not g["walkable"] or not g["reachable"]])
 assert geom["exposed_below_or_horizontal_water_faces"]==0,(key,geom)
 for pos in m.CHESTS:assert v.names[v.at(*pos)]=="chest",(key,pos)
 return v,geom,route,m
def main(output=None):
 assert not validate();composer.configure();assert git_blob_sha1(Path(details.__file__).read_bytes())==composer.DETAILS_GIT_BLOB
 if output:output.mkdir(parents=True,exist_ok=False)
 result={}
 for key in CASES:
  v,g,r,m=make(key);dup,_,_,_=make(key);text=rows(v);assert rows(dup)==text
  rec={"dimensions":metrics(v)["dimensions"],"occupied_nonair":metrics(v)["occupied_nonair"],
   "routes_reachable":sum(x["walkable"] and x["reachable"] for x in r["goals"]),"water_cells":g["water_cells"],
   "water_faces_open":g["exposed_below_or_horizontal_water_faces"],"voxel_rows_sha256":hashlib.sha256(text.encode()).hexdigest(),
   "source_blob_sha1":git_blob_sha1(Path(m.__file__).read_bytes()),"overlay_code_blob_sha1":composer.DETAILS_GIT_BLOB,
   "prior_composer_blob_sha1":composer.PREVIOUS_COMPOSER_GIT_BLOB,
   "source_profile_manifest_sha256":composer.previous.previous.previous.previous.previous.previous.previous.previous.PROFILE_SHA256,
   "author_loot_registry_sha256":composer.previous.previous.previous.previous.previous.previous.previous.previous.REGISTRY_SHA256,
   "acceptance_scope":"synthetic author geometry only; no Terra/native/site/client acceptance"};result[key]=rec
  if output:
   d=output/key;d.mkdir();(d/(key+".tsv")).write_text(text);render(v,d/"exterior.png");render(v,d/"opposite.png",angle=2)
   a=copy.deepcopy(v);a.a[:,a.radius+1:,:]=0;render(a,d/"section.png")
   a=copy.deepcopy(v);a.a[:,:,a.radius+1:]=0;render(a,d/"orthogonal-section.png")
   (d/"metrics.json").write_text(json.dumps(rec,indent=2)+"\n")
  print("PASS29_AUTHOR_GEOMETRY",key,rec["dimensions"],rec["occupied_nonair"],rec["routes_reachable"],rec["water_cells"],rec["voxel_rows_sha256"])
 if output:(output/"manifest.json").write_text(json.dumps(result,indent=2)+"\n")
if __name__=="__main__":
 import argparse;p=argparse.ArgumentParser();p.add_argument("--output",type=Path);main(p.parse_args().output)
