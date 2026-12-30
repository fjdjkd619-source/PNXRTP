#!/usr/bin/env python3
"""Synthetic geometry regression checks for targeted pass26."""
from __future__ import annotations
import argparse,copy,hashlib,importlib,json,sys
from pathlib import Path
ART=Path(__file__).resolve().parent
if str(ART) not in sys.path:sys.path.insert(0,str(ART))
from architecture import metrics
from compose_natural_draft import check_geometry
from preview import render,route_audit
from terrain_clearance import clear_supported_paths
from validate_source_profiles import git_blob_sha1,validate
import compose_quality_pass26_signature_architecture as composer
import quality_pass26_signature_architecture as details
import quality_pass24_archival_and_city as prior24
CASES={"winters_crown_ice_palace":("winters_crown_ice_palace","winter",18,0),"serpentcoil_canal_citadel":("serpentcoil_canal_citadel","serpent",12,320),"amber_honeycomb_fortress":("amber_honeycomb_fortress","amber",18,0),"obsidian_spiral_archive":("obsidian_spiral_archive","obsidian",15,0)}
def rows(v):return "".join(f"{x}\t{y}\t{z}\t{m}\n" for x,y,z,m in sorted(v.entries()))
def make(key):
 fn,enhancer,expected,water=CASES[key];m=importlib.import_module("flagship_"+key);v=getattr(m,fn)();prior={"winters_crown_ice_palace":prior24.winter,"serpentcoil_canal_citadel":prior24.serpent,"amber_honeycomb_fortress":prior24.amber_hive,"obsidian_spiral_archive":prior24.obsidian}[key];prior(v);getattr(details,enhancer)(v)
 clear=clear_supported_paths(v);assert clear["applied"] and not clear["failed"],(key,clear)
 geom=check_geometry(v);routes=route_audit(v)
 assert len(routes["goals"])==expected,(key,len(routes["goals"]))
 assert all(g["walkable"] and g["reachable"] for g in routes["goals"]),(key,[g for g in routes["goals"] if not g["reachable"]])
 assert geom["connected_components_6"]==1,(key,geom)
 assert geom["water_cells"]==water and geom["exposed_below_or_horizontal_water_faces"]==0,(key,geom)
 for p in m.CHESTS:assert v.names[v.at(*p)]=="chest",(key,p)
 return v,geom,routes
def main(output=None):
 assert not validate();composer.configure();assert git_blob_sha1(Path(details.__file__).read_bytes())==composer.DETAILS_GIT_BLOB
 if output:output.mkdir(parents=True,exist_ok=False)
 out={}
 for key in CASES:
  v,g,r=make(key);text=rows(v);rep,_,_=make(key);assert rows(rep)==text
  record={"dimensions":metrics(v)["dimensions"],"occupied_nonair":metrics(v)["occupied_nonair"],"route_goals_reachable":sum(x["walkable"] and x["reachable"] for x in r["goals"]),"water_cells":g["water_cells"],"water_faces_open":g["exposed_below_or_horizontal_water_faces"],"voxel_rows_sha256":hashlib.sha256(text.encode()).hexdigest(),"source_blob_sha1":git_blob_sha1(Path(importlib.import_module("flagship_"+key).__file__).read_bytes()),"overlay_code_blob_sha1":composer.DETAILS_GIT_BLOB,"prior_composer_blob_sha1":composer.PREVIOUS_COMPOSER_GIT_BLOB,"source_profile_manifest_sha256":composer.previous.previous.previous.previous.previous.PROFILE_SHA256,"author_loot_registry_sha256":composer.previous.previous.previous.previous.previous.REGISTRY_SHA256,"acceptance_scope":"synthetic author geometry only; no Terra/native/site/client acceptance"}
  out[key]=record
  if output:
   d=output/key;d.mkdir();(d/(key+".tsv")).write_text(text)
   render(v,d/(key+".png"));render(v,d/(key+"-opposite.png"),angle=2)
   a=copy.deepcopy(v);a.a[:,a.radius+1:,:]=0;render(a,d/(key+"-section.png"))
   a=copy.deepcopy(v);a.a[:,:,a.radius+1:]=0;render(a,d/(key+"-orthogonal-section.png"))
   (d/"metrics.json").write_text(json.dumps(record,indent=2)+"\n")
  print("PASS26_AUTHOR_GEOMETRY",key,record["dimensions"],record["occupied_nonair"],record["route_goals_reachable"],record["voxel_rows_sha256"])
 if output:(output/"manifest.json").write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path);a=p.parse_args();main(a.output)
