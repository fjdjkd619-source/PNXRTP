#!/usr/bin/env python3
"""Build a separate full R16 INITIAL TEST overlay from immutable Study11.

Never modifies the base, publishes to a server, replaces historical root scripts, or
claims artistic/natural/native acceptance. Natural routes are conservative candidates;
explicitly lab-only aliases remain registered but are never attached to a biome.
"""
from __future__ import annotations
import argparse, copy, gzip, hashlib, json, os, re, shutil, tempfile, zipfile
from pathlib import Path
import numpy as np
import yaml
from architecture import Voxels, cuboids, metrics
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit
from validate_source_profiles import git_blob_sha1, load_module, validate
from native_loot_bridge import read_authoring, quote, terra_string

ART=Path(__file__).resolve().parent
REPO=ART.parents[1]
BASE_SHA="74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8"
BASE_COUNT=1591
SOURCE_COUNT=59
CHEST_COUNT=246
ENTRY_COUNT=746
WORLD_MIN=-64
WORLD_MAX=319
REACH=256
GRID_WIDTH=4096
GRID_PADDING=256
GRID_SALT=59317
# Explicit exceptions only; all remaining modules have function matching their profile ID.
FUNCTIONS={
    "prism_colossus":"colossus","hollow_star_abyss":"abyss","everbloom_city":"arbor_city",
    "astral_sky_citadel":"sky_citadel","stormglass_observatory":"observatory",
    "worldheart_suspended":"suspended_worldheart","cinderwake_thermal_baths":"thermal_baths",
    "thornveil_courier_aerie":"courier_aerie","saltglass_caravanserai":"caravanserai",
    "moonrift_cliff_sanctuary":"moonrift_sanctuary","mistfen_stilt_hamlet":"mistfen_hamlet",
    "zephyrglass_sky_cloister":"zephyrglass_cloister","fablecap_canopy_hamlet":"fablecap_hamlet",
    "saffron_sandglass_works":"saffron_sandglass","coralwake_tidal_archive":"coralwake_archive",
    "petalmoon_tea_pavilion":"petalmoon_pavilion",
}
# One attached alias per biome (no duplicate generator for any historic root).
# Widely spaced identical padded grids deliberately cannot cluster distinct new aliases.
# A dry preflight can refuse a candidate; no frequency or successful placement claim.
NATURAL={
    "mirrorwater_abbey":"ENCHANTED_GROVE",
    "silversong_lyric_house":"FLOWERING_FOREST",
    "cloudbarley_pass":"HIGHLANDS",
    "vesper_loom_archive":"DARK_FOREST",
    "sunscar_pilgrimage":"DESERT_TERRACES",
    "nacre_canopy_conservatory":"AZALEA_FOREST",
    "rookscar_bastion":"ROCKY_GRASSLAND",
    "kintsugi_ledger_vault":"SAKURA_GROVE",
    "cinderwake_thermal_baths":"YELLOWSTONE",
    "thornveil_courier_aerie":"TEMPERATE_ALPHA_MOUNTAINS",
    "saltglass_caravanserai":"DESERT",
    "rainspoke_mill":"TEMPERATE_GRASSLAND",
    "honeyveil_apiary":"SUNFLOWER_PRAIRIE",
    "moonrift_cliff_sanctuary":"ANCIENT_HIGHLANDS",
    "sunring_trials":"PRAIRIE",
    "aureate_reliquary":"GOLDEN_ASPEN_SANCTUM",
    "oathglass_tribunal":"ANCIENT_HIGHLANDS_MEDITERRANEAN",
    "crown_of_asteria":"SKYFALL_MEADOW",
    "blackthorn_cathedral":"PALE_GARDEN",
    "fablecap_canopy_hamlet":"MUSHROOM_FIELDS",
    "saffron_sandglass_works":"GLASSWIND_BADLANDS",
    "emberwadi_cliff_city":"FANTASY_CANYONLANDS",
    "frosthollow_clan_hall":"SNOWY_TAIGA",
    "ravencrag_fortress":"SNOWY_BLACKSTONE_MOUNTAINS",
    "petalmoon_tea_pavilion":"ENCHANTED_GROVE_SUBTROPICAL",
    "jadefall_ruins":"JUNGLE",
    "thornsorrow_gaol":"WRAITHBONE_STEPPE",
    "safflower_court":"XERIC_SHRUBLAND",
    "moonmoth_hatchery":"FANTASY_WHISPERING_PLAINS",
    "sleeping_stone_warden":"OBSIDIAN_CROWN_RANGE",
    "blueglass_icehouse":"LAND_GLACIER",
}
# No generic dry natural claim for submerged, stilt, coastal or flying variants.
WET_TEST={"leviathan_cage","pearlbreak_shipyard","sable_tide_sanctuary","mistfen_stilt_hamlet","coralwake_tidal_archive","tidebreak_harbour"}
EXCAVATION_TEST={"hollow_star_abyss","deepglass_mine_exchange","gloamvault_undercity","wyrmjaw_ossuary"}
FLYING_TEST={"astral_sky_citadel","zephyrglass_sky_cloister","worldheart_suspended"}
SITE_TEST={"amber_span","gilded_heron_viaduct","rimepass_cliff_town","runebound_liftworks","orichalcum_orrery"}
# Immutable conservative native geologic whitelist; no artificial bricks,
# furniture, actor holders, protected blocks, or lava. Derived from the
# audited dry bearing guard, with normal sand/gravel/snow kept as cover only.
GEO=("stone","deepslate","dirt","coarse_dirt","grass_block","dirt_with_roots",
     "moss_block","andesite","diorite","granite","tuff","calcite","clay","sandstone",
     "red_sandstone","terracotta","mud","packed_mud","podzol","mycelium",
     "cobblestone","blackstone","basalt","smooth_basalt","pale_moss_block",
     "smooth_sandstone","white_terracotta","light_gray_terracotta","yellow_terracotta",
     "orange_terracotta","red_terracotta","ice","packed_ice","blue_ice")
