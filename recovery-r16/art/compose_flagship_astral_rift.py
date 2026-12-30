#!/usr/bin/env python3
"""Separate gameplay-rich flagship draft; active pack untouched."""
import argparse,hashlib,json,gzip,re,shutil
from pathlib import Path
from architecture import write_script,metrics
from compose import full_bounds
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render
from flagship_astral_rift import astral_rift,CHESTS,SPAWNERS
from biomes.biome_art_recipe import tree

BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
ROOT='fantasy_astral_gate'
def compose(source,output,proof):
    if tree(source)!=(BASE,1591):raise ValueError('exact Study11 source required')
    if output.exists() or proof.exists():raise ValueError('fresh output required')
    shutil.copytree(source,output);proof.mkdir()
    v=astral_rift();clearance=clear_supported_paths(v);assert clearance['applied']
    r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds;r['routes']=route_audit(v);assert all(g['reachable'] for g in r['routes']['goals'])
    rel=f'structures/fantasy/{ROOT}.tesf';p=output/rel;r['cuboids']=write_script(v,p)
    text=p.read_text();actors=[]
    for (x,y,z),(name,items) in CHESTS.items():
        item_tags=','.join(f"{{Slot:{slot}b,Name:'minecraft:{id}',Count:{count}b,Damage:0s,WasPickedUp:0b}}" for slot,id,count in items)
        literal="minecraft:chest[facing=north,type=single,waterlogged=false]{CustomName:'"+name+"',Items:["+item_tags+"]}"
        base=f'block({x},{y},{z},"minecraft:chest",true);'
        assert text.count(base)==1,(x,y,z)
        text=text.replace(base,f'block({x},{y},{z},"{literal}",true);')
        actors.append({'position':[x,y,z],'type':'Chest','name':name,'items':items})
    for (x,y,z),entity in SPAWNERS.items():
        base=f'block({x},{y},{z},"minecraft:mob_spawner",true);'
        literal="minecraft:mob_spawner{EntityIdentifier:'"+entity+"',SpawnCount:1s,MinSpawnDelay:300s,MaxSpawnDelay:600s,MaxNearbyEntities:3s,RequiredPlayerRange:12s,SpawnRange:3s,Delay:100s}"
        assert text.count(base)==1
        text=text.replace(base,f'block({x},{y},{z},"{literal}",true);')
        actors.append({'position':[x,y,z],'type':'MobSpawner','entity':entity})
    p.write_text(text)
    feature=output/'features/fantasy/astral_gates.yml'
    original=feature.read_text();assert original.count('max: 267')==1
    cap=319-bounds[4];feature.write_text(original.replace('max: 267',f'max: {cap}'))
    r['script_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();r['terrain_clearance']=clearance;r['loot_and_guardian_intents']=actors;r['maximum_origin_y']=cap
    assert set(re.findall(r'"minecraft:([a-z0-9_]+)"',(source/rel).read_text()))<=set(r['counts'])
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
    render(v,proof/(ROOT+'.png'));render(v,proof/(ROOT+'-opposite.png'),angle=2)
    new,count=tree(output)
    result={'scope':'separate flagship draft, no final artistic or production acceptance','candidate_tree_sha256':new,'candidate_files':count,'structures':{ROOT:r}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    (proof/'actors.tsv').write_text(''.join(f'{x}\t{y}\t{z}\tChest\t{name}\t'+','.join(f'{slot}:minecraft:{id}:{qty}' for slot,id,qty in items)+'\n' for (x,y,z),(name,items) in CHESTS.items())+''.join(f'{x}\t{y}\t{z}\tMobSpawner\t{entity}\t-\n' for (x,y,z),entity in SPAWNERS.items()))
    print('FLAGSHIP_DRAFT',new,count,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(actors),'actors')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
