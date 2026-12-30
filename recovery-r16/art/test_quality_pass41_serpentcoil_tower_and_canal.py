#!/usr/bin/env python3
"""Deterministic geometry, full route, water and loot-coordinate checks."""
from __future__ import annotations
import copy,hashlib,importlib,json,sys,unittest.mock,contextlib,io
from pathlib import Path
ART=Path(__file__).resolve().parent
if str(ART) not in sys.path:sys.path.insert(0,str(ART))
from architecture import metrics
from compose_natural_draft import check_geometry
from preview import render,route_audit
from terrain_clearance import clear_supported_paths
from validate_source_profiles import git_blob_sha1,validate
import compose_quality_pass41_serpentcoil_tower_and_canal as composer
import quality_pass41_serpentcoil_tower_and_canal as details
def make():
 m=importlib.import_module("flagship_serpentcoil_canal_citadel");v=m.serpentcoil_canal_citadel();details.serpent(v)
 clear=clear_supported_paths(v);assert clear["applied"] and not clear["failed"],clear
 geom=check_geometry(v);route=route_audit(v)
 assert len(route["goals"])==12 and all(g["walkable"] and g["reachable"] for g in route["goals"]),route
 assert geom["exposed_below_or_horizontal_water_faces"]==0,geom
 for pos in m.CHESTS:assert v.names[v.at(*pos)]=="chest",pos
 return v,geom,route,m
def rows(v):return "".join(f"{x}\t{y}\t{z}\t{m}\n" for x,y,z,m in sorted(v.entries()))
def main(output=None):
 assert not validate();composer.configure();assert git_blob_sha1(Path(details.__file__).read_bytes())==composer.DETAILS_GIT_BLOB
 old=sys.argv[:]
 try:
  sys.argv=["compose_quality_pass41_serpentcoil_tower_and_canal.py","base","out","proof"]
  called=[]
  with unittest.mock.patch.object(composer,"configure",side_effect=AssertionError("CLI double configured")),unittest.mock.patch.object(composer,"compose",side_effect=lambda *args:called.append(args)):
   with contextlib.redirect_stdout(io.StringIO()):composer.main()
  assert len(called)==1 and len(called[0])==4
 finally:sys.argv=old
 v,g,r,m=make();dup,_,_,_=make();text=rows(v);assert rows(dup)==text
 rec={"dimensions":metrics(v)["dimensions"],"occupied_nonair":metrics(v)["occupied_nonair"],
  "routes_reachable":sum(x["walkable"] and x["reachable"] for x in r["goals"]),"route_count":len(r["goals"]),
  "water_cells":g["water_cells"],"water_faces_open":g["exposed_below_or_horizontal_water_faces"],
  "voxel_rows_sha256":hashlib.sha256(text.encode()).hexdigest(),"source_blob_sha1":git_blob_sha1(Path(m.__file__).read_bytes()),
  "overlay_code_blob_sha1":composer.DETAILS_GIT_BLOB,"prior_composer_blob_sha1":composer.PREVIOUS_COMPOSER_GIT_BLOB,
  "source_profile_manifest_sha256":composer.pinned_source().PROFILE_SHA256,
  "author_loot_registry_sha256":composer.pinned_source().REGISTRY_SHA256,
  "acceptance_scope":"synthetic author geometry only; no Terra/native/site/client acceptance"}
 if output:
  output.mkdir(parents=True,exist_ok=False);(output/"serpentcoil.tsv").write_text(text)
  render(v,output/"exterior.png");render(v,output/"opposite.png",angle=2)
  a=copy.deepcopy(v);a.a[:,a.radius+1:,:]=0;render(a,output/"section.png")
  a=copy.deepcopy(v);a.a[:,:,a.radius+1:]=0;render(a,output/"orthogonal-section.png")
  (output/"metrics.json").write_text(json.dumps(rec,indent=2)+"\n")
  (output/"manifest.json").write_text(json.dumps(rec,indent=2)+"\n")
 print("PASS41_AUTHOR_GEOMETRY",rec["dimensions"],rec["occupied_nonair"],rec["routes_reachable"],rec["water_cells"],rec["voxel_rows_sha256"])
if __name__=="__main__":
 import argparse;p=argparse.ArgumentParser();p.add_argument("--output",type=Path);main(p.parse_args().output)
