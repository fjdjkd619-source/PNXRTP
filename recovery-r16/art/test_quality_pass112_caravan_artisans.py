#!/usr/bin/env python3
"""Deterministic route/connectivity/water/loot checks for four artisan monuments."""
from __future__ import annotations
import copy,hashlib,importlib,json,sys,unittest.mock,contextlib,io
from pathlib import Path
ART=Path(__file__).resolve().parent
if str(ART) not in sys.path:sys.path.insert(0,str(ART))
from architecture import metrics
from compose_natural_draft import check_geometry
from preview import render,route_audit,PALETTE
# Explicit approximate colors for actual block identifiers used by these four
# models. Avoid the renderer fallback making distinct materials all taupe.
PALETTE.update({"bamboo_planks":(187,171,84),"bamboo_mosaic":(181,171,91),"green_terracotta":(76,92,42),"oxidized_copper":(75,151,121),"white_terracotta":(204,171,151),"lime_stained_glass":(145,207,71),"cyan_terracotta":(87,92,93),"oak_planks":(171,135,81),"red_terracotta":(143,71,47),"spruce_planks":(114,83,49),"spruce_log":(71,44,28),"stripped_spruce_log":(117,87,51),"stripped_birch_log":(194,175,126),"yellow_stained_glass":(241,209,46),"light_gray_stained_glass":(171,171,151),"red_wool":(171,40,44),"yellow_wool":(234,197,71),"white_wool":(235,236,231),"orange_wool":(225,113,28),"yellow_terracotta":(186,134,36),"red_sandstone":(182,98,35),"acacia_planks":(171,90,50),"orange_stained_glass":(235,141,71),"blue_ice":(104,171,224),"packed_ice":(144,180,236),"pink_terracotta":(171,78,78),"pink_stained_glass":(222,133,173),"red_mushroom_block":(186,47,51),"brown_mushroom_block":(149,112,81),"mushroom_stem":(218,212,191),"cherry_planks":(226,177,171),"cherry_log":(71,40,44),"cherry_leaves":(230,151,184),"oak_leaves":(91,132,71),"magma":(185,71,21),"magma_block":(185,71,21),"basalt":(71,71,72),"blackstone":(48,43,47),"red_nether_brick":(100,31,34),"orange_terracotta":(171,84,38)})
PALETTE.update({"red_sandstone":(178,82,39),"cut_red_sandstone":(182,89,43),"red_stained_glass":(190,40,44),"red_terracotta":(145,67,48),"red_nether_brick":(92,23,36),"blackstone":(42,38,44)})
PALETTE.update({"purple_terracotta":(118,69,123),"oxidized_copper":(68,147,122),"tuff":(91,100,95),"purple_stained_glass":(160,88,182)})
PALETTE.update({"polished_blackstone":(49,45,53),"polished_blackstone_bricks":(45,40,48),"gilded_blackstone":(66,55,43),"weathered_cut_copper":(82,121,102),"bone_block":(216,207,181),"basalt":(71,71,72),"lava":(247,102,17)})
from terrain_clearance import clear_supported_paths
from validate_source_profiles import git_blob_sha1,validate
import compose_quality_pass112_caravan_artisans as composer
import quality_pass112_caravan_artisans as details
CASES={
 "saltglass_caravanserai":("caravanserai","saltglass",17),
 "rocky_desert_camel_hospice":("rocky_desert_camel_hospice","hospice",12),
 "orange_desert_mosaic_guild":("orange_desert_mosaic_guild","mosaicguild",12),
 "savanna_sundial_caravan_court":("savanna_sundial_caravan_court","sundial",12),
}
def rows(v):return "".join(f"{x}\t{y}\t{z}\t{m}\n" for x,y,z,m in sorted(v.entries()))
def make(key):
 fn,enhancer,n=CASES[key];m=importlib.import_module("flagship_"+key);v=getattr(m,fn)()
 import quality_pass34_travel_and_living_interiors as p34
 import quality_pass51_caravan_rooms as p51
 import quality_pass57_artisan_monuments as p57
 getattr({"saltglass":p34,"hospice":p51,"mosaicguild":p57,"sundial":p51}[enhancer],enhancer)(v)
 old_lanes=set()
 original_bearing={(x,y,z,mat) for x,y,z,mat in v.entries() if y<=0}
 original_bounds=v.bounds();original_water={(x,y,z) for x,y,z,mat in v.entries() if mat in ("water","lava","flowing_water","flowing_lava")}
 actor_positions=set(getattr(m,"SPAWNERS",{}))|{getattr(m,a) for a in ("TRIAL","VAULT","SPAWNER") if hasattr(m,a)}
 actor_materials={pos:v.names[v.at(*pos)] for pos in actor_positions}
 getattr(details,enhancer)(v)
 if key=="leviathan_cage":
  assert all(v.at(*p)==0 for p in old_lanes),"old wet route changed"
  assert all(mat not in ("air","water") for _,_,_,mat in v.entries()),"wet source must not write explicit air/water"
 else:
  clear=clear_supported_paths(v);assert clear["applied"] and not clear["failed"],(key,clear)

 if key in ("rocky_desert_camel_hospice","orange_desert_mosaic_guild","savanna_sundial_caravan_court"):assert {(x,y,z,mat) for x,y,z,mat in v.entries() if y<=0}==original_bearing,(key,"changed sparse ground/bearing cells")
 assert all(v.names[v.at(*pos)]==mat for pos,mat in actor_materials.items()),(key,actor_materials)
 assert {(x,y,z) for x,y,z,mat in v.entries() if mat in ("water","lava","flowing_water","flowing_lava")}==original_water,(key,"changed water cells")
 bound=v.bounds();assert all(bound[i]>=original_bounds[i] for i in range(3)) and all(bound[i]<=original_bounds[i] for i in range(3,6)),(key,original_bounds,bound)
 geom=check_geometry(v)
 if hasattr(m,"audit_guardian_darkness"):assert all(x["passed"] for x in m.audit_guardian_darkness(v)),"guardian darkness changed"
 if key=="leviathan_cage":
  route,wet_cells=m.swim_audit(v);assert all(g["clear"] and g["reachable"] for g in route["goals"]),(key,route)
  for g in route["goals"]:g["walkable"]=g["clear"]
  route["mode"]="swim_clearance_only";route["wet_route_cells_exact_sha256"]=hashlib.sha256(str(sorted(wet_cells)).encode()).hexdigest()
 else:route=route_audit(v)
 assert len(route["goals"])==n,(key,len(route["goals"]))
 assert all(g["walkable"] and g["reachable"] for g in route["goals"]),(key,[g for g in route["goals"] if not g["walkable"] or not g["reachable"]])
 assert geom["connected_components_6"]==1,(key,geom["connected_components_6"])
 assert geom["exposed_below_or_horizontal_water_faces"]==0,(key,geom)
 for pos in m.CHESTS:assert v.names[v.at(*pos)]=="chest",(key,pos)
 return v,geom,route,m