COVER=("sand","red_sand","gravel","snow","snow_block")
N6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
ID=re.compile(r"[a-z0-9_]+\Z")

def require(cond,msg):
    if not cond: raise ValueError(msg)

def sha(data): return hashlib.sha256(data).hexdigest()

def files(root):
    out={}
    for p in sorted(root.rglob("*"),key=lambda x:x.relative_to(root).as_posix()):
        require(not p.is_symlink(),f"symlink: {p}")
        if p.is_dir():continue
        require(p.is_file(),f"nonregular path: {p}")
        out[p.relative_to(root).as_posix()]=sha(p.read_bytes())
    return out

def tree_from_files(mapping):
    h=hashlib.sha256()
    for path,digest in sorted(mapping.items()):
        h.update(path.encode()+bytes([0]));h.update(bytes.fromhex(digest))
    return h.hexdigest(),len(mapping)

def map_biomes(root):
    out={}
    for f in sorted((root/"biomes").rglob("*.yml")):
        d=yaml.safe_load(f.read_text(encoding="utf-8"))
        if isinstance(d,dict) and d.get("type")=="BIOME" and d.get("id"):
            require(d["id"] not in out,f"duplicate biome ID {d['id']}")
            out[d["id"]]=(f.relative_to(root).as_posix(),d)
    return out

def append_biome_ref(path,feature):
    # Preserve the base bytes/style, not round-trip unrelated YAML.
    old=path.read_text(encoding="utf-8")
    d=yaml.safe_load(old)
    refs=d.get("features",{}).get("structures")
    require(isinstance(refs,list) and refs and all(isinstance(s,str) for s in refs),"expected explicit structure list")
    require(feature not in refs,"feature already attached")
    starts=list(re.finditer(r"(?m)^  structures:[ \t]*$",old))
    require(len(starts)==1,f"ambiguous structures section {path}")
    match=re.search(r"(?m)^([ \t]*)-\s+"+re.escape(refs[-1])+r"[ \t]*(?:#.*)?$",old[starts[0].end():])
    require(match is not None,f"missing last structure item {path}")
    at=starts[0].end()+match.end()
    new=old[:at]+"\n"+match.group(1)+"- "+feature+old[at:]
    expected=copy.deepcopy(d);expected["features"]["structures"].append(feature)
    require(yaml.safe_load(new)==expected,f"unexpected semantic biome difference {path}")
    path.write_text(new,encoding="utf-8",newline="\n")

def box_bounds(points):
    require(bool(points),"empty bound")
    return [min(p[i] for p in points) for i in range(3)]+[max(p[i] for p in points) for i in range(3)]

def mask_boxes(points):
    if not points:return []
    b=box_bounds(points);r=max(abs(b[0]),abs(b[2]),abs(b[3]),abs(b[5]),1)
    v=Voxels(radius=r,low=b[1],high=b[4])
    for x,y,z in points:v.set(x,y,z,"stone")
    return cuboids(v)

