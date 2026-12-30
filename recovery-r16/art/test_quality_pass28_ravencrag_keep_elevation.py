#!/usr/bin/env python3
"""Deterministic author-geometry, route, water and source-pin checks for pass28."""
from __future__ import annotations
import copy, hashlib, importlib, json, sys
from pathlib import Path
ART=Path(__file__).resolve().parent
if str(ART) not in sys.path: sys.path.insert(0,str(ART))
from architecture import metrics
from compose_natural_draft import check_geometry
from preview import render, route_audit
from terrain_clearance import clear_supported_paths
from validate_source_profiles import git_blob_sha1, validate
import compose_quality_pass28_ravencrag_keep_elevation as composer
import quality_pass28_ravencrag_keep_elevation as details

def rows(v): return "".join(f"{x}\t{y}\t{z}\t{m}\n" for x,y,z,m in sorted(v.entries()))
def make():
    m=importlib.import_module("flagship_ravencrag_fortress");v=m.ravencrag_fortress()
    import quality_pass27_ice_serpent_main_elevations as q27
    import quality_pass24_archival_and_city as q24
    import quality_pass26_signature_architecture as q26
    # Current profile was not altered by the preceding passes; this explicit
    # sequence documents the full overlay path and applies only q28 here.
    details.ravencrag(v)
    clear=clear_supported_paths(v);assert clear["applied"] and not clear["failed"],clear
    geom=check_geometry(v);route=route_audit(v)
    assert len(route["goals"])==23,(len(route["goals"]),route)
    assert all(g["walkable"] and g["reachable"] for g in route["goals"])
    assert geom["water_cells"]==0 and geom["exposed_below_or_horizontal_water_faces"]==0
    for pos in m.CHESTS: assert v.names[v.at(*pos)]=="chest",pos
    return v,geom,route,m
def main(output=None):
    assert not validate();composer.configure()
    assert git_blob_sha1(Path(details.__file__).read_bytes())==composer.DETAILS_GIT_BLOB
    if output: output.mkdir(parents=True,exist_ok=False)
    v,g,r,m=make();again,_,_,_=make();assert rows(v)==rows(again)
    rec={"dimensions":metrics(v)["dimensions"],"occupied_nonair":metrics(v)["occupied_nonair"],
      "routes_reachable":sum(x["walkable"] and x["reachable"] for x in r["goals"]),"water_cells":g["water_cells"],
      "voxel_rows_sha256":hashlib.sha256(rows(v).encode()).hexdigest(),
      "source_blob_sha1":git_blob_sha1(Path(m.__file__).read_bytes()),"overlay_code_blob_sha1":composer.DETAILS_GIT_BLOB,
      "prior_composer_blob_sha1":composer.PREVIOUS_COMPOSER_GIT_BLOB,
      "source_profile_manifest_sha256":composer.previous.previous.previous.previous.previous.previous.previous.PROFILE_SHA256,
      "author_loot_registry_sha256":composer.previous.previous.previous.previous.previous.previous.previous.REGISTRY_SHA256,
      "acceptance_scope":"synthetic author geometry only; no Terra/native/site/client acceptance"}
    if output:
      (output/"ravencrag_fortress").mkdir();d=output/"ravencrag_fortress"
      (d/"ravencrag_fortress.tsv").write_text(rows(v));render(v,d/"exterior.png");render(v,d/"opposite.png",angle=2)
      a=copy.deepcopy(v);a.a[:,a.radius+1:,:]=0;render(a,d/"section.png")
      a=copy.deepcopy(v);a.a[:,:,a.radius+1:]=0;render(a,d/"orthogonal-section.png")
      (d/"metrics.json").write_text(json.dumps(rec,indent=2)+"\n")
      (output/"manifest.json").write_text(json.dumps({"ravencrag_fortress":rec},indent=2)+"\n")
    print("PASS28_AUTHOR_GEOMETRY ravencrag_fortress",rec["dimensions"],rec["occupied_nonair"],rec["routes_reachable"],rec["water_cells"],rec["voxel_rows_sha256"])
if __name__=="__main__":
    import argparse;p=argparse.ArgumentParser();p.add_argument("--output",type=Path);main(p.parse_args().output)
