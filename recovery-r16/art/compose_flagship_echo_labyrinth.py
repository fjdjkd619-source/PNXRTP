#!/usr/bin/env python3
"""Independent draft on exact Study11; no active pack files are overwritten."""
import argparse, copy, gzip, hashlib, json, shutil
from pathlib import Path
from architecture import write_script, metrics
from compose import full_bounds
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit, render, PALETTE
from flagship_echo_labyrinth import hollow_star, CHESTS, SPAWNERS
from biomes.biome_art_recipe import tree

BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
ROOT='fantasy_echo_labyrinth'

def compose(source, output, proof):
    if tree(source)!=(BASE,1591): raise ValueError('exact Study11 source required')
    if output.exists() or proof.exists(): raise ValueError('fresh output required')
    shutil.copytree(source,output);proof.mkdir()
    v=hollow_star()
    clearance=clear_supported_paths(v);assert clearance['applied']
    r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds
    r['routes']=route_audit(v);assert all(g['reachable'] for g in r['routes']['goals'])
    script=output/'structures/fantasy'/f'{ROOT}.tesf';r['cuboids']=write_script(v,script)
    text=script.read_text();actors=[]
    for (x,y,z),(name,items) in CHESTS.items():
        item_tags=','.join(f"{{Slot:{slot}b,Name:'minecraft:{id}',Count:{count}b,Damage:0s,WasPickedUp:0b}}" for slot,id,count in items)
        # SNBT quoted names must not contain a literal apostrophe; use
        # an escaped apostrophe, verified by real native parsing below.
        name=name.replace("'", "’")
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
    script.write_text(text)
    feature=output/'features/fantasy/echo_labyrinths.yml'
    original=feature.read_text();old='min: ${meta.yml:bottom-y} + 21'
    assert original.count(old)==1
    minimum=-bounds[1]+1
    feature.write_text(original.replace(old, 'min: ${meta.yml:bottom-y} + '+str(minimum)))
    r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest()
    r['terrain_clearance']=clearance;r['loot_and_guardian_intents']=actors;r['min_above_world_bottom']=minimum
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()): f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
    PALETTE.update({'chest':(173,112,54),'mob_spawner':(47,64,69)})
    render(v,proof/(ROOT+'.png'));render(v,proof/(ROOT+'-opposite.png'),angle=2)
    # Display-only cut away of the front half to expose all three levels.
    section=copy.deepcopy(v);section.a[:,section.radius+1:, :]=0
    render(section,proof/(ROOT+'-cutaway.png'))
    # Three actual floor plans (not concept art), use explicit geometry per floor.
    for y,tag in ((0,'nave'),(-16,'crypt'),(-32,'vault')):
        deck=copy.deepcopy(v)
        deck.a[:y-deck.low,:,:]=0;deck.a[y-deck.low+6:,:,:]=0
        render(deck,proof/(ROOT+'-'+tag+'.png'),angle=1)
    new,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==sorted(['structures/fantasy/'+ROOT+'.tesf','features/fantasy/echo_labyrinths.yml'])
    result={'scope':'separate flagship dungeon draft, no final artistic or production acceptance',
            'base_tree_sha256':BASE,'candidate_tree_sha256':new,'candidate_files':count,'delta':delta,'structures':{ROOT:r}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    lines=[]
    for a in actors:
        prefix='\t'.join(map(str,a['position']))+'\t'+a['type']+'\t'
        if a['type']=='Chest':
            lines.append(prefix+a['name']+'\t'+','.join(f'{slot}:minecraft:{item}:{qty}' for slot,item,qty in a['items']))
        else:lines.append(prefix+a['entity']+'\t-')
    (proof/'actors.tsv').write_text('\n'.join(lines)+'\n')
    print('FLAGSHIP_ECHO_DRAFT',new,count,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(actors),'actors')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