def coords(box):
    x0,y0,z0,x1,y1,z1,_=box
    loops=[];pos=[]
    for axis,lo,hi in zip("xyz",(x0,y0,z0),(x1,y1,z1)):
        if lo==hi:pos.append(str(lo))
        else:pos.append(axis);loops.append(f"for(num {axis}={lo};{axis}<={hi};{axis}={axis}+1){{")
    return "".join(loops),pos,"}"*len(loops)

def check_materials(boxes,allowed,tag):
    lines=[]
    for b in boxes:
        pre,pos,end=coords(b)
        if len(allowed)==1:
            stmt='if(getBlock('+','.join(pos)+')!="minecraft:'+allowed[0]+'")fail;'
        else:
            stmt='material=getBlock('+','.join(pos)+');allowed=false;'
            stmt+=''.join('if(material=="minecraft:'+m+'")allowed=true;' for m in allowed)
            stmt+='if(!allowed)fail;'
        lines.append(pre+stmt+end)
    return lines

def guards(cells,mode,swim_cells=()):
    # Exact writes and one-cell shell around every explicitly cleared corridor.
    # No support insertion or fallback geometry. On natural candidates, every
    # ground-level column must bear immediately on approved geology.
    shell={tuple(p[i]+d[i] for i in range(3)) for p,m in cells.items() if m=="air"
           for d in N6 if tuple(p[i]+d[i] for i in range(3)) not in cells}
    points=set(cells)|shell
    low={p for p in points if p[1]<5};high=points-low
    feet={}
    for (x,y,z),m in cells.items():
        if m not in ("air","water") and y<=0:feet[x,z]=min(feet.get((x,z),y),y)
    bearing={(x,y-1,z) for (x,z),y in feet.items() if (x,y-1,z) not in cells}
    if mode=="dry_natural":require(bool(bearing),"natural alias lacks grounded columns")
    # Use direct support, never invent long foundations on unobserved terrain.
    # Wet geometry uses wet-compatible guards and is NEVER naturally attached.
    wet=mode=="wet_lab"
    excavation=mode=="excavation_lab"
    lines=["// Full exact preflight: all checks precede any physical or actor write.","str material=\"minecraft:air\";bool allowed=false;"]
    if bearing:
        lines+=check_materials(mask_boxes(bearing),GEO,"bearing")
    if excavation:
        lines+=check_materials(mask_boxes(points),("air",)+GEO+COVER,"excavation")
    else:
        lines+=check_materials(mask_boxes(low),("air",)+GEO+COVER+(("water",) if wet else ()),"low")
        lines+=check_materials(mask_boxes(high),("air","water") if wet else ("air",),"high")
    wet_checks=set(swim_cells)
    if wet_checks:
        require(wet_checks.isdisjoint(cells),"swim route overlaps explicit write")
        lines+=check_materials(mask_boxes(wet_checks),("water",),"swim")
    read=points|bearing|wet_checks
    return lines,dict(bounds=box_bounds(read),read_cells=len(read),shell_cells=len(shell),bearing_cells=len(bearing),wet_route_cells=len(wet_checks),
                      direct_bearing=True,added_support=0,mode=mode)

def native_materials():
    # Static registry check only; actual PNX/Terra native resolution is mandatory
    # after composition. Any missing material is reported, not silently mapped.
    path=REPO/"src/main/java/org/powernukkitx/block/BlockID.java"
    require(path.is_file(),"missing PNX BlockID source")
    native=set(re.findall(r'"minecraft:([a-z0-9_]+)"',path.read_text(encoding="utf-8")))
    bridge=REPO/"PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java"
    aliases=dict(re.findall(r'mapIdentifier\("minecraft:([a-z0-9_]+)",\s*"minecraft:([a-z0-9_]+)"\)',bridge.read_text(encoding="utf-8")))
    # Java's plural and Bedrock's singular are the exact same red nether brick.
    require("red_nether_brick" in native,"expected native red nether brick")
    return native|{a for a,b in aliases.items() if b in native}|{"red_nether_bricks"}

