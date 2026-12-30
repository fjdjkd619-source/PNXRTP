#!/usr/bin/env python3
"""Separate volcanic fortress draft using exact actual Study11 source. No active pack changes."""
from pathlib import Path
import argparse,copy,gzip,hashlib,json,shutil
from architecture import write_script,metrics
from compose import full_bounds
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
from flagship_obsidian_crown import obsidian_crown,CHESTS,SPAWNERS,audit_guardian_darkness
from validate_source_profiles import validate as validate_source_profiles
from biomes.biome_art_recipe import tree

BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
ROOT='fantasy_dark_citadel'
# Real Bedrock enchantment IDs. Metadata is independently checked by native ItemHelper
# and by the actual LevelDB chest inventory/raw verifier in the actor-only fixture.
RELICS={
    ('Cinderbound Ossuary',4):('Cindersworn', 'The last blade of the sealed ossuary.', ((10,3),(13,1))),
    ('Archive of Sealed Oaths',3):('The Black Ledger', 'An oath written before the mountain shattered.', ()),
    ('Ember Forge Commission',4):('Emberwright', 'Forged to cut through the heart of the volcano.', ((15,3),(17,2))),
    ('Keeper of the Black Archive',3):('Warden of the Black Archive', 'The mountain keeps its own records.', ((35,2),(17,2))),
    ('Crownward Relics',4):('Crownward Helm', 'For the watcher who guards the black summit.', ((0,3),(17,2))),
    ('The Shattered Crown',4):('The Shattered Crown', 'The last heir carries the fire of the citadel.', ((9,4),(13,2),(17,2))),
}

def compose(source,output,proof):
    profile_errors=validate_source_profiles()
    assert not profile_errors, f"source profile validation failed: {profile_errors}"
    assert tree(source)==(BASE,1591)
    assert not output.exists() and not proof.exists()
    shutil.copytree(source,output);proof.mkdir()
    v=obsidian_crown();clearance=clear_supported_paths(v);assert clearance['applied']
    r=metrics(v);r.update(check_geometry(v));cells={(x,y,z):m for x,y,z,m in v.entries()}
    lava={p for p,m in cells.items() if m=='lava'}
    exposed=sum(cells.get((x+dx,y+dy,z+dz)) in (None,'air') for x,y,z in lava for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)))
    assert lava and not exposed,(len(lava),exposed)
    r['lava_cells']=len(lava);r['exposed_lava_faces']=exposed
    r['authored_guardian_darkness']=audit_guardian_darkness(v);assert all(p['passed'] for p in r['authored_guardian_darkness'])
    bounds=full_bounds(v);r['bounds_all_writes']=bounds
    r['routes']=route_audit(v);assert all(g['reachable'] for g in r['routes']['goals'])
    script=output/'structures/fantasy'/f'{ROOT}.tesf';r['cuboids']=write_script(v,script)
    text=script.read_text();actors=[];metadata=[];found=set()
    for (x,y,z),(name,items) in CHESTS.items():
        name=name.replace("'", "’")
        tags=[]
        for slot,item,count in items:
            extra=''
            if (name,slot) in RELICS:
                title,lore,ench=RELICS[(name,slot)];found.add((name,slot))
                enchTag=(',ench:['+','.join(f'{{id:{e}s,lvl:{l}s}}' for e,l in ench)+']') if ench else ''
                extra=f",tag:{{display:{{Name:'{title}',Lore:['{lore}']}}{enchTag}}}"
                metadata.append((name,str(slot),title,lore,','.join(f'{e}:{l}' for e,l in ench) or '-'))
            tags.append(f"{{Slot:{slot}b,Name:'minecraft:{item}',Count:{count}b,Damage:0s,WasPickedUp:0b{extra}}}")
        item_tags=','.join(tags)
        literal="minecraft:chest[facing=north,type=single,waterlogged=false]{CustomName:'"+name+"',Items:["+item_tags+"]}"
        base=f'block({x},{y},{z},"minecraft:chest",true);'
        assert text.count(base)==1,(x,y,z)
        text=text.replace(base,f'block({x},{y},{z},"{literal}",true);')
        actors.append({'position':[x,y,z],'type':'Chest','name':name,'items':items})
    assert found==set(RELICS)
    for (x,y,z),entity in SPAWNERS.items():
        base=f'block({x},{y},{z},"minecraft:mob_spawner",true);'
        literal="minecraft:mob_spawner{EntityIdentifier:'"+entity+"',SpawnCount:1s,MinSpawnDelay:300s,MaxSpawnDelay:600s,MaxNearbyEntities:3s,RequiredPlayerRange:12s,SpawnRange:3s,Delay:100s}"
        assert text.count(base)==1
        text=text.replace(base,f'block({x},{y},{z},"{literal}",true);')
        actors.append({'position':[x,y,z],'type':'MobSpawner','entity':entity})
    script.write_text(text)
    feature=output/'features/fantasy/dark_citadels.yml';content=feature.read_text()
    cap=319-bounds[4];assert cap==184 and content.count('max: 220')==1
    feature.write_text(content.replace('max: 220',f'max: {cap}',1))
    r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest()
    r['terrain_clearance']=clearance;r['loot_and_guardian_intents']=actors;r['named_relics']=len(RELICS)
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
    PALETTE.update({'blackstone':(45,42,49),'polished_blackstone':(76,69,82),'polished_blackstone_bricks':(72,66,79),'gilded_blackstone':(156,121,59),'basalt':(75,72,82),'lava':(242,100,14),'orange_stained_glass':(240,140,51),'red_stained_glass':(180,65,57),'bone_block':(224,211,182),'chest':(174,100,51),'mob_spawner':(40,56,60)})
    render(v,proof/(ROOT+'.png'));render(v,proof/(ROOT+'-opposite.png'),angle=2)
    cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,proof/(ROOT+'-cutaway.png'))
    (proof/'actors.tsv').write_text(''.join('\t'.join(map(str,a['position']))+'\t'+a['type']+'\t'+(a['name']+'\t'+','.join(f'{slot}:minecraft:{item}:{qty}' for slot,item,qty in a['items']) if a['type']=='Chest' else a['entity']+'\t-')+'\n' for a in actors))
    (proof/'relics.tsv').write_text(''.join('\t'.join(x)+'\n' for x in metadata))
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    (proof/'goals.tsv').write_text(''.join('\t'.join(map(str,(ROOT,*g)))+'\n' for g in r['goals']))
    new,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==['features/fantasy/dark_citadels.yml','structures/fantasy/'+ROOT+'.tesf']
    profile_doc=Path(__file__).with_name('source_profiles.v1.json')
    profile_data=json.loads(profile_doc.read_text(encoding='utf-8'))
    profile_entry=next(p for p in profile_data['profiles'] if p['profileId']=='obsidian_crown')
    result={'scope':'separate volcanic crown fortress with actual lava basins and four guardian sentinels, no final artistic acceptance','base_tree_sha256':BASE,'candidate_tree_sha256':new,'candidate_files':count,'delta':delta,'authoring_source_profile':{'profileId':profile_entry['profileId'],'sourcePath':profile_entry['sourcePath'],'gitBlobSha1':profile_entry['gitBlobSha1'],'manifestSha256':hashlib.sha256(profile_doc.read_bytes()).hexdigest()},'structures':{ROOT:r}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print('FLAGSHIP_OBSIDIAN_CROWN_DRAFT',new,count,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(actors),'actors')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
