#!/usr/bin/env python3
"""Separate, original flooded Leviathan prison and strict wet-placement candidate."""
from pathlib import Path
import argparse,copy,gzip,hashlib,json,shutil
from architecture import write_script,metrics,cuboids,Voxels
from compose import full_bounds
from compose_natural_draft import check_geometry
from preview import render,PALETTE
from flagship_leviathan_cage import leviathan_cage,swim_audit,CHESTS,SPAWNERS,ROOT
from biomes.biome_art_recipe import tree

BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
RELICS={
    ("Drowned Navigator’s Cache",4):("Lens of the Ninth Tide","The last spyglass of the sunken expedition.",()),
    ("Jailer of the Western Chain",4):("Leviathan’s Chainbreaker","A trident forged for the deep prison.",((29,3),(17,2))),
    ("Keeper of the Tide Seal",4):("Keeper’s Diving Helm","The keeper guards the seal beneath the tide.",((6,3),(17,2))),
    ("Reliquary of the Deep",4):("The Heart of the Leviathan","Once held beneath the deepest shrine.",()),
    ("The Captive Crown",4):("Sceptre of the Captive King","Recovered from the high altar cage.",((9,4),(17,2))),
    ("The Forgotten Pearl Vault",4):("Pearl Vault Key","The forgotten diver’s final tool.",((15,3),(17,2))),
}
GEO=('stone','deepslate','dirt','coarse_dirt','clay','sandstone','red_sandstone','terracotta','mud','packed_mud','andesite','diorite','granite','tuff','calcite','blackstone','basalt','smooth_basalt','obsidian','prismarine','prismarine_bricks','dark_prismarine')
WET=('water','flowing_water')
def loops(box,body):
    x0,y0,z0,x1,y1,z1,_=box
    coords=[];wrappers=[]
    for axis,lo,hi in zip('xyz',(x0,y0,z0),(x1,y1,z1)):
        if lo==hi:coords.append(str(lo))
        else:coords.append(axis);wrappers.append(f'for(num {axis}={lo};{axis}<={hi};{axis}={axis}+1){{')
    return ''.join(wrappers)+body(*coords)+'}'*len(wrappers)