def actor_map(profile,module,cells):
    loot_path=REPO/profile["lootCompanionPath"]
    entries=read_authoring(loot_path)
    transform=profile["customNameTransform"]
    names={tuple(p):a[0].replace("'","’") if transform=="ascii-apostrophe-to-curly" else a[0]
           for p,a in module.CHESTS.items()}
    require(transform in ("none","ascii-apostrophe-to-curly"),"unsupported chest name transform")
    actual={pos:name for root,pos,name,marker in entries}
    require(all(root==profile["featureRootId"] for root,_,_,_ in entries),"loot root mismatch")
    require(actual==names,"companion coordinate/name mismatch")
    require(len(actual)==profile["expectedChestCount"],"chest count mismatch")
    actors={};proof=[]
    doc=json.loads(loot_path.read_text(encoding="utf-8"))
    by_pos={tuple(t["chest"]["pos"]):t for t in doc["tables"]}
    for root,pos,name,marker in entries:
        require(cells.get(pos)=="chest",f"chest geometry mismatch {pos}")
        literal="minecraft:chest[facing=north,type=single,waterlogged=false]{CustomName:"+quote(name)+",PNXTerraLoot:"+marker+"}"
        actors[pos]=literal
        t=by_pos[pos]
        proof.append(dict(pos=list(pos),type="Chest",name=name,table=t["nativeMarker"]["Table"],entries=len(t["entries"]),native_marker_sha256=sha(marker.encode())))
    spawners=dict(getattr(module,"SPAWNERS",{}))
    pid=profile["profileId"]
    if pid=="boreal_crown":
        spawners[tuple(module.SPAWNER)]="minecraft:skeleton"
    if pid in {"prism_colossus","hollow_star_abyss","boreal_crown","dragon_oath","astral_sky_citadel","hourglass_gardens"}:
        # Exact native-tested templates from the matching flagship composers.
        trial_entity="minecraft:stray" if pid=="boreal_crown" else "minecraft:breeze"
        special=((tuple(module.TRIAL),"trial_spawner",
                    "minecraft:trial_spawner{spawn_data:{TypeId:"+quote(trial_entity)+",Weight:1},required_player_range:10,normal_config:{spawn_range:4,ticks_between_spawn:60,target_cooldown_length:36000,total_mobs:6f,total_mobs_added_per_player:2f,simultaneous_mobs:2f,simultaneous_mobs_added_per_player:1f}}"),
                 (tuple(module.VAULT),"vault",
                    "minecraft:vault[facing=north]{config:{loot_table:'loot_tables/chests/trial_chambers/reward.json',activation_range:4f,deactivation_range:4.5f,key_item:{Name:'minecraft:trial_key',Count:1b,Damage:0s}}}"))
        for pos,kind,literal in special:
            require(cells.get(pos)==kind and pos not in actors,"special trial actor geometry mismatch")
            actors[pos]=literal
            proof.append(dict(pos=list(pos),type="TrialSpawner" if kind=="trial_spawner" else "Vault",entity=trial_entity if kind=="trial_spawner" else None,key="minecraft:trial_key" if kind=="vault" else None))
    for pos,mob in spawners.items():
        pos=tuple(pos);require(cells.get(pos)=="mob_spawner" and pos not in actors,"spawner geometry mismatch")
        require(re.fullmatch(r"minecraft:[a-z0-9_]+",mob) is not None,"bad spawner entity")
        actors[pos]="minecraft:mob_spawner{EntityIdentifier:"+quote(mob)+",SpawnCount:1s,MinSpawnDelay:300s,MaxSpawnDelay:600s,MaxNearbyEntities:3s,RequiredPlayerRange:12s,SpawnRange:3s,Delay:100s}"
        proof.append(dict(pos=list(pos),type="MobSpawner",entity=mob))
    expected={p:m for p,m in cells.items() if m in ("chest","mob_spawner","trial_spawner","vault")}
    missing={p:expected[p] for p in set(expected)-set(actors)}
    extra={p:actors[p].split("{",1)[0] for p in set(actors)-set(expected)}
    require(not missing and not extra,f"{pid}: unregistered actor voxel; missing={missing}, extra={extra}")
    return actors,proof