def main(output=None):
 assert not validate();composer.configure();assert git_blob_sha1(Path(details.__file__).read_bytes())==composer.DETAILS_GIT_BLOB
 old=sys.argv[:]
 try:
  sys.argv=["compose_quality_pass112_caravan_artisans.py","base","out","proof"]
  called=[]
  with unittest.mock.patch.object(composer,"configure",side_effect=AssertionError("CLI double configured")),unittest.mock.patch.object(composer,"compose",side_effect=lambda *args:called.append(args)):
   with contextlib.redirect_stdout(io.StringIO()):composer.main()
  assert len(called)==1 and len(called[0])==4
 finally:sys.argv=old
 if output:output.mkdir(parents=True,exist_ok=False)
 result={}
 for key in CASES:
  v,g,r,m=make(key);rep,_,_,_=make(key);text=rows(v);assert rows(rep)==text
  rec={"dimensions":metrics(v)["dimensions"],"occupied_nonair":metrics(v)["occupied_nonair"],
   "routes_reachable":sum(x["walkable"] and x["reachable"] for x in r["goals"]),"route_count":len(r["goals"]),
   "water_cells":g["water_cells"],"water_faces_open":g["exposed_below_or_horizontal_water_faces"],
   "voxel_rows_sha256":hashlib.sha256(text.encode()).hexdigest(),"source_blob_sha1":git_blob_sha1(Path(m.__file__).read_bytes()),
   "overlay_code_blob_sha1":composer.DETAILS_GIT_BLOB,"prior_composer_blob_sha1":composer.PREVIOUS_COMPOSER_GIT_BLOB,
   "source_profile_manifest_sha256":composer.pinned_source().PROFILE_SHA256,
   "author_loot_registry_sha256":composer.pinned_source().REGISTRY_SHA256,
   "route_mode":r.get("mode","walk_synthetic"),"wet_route_cells":r.get("wet_route_cells",0),"wet_route_cells_exact_sha256":r.get("wet_route_cells_exact_sha256"),"acceptance_scope":"synthetic author geometry only; wet source requires real natural water; no Terra/native/site/client acceptance"};result[key]=rec
  if output:
   d=output/key;d.mkdir();(d/(key+".tsv")).write_text(text)
   render(v,d/"exterior.png");render(v,d/"left-elevation.png",angle=1);render(v,d/"opposite.png",angle=2);render(v,d/"right-elevation.png",angle=3)
   a=copy.deepcopy(v);a.a[:,a.radius+1:,:]=0;render(a,d/"section.png")
   a=copy.deepcopy(v);a.a[:,:,a.radius+1:]=0;render(a,d/"orthogonal-section.png")
   (d/"metrics.json").write_text(json.dumps(rec,indent=2)+"\n")
  print("PASS112_AUTHOR_GEOMETRY",key,rec["dimensions"],rec["occupied_nonair"],rec["routes_reachable"],rec["water_cells"],rec["voxel_rows_sha256"])
 if output:(output/"manifest.json").write_text(json.dumps(result,indent=2)+"\n")
if __name__=="__main__":
 import argparse;p=argparse.ArgumentParser();p.add_argument("--output",type=Path);main(p.parse_args().output)