def compose(source,output,proof,guarded):
    assert tree(source)==(BASE,1591)
    if any(p.exists() for p in (output,proof,guarded)):raise ValueError('fresh paths required')
    v=leviathan_cage();r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v)
    r['swim_routes'],wet=swim_audit(v);assert all(g['reachable'] for g in r['swim_routes']['goals'])
    assert r['air_clearance']==r['water_cells']==0
    shutil.copytree(source,output);proof.mkdir()
    script=output/'structures/fantasy'/f'{ROOT}.tesf';r['cuboids']=write_script(v,script)
    text=script.read_text();actors=[];metadata=[];found=set()
    for (x,y,z),(name,items) in CHESTS.items():
        name=name.replace("'", "’");tags=[]
        for slot,item,count in items:
            extra=''
            if (name,slot) in RELICS:
                title,lore,ench=RELICS[(name,slot)];found.add((name,slot))
                enchTag=(',ench:['+','.join(f'{{id:{e}s,lvl:{l}s}}' for e,l in ench)+']') if ench else ''
                extra=f",tag:{{display:{{Name:'{title}',Lore:['{lore}']}}{enchTag}}}"
                metadata.append((name,str(slot),title,lore,','.join(f'{e}:{l}' for e,l in ench) or '-'))
            tags.append(f"{{Slot:{slot}b,Name:'minecraft:{item}',Count:{count}b,Damage:0s,WasPickedUp:0b{extra}}}")
        # A typed native chest is placed in the wet volume. Waterlogged state
        # and actual fluid interactions still require native world acceptance.
        literal="minecraft:chest[facing=north,type=single,waterlogged=false]{CustomName:'"+name+"',Items:["+",".join(tags)+"]}"
        base=f'block({x},{y},{z},"minecraft:chest",true);';assert text.count(base)==1
        text=text.replace(base,f'block({x},{y},{z},"{literal}",true);')
        actors.append({'position':[x,y,z],'type':'Chest','name':name,'items':items})
    assert found==set(RELICS)
    for (x,y,z),entity in SPAWNERS.items():
        base=f'block({x},{y},{z},"minecraft:mob_spawner",true);';assert text.count(base)==1
        literal="minecraft:mob_spawner{EntityIdentifier:'"+entity+"',SpawnCount:1s,MinSpawnDelay:300s,MaxSpawnDelay:600s,MaxNearbyEntities:3s,RequiredPlayerRange:12s,SpawnRange:3s,Delay:100s}"
        text=text.replace(base,f'block({x},{y},{z},"{literal}",true);')
        actors.append({'position':[x,y,z],'type':'MobSpawner','entity':entity})
    script.write_text(text);r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest()
    feature=output/'features/fantasy/leviathan_cages.yml';old=feature.read_text()
    cap=bounds[4]+2;token='max: ${meta.yml:ocean-level} - 8';assert old.count(token)==1
    feature.write_text(old.replace(token,f'max: ${{meta.yml:ocean-level}} - {cap}'))
    r['bounds_all_writes']=bounds;r['maximum_origin_y']=62-cap
    r['loot_and_guardian_intents']=actors;r['named_relics']=len(RELICS)
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
    PALETTE.update({'bone_block':(211,204,182),'chest':(174,100,51),'mob_spawner':(40,56,60)})
    render(v,proof/(ROOT+'.png'),max_pixels=1500);render(v,proof/(ROOT+'-opposite.png'),angle=2,max_pixels=1500)
    cut=copy.deepcopy(v);cut.a[:,:,cut.radius+1:]=0;render(cut,proof/(ROOT+'-cutaway.png'),max_pixels=1500)
    (proof/'actors.tsv').write_text(''.join('\t'.join(map(str,a['position']))+'\t'+a['type']+'\t'+(a['name']+'\t'+','.join(f'{slot}:minecraft:{item}:{qty}' for slot,item,qty in a['items']) if a['type']=='Chest' else a['entity']+'\t-')+'\n' for a in actors))
    (proof/'relics.tsv').write_text(''.join('\t'.join(x)+'\n' for x in metadata))
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    (proof/'goals.tsv').write_text(''.join('\t'.join(map(str,(ROOT,*g)))+'\n' for g in r['goals']))
    (proof/'wet-routes.tsv').write_text(''.join('\t'.join(map(str,p))+'\n' for p in sorted(wet)))
    new,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==['features/fantasy/leviathan_cages.yml','structures/fantasy/'+ROOT+'.tesf']
    # Strict seawater clearance on every authored block and the full proved
    # wet route. Only the exact y=0 footprints may receive supports <=12.
    # No authored solid removal, no air writes, no clearing entire ocean.
    bottom=Voxels(radius=v.radius,low=0,high=v.high)
    for x,y,z,m in v.entries():
        if y==0:bottom.set(x,y,z,'stone')
    check=Voxels(radius=v.radius,low=0,high=v.high)
    for x,y,z,m in v.entries():
        if y>0:check.set(x,y,z,'stone')
    for x,y,z in wet:
        assert v.at(x,y,z)==0;check.set(x,y,z,'stone')
    fboxes=cuboids(bottom);cboxes=cuboids(check)
    def wettest(i,x,y,z):
        n=f'w{i}';return f'str {n}=getBlock({x},{y},{z});bool wet{i}=false;'+''.join(f'if({n}=="minecraft:{m}")wet{i}=true;' for m in WET)+f'if(!wet{i})fail;'
    def foot_test(i,x,y,z):
        n=f'f{i}';g=f'good{i}';return f'str {n}=getBlock({x},0,{z});bool {g}=false;'+''.join(f'if({n}=="minecraft:{m}"){g}=true;' for m in WET+GEO)+f'if(!{g})fail;str b{i}=getBlock({x},-1,{z});for(num d=2;d<=13;d=d+1){{if(b{i}!="minecraft:water"){{if(b{i}!="minecraft:flowing_water")break;}}b{i}=getBlock({x},-d,{z});}}bool solid{i}=false;'+''.join(f'if(b{i}=="minecraft:{m}")solid{i}=true;' for m in GEO)+f'if(!solid{i})fail;'
    prefix=['// Strict preflight: all authored superstructure and full swim paths must be native ocean water.']
    prefix.extend(loops(b,lambda x,y,z,i=i:wettest(i,x,y,z)) for i,b in enumerate(cboxes))
    prefix.extend(loops(b,lambda x,y,z,i=i:foot_test(i,x,y,z)) for i,b in enumerate(fboxes))
    prefix.extend(loops(b,lambda x,y,z,i=i:f'for(num d=1;d<=12;d=d+1){{str gap{i}=getBlock({x},-d,{z});bool fill{i}=false;if(gap{i}=="minecraft:water")fill{i}=true;if(gap{i}=="minecraft:flowing_water")fill{i}=true;if(!fill{i})break;block({x},-d,{z},"minecraft:prismarine_bricks",true);}}') for i,b in enumerate(fboxes))
    shutil.copytree(output,guarded);gs=guarded/'structures/fantasy'/f'{ROOT}.tesf';gs.write_text('\n'.join(prefix)+'\n'+text)
    guarded_id,gcount=tree(guarded)
    r['surface_footing_columns']=sum(1 for _ in bottom.entries())
    r['max_added_support']=r['surface_footing_columns']*12
    r['wet_clearance_reads']=sum(1 for _ in check.entries())
    r['guarded_tree_sha256']=guarded_id;r['guarded_script_sha256']=hashlib.sha256(gs.read_bytes()).hexdigest()
    assert gcount==count
    (proof/'footing.tsv').write_text(''.join(f'{x}\t{z}\n' for x,y,z,_ in sorted(bottom.entries())))
    result={'scope':'separate underwater architectural draft; swim routes geometrically clear, not client swimming or natural frequency; no active changes','base_tree_sha256':BASE,'candidate_tree_sha256':new,'candidate_files':count,'delta':delta,'structures':{ROOT:r}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print('LEVIATHAN_CAGE',new,guarded_id,r['dimensions'],r['explicit_cells'],len(actors),'actors',len(wet),'wet-cells',r['surface_footing_columns'],'feet')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof','guarded'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof,a.guarded)