def serialize(v,actors,guard):
    # Exactly disjoint voxel boxes. Actor-containing boxes are split into
    # individual native intents, preserving coordinate identity and all rolls.
    lines=["// R16 initial test alias, not production admission."]+guard
    seen=set()
    boxes=cuboids(v)
    for box in boxes:
        x0,y0,z0,x1,y1,z1,m=box
        if m in ("chest","mob_spawner","trial_spawner","vault"):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1):
                    for x in range(x0,x1+1):
                        p=(x,y,z);require(p in actors and p not in seen,"missing/duplicate actor")
                        seen.add(p)
                        literal=actors[p]
                        if "facing=north" in literal:
                            for deg,face in ((0,"north"),(90,"west"),(180,"south"),(270,"east")):
                                rotated=literal.replace("facing=north","facing="+face)
                                lines.append(f'if(rotationDegrees()=={deg}){{block({x},{y},{z},"{terra_string(rotated)}",true);}}')
                        else:lines.append(f'block({x},{y},{z},"{terra_string(literal)}",true);')
        else:
            pre,pos,end=coords(box)
            material="red_nether_brick" if m=="red_nether_bricks" else m
            if material.endswith("_leaves") and "[" not in material:material+="[persistent=true]"
            lines.append(pre+'block('+','.join(pos)+',"minecraft:'+terra_string(material)+'",true);'+end)
    require(seen==set(actors),"actor serialization mismatch")
    script="\n".join(lines)+"\n"
    require(script.count("PNXTerraLoot:")==4*sum(s.startswith("minecraft:chest[") for s in actors.values()),"marker count mismatch")
    require("Items:[" not in script,"fixed loot forbidden")
    return script,len(boxes)

def feature_text(alias,feature,origin_min,origin_max,mode):
    # Registered test-only features have no biome references. For the one
    # truly submerged profile, its standalone locator requires native source
    # water; its script also requires all exact swim-route cells to be wet.
    wet=mode=="wet_lab" and alias.endswith("leviathan_cage")
    loc=("    - type: PATTERN\n      range: &r\n        min: "+str(origin_min)+"\n        max: "+str(origin_max)+"\n      pattern:\n        type: MATCH\n        block: minecraft:water\n        offset: 0\n"
         if wet else "    - type: SURFACE\n      range: &r\n        min: "+str(origin_min)+"\n        max: "+str(origin_max)+"\n")
    text=(f"id: {feature}\ntype: FEATURE\n\ndistributor:\n  type: PADDED_GRID\n  width: {GRID_WIDTH}\n  padding: {GRID_PADDING}\n  salt: {GRID_SALT}\n"
          +"\nlocator:\n  type: AND\n  locators:\n"+loc+
          "    - type: ADJACENT_PATTERN\n      range: *r\n      match-all: true\n      pattern:\n        type: MATCH_SOLID\n        offset: -1\n\n"
          +f"structures:\n  distribution:\n    type: CONSTANT\n  structures: {alias}\n")
    d=yaml.safe_load(text);require(d["structures"]["structures"]==alias,"bad feature reference")
    return text

def mode_for(pid):
    if pid in NATURAL:return "dry_natural"
    if pid in WET_TEST:return "wet_lab"
    if pid in EXCAVATION_TEST:return "excavation_lab"
    if pid in FLYING_TEST:return "floating_lab"
    if pid in SITE_TEST:return "site_specific_lab"
    return "historic_variant_lab"

def compose(base,output,proof,archive=None):
    base=base.resolve();output=output.resolve();proof=proof.resolve()
    require(not output.exists() and not proof.exists(),"fresh output and proof required")
    require(base!=output and base not in output.parents and base not in proof.parents,"output overlaps base")
    if archive:require(not archive.exists() and base not in archive.resolve().parents,"fresh external ZIP required")
    original=files(base);require(tree_from_files(original)==(BASE_SHA,BASE_COUNT),"wrong exact Study11 base")
    require(not validate(),"source profile validation failed")
    doc=json.loads((ART/"source_profiles.v1.json").read_text(encoding="utf-8"))
    profiles=doc["profiles"];require(len(profiles)==SOURCE_COUNT,"wrong author profile count")
    ids={p["profileId"] for p in profiles};require(len(ids)==SOURCE_COUNT,"duplicate profile")
    require(set(NATURAL)<=ids and len(set(NATURAL.values()))==len(NATURAL),"bad natural route mapping")
    biome_map=map_biomes(base);require(set(NATURAL.values())<=set(biome_map),"missing target biome")
    base_structures={p for p in original if p.startswith("structures/") and p.endswith(".tesf")}
    base_features={p for p in original if p.startswith("features/") and p.endswith(".yml")}
    base_fantasy={p for p in base_structures if p.startswith("structures/fantasy/")}
    require(len(base_fantasy)>=150,"lost historical fantasy roots")
    registered=set();records={};changed=set();added=set();unknown=set();material_registry=native_materials()
    shutil.copytree(base,output);proof.mkdir(parents=True)
    (proof/'INCOMPLETE').write_text('Do not use this partially composed output. Native acceptance is also pending.\n')
    total_chest=total_entries=total_spawners=total_trials=total_vaults=0
    for p in profiles:
        pid=p["profileId"];require(ID.fullmatch(pid) is not None,"bad profile ID")
        alias="fantasy_r16_author_"+pid;feature="R16_AUTHOR_"+pid.upper()
        require(alias not in registered,"duplicate alias");registered.add(alias)
        src=REPO/p["sourcePath"];require(git_blob_sha1(src.read_bytes())==p["gitBlobSha1"],"source pin drift")
        module=load_module(src,pid)
        # Worldheart suspended imports the exact revised forge module by name;
        # normal import comes from the same immutable ART directory.
        v=getattr(module,FUNCTIONS.get(pid,pid))()
        if pid=="leviathan_cage":
            routes,wet_route=module.swim_audit(v);require(all(g["clear"] and g["reachable"] for g in routes["goals"]),"swim route failed")
            clearance={"applied":False,"reason":"submerged natural source-water route, no dry clearance"}
        else:
            clearance=clear_supported_paths(v);require(clearance["applied"] and not clearance["failed"],"supported route failed: "+pid)
            routes=route_audit(v);require(all(g["walkable"] and g["reachable"] for g in routes["goals"]),"walking route failed: "+pid)
            wet_route=set()
        geometry=check_geometry(v)
        cells={(x,y,z):m for x,y,z,m in v.entries()}
        bounds=box_bounds(set(cells))
        missing={m.split("[",1)[0] for m in cells.values()}-material_registry
        unknown.update(missing)
        require(not missing,f"{pid}: unsupported native BlockID source entries {sorted(missing)}")
        mode=mode_for(pid)
        guard,checks=guards(cells,mode,wet_route)
        read_bounds=checks["bounds"]
        require(max(abs(read_bounds[i]) for i in (0,2,3,5))<=REACH,"structure exceeds full reach256")
        low=max(64,WORLD_MIN-read_bounds[1]);high=min(260,WORLD_MAX-read_bounds[4])
        if pid=="leviathan_cage":
            low=WORLD_MIN-read_bounds[1];high=min(62-read_bounds[4],WORLD_MAX-read_bounds[4])
        require(low<=high,"no valid origin height")
        try:actors,actor_proof=actor_map(p,module,cells)
        except (ValueError,AttributeError,KeyError) as exc:raise ValueError(f"{pid}: actor map failed: {exc}") from exc
        total_chest+=sum(a["type"]=="Chest" for a in actor_proof)
        total_entries+=sum(a.get("entries",0) for a in actor_proof)
        total_spawners+=sum(a["type"]=="MobSpawner" for a in actor_proof)
        total_trials+=sum(a["type"]=="TrialSpawner" for a in actor_proof)
        total_vaults+=sum(a["type"]=="Vault" for a in actor_proof)
        script,nboxes=serialize(v,actors,guard)
        spath=f"structures/fantasy/{alias}.tesf";fpath=f"features/fantasy/{alias}.yml"
        require(spath not in original and fpath not in original,"alias clobbers base")
        (output/spath).write_text(script,encoding="utf-8",newline="\n")
        ft=feature_text(alias,feature,low,high,mode);(output/fpath).write_text(ft,encoding="utf-8",newline="\n")
        added|={spath,fpath}
        biome=NATURAL.get(pid);bpath=None
        if biome:
            bpath=biome_map[biome][0];append_biome_ref(output/bpath,feature);changed.add(bpath)
        with open(proof/(alias+".tsv.gz"),"wb") as raw:
            with gzip.GzipFile(filename="",fileobj=raw,mode="wb",mtime=0) as f:
                for x,y,z,m in sorted(v.entries()):f.write(f"{x}\t{y}\t{z}\tminecraft:{m}\n".encode())
        records[alias]=dict(profile_id=pid,historical_source_root=p["featureRootId"],source_path=p["sourcePath"],source_blob_sha1=p["gitBlobSha1"],
            loot_companion=p["lootCompanionPath"],loot_sha256=sha((REPO/p["lootCompanionPath"]).read_bytes()),
            script=spath,script_sha256=sha(script.encode()),feature=feature,feature_path=fpath,feature_sha256=sha(ft.encode()),
            natural_candidate=bool(biome),biome=biome,biome_path=bpath,mode=mode,origin_min=low,origin_max=high,
            guard=checks,bounds_all_writes=bounds,cuboids=nboxes,geometry=geometry,metrics=metrics(v),route=routes,
            clearance=clearance,actors=actor_proof)
        print("OVERLAY_PROFILE",alias,mode,biome or "unreferenced",bounds,len(cells),len(actor_proof),flush=True)
        del v,cells,script,actors,guard
    require((total_chest,total_entries,total_spawners,total_trials,total_vaults)==(CHEST_COUNT,ENTRY_COUNT,42,6,6),"total actor/entry count drift")
    final=files(output)
    require(set(original)<=set(final),"base path missing")
    require(set(final)-set(original)==added,"unexpected additional paths")
    require({p for p in original if original[p]!=final[p]}==changed,"unexpected base edits")
    require(all(final[p]==original[p] for p in base_structures|base_features),"historical structure/feature overwritten")
    final_biomes=map_biomes(output);require(set(final_biomes)==set(biome_map),"biome ID drift")
    for key,(path,old) in biome_map.items():
        exp=copy.deepcopy(old)
        if key in NATURAL.values():
            pid=next(p for p,b in NATURAL.items() if b==key);exp["features"]["structures"].append("R16_AUTHOR_"+pid.upper())
        require(final_biomes[key][1]==exp,"unexpected biome changes")
    result=dict(scope="INITIAL TEST overlay only; synthetic geometry and static registration. Native compile, natural frequency, client and host acceptance PENDING.",
        base_tree=BASE_SHA,base_files=BASE_COUNT,base_tesf=len(base_structures),base_fantasy_tesf=len(base_fantasy),
        base_features=len(base_features),biome_ids_preserved=len(biome_map),target_r16_profiles_preserved_by_unchanged_distribution=True,
        output_tree=tree_from_files(final)[0],output_files=len(final),new_aliases=SOURCE_COUNT,new_feature_configs=SOURCE_COUNT,
        attached_natural_candidates=len(NATURAL),unreferenced_lab_aliases=SOURCE_COUNT-len(NATURAL),
        chests=total_chest,probabilistic_entries=total_entries,spawners=total_spawners,trial_spawners=total_trials,vaults=total_vaults,explicit_material_equivalents={'red_nether_bricks':'red_nether_brick'},persistent_authored_leaves=True,unknown_static_block_ids=sorted(unknown),
        changed_biomes=sorted(changed),added_paths=sorted(added),base_paths_retained=len(original),records=records)
    (proof/"manifest.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (proof/"profiles.tsv").write_text("".join(alias+"\t"+"\t".join(map(str,r["bounds_all_writes"]))+"\t"+str(r["metrics"]["explicit_cells"])+"\n" for alias,r in records.items()),encoding="utf-8")
    (proof/"bounds.tsv").write_text("alias\tmode\twrite_min_x\twrite_min_y\twrite_min_z\twrite_max_x\twrite_max_y\twrite_max_z\tread_min_x\tread_min_y\tread_min_z\tread_max_x\tread_max_y\tread_max_z\n"+
        "".join(a+"\t"+r["mode"]+"\t"+"\t".join(map(str,r["bounds_all_writes"]+r["guard"]["bounds"]))+"\n" for a,r in records.items()),encoding="utf-8")
    if archive:
        with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for path in sorted(final):
                info=zipfile.ZipInfo(path,(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
                z.writestr(info,(output/path).read_bytes())
        with zipfile.ZipFile(archive) as z:
            require(z.testzip() is None and set(z.namelist())==set(final),"ZIP verification failed")
            require(all(sha(z.read(p))==h for p,h in final.items()),"ZIP byte mismatch")
        (proof/"archive.sha256").write_text(sha(archive.read_bytes())+"  "+archive.name+"\n")
    require(tree_from_files(files(base))==(BASE_SHA,BASE_COUNT),"base changed")
    (proof/"INCOMPLETE").unlink()
    print("R16_INITIAL_OVERLAY_RESULT",result["output_tree"],result["output_files"],total_chest,total_entries,total_spawners,len(NATURAL),flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ("base","output","proof"):parser.add_argument(n,type=Path)
    parser.add_argument("--archive",type=Path)
    args=parser.parse_args();compose(args.base,args.output,args.proof,args.archive)
