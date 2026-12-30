#!/usr/bin/env python3
"""Independent Stormglass Orrery draft; exact Study11 input, no active pack mutation."""
import argparse,copy,gzip,hashlib,json,shutil
from pathlib import Path
from architecture import write_script,metrics
from compose import full_bounds
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
from flagship_stormglass_observatory import observatory,CHESTS,SPAWNERS,ROOT,BLACK,BRONZE,ORANGE,RED
from validate_source_profiles import validate as validate_source_profiles
from biomes.biome_art_recipe import tree

BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
RELICS={
    'The Buried Clockmaker':('Chronometer Pick','A tool made below the buried cathedral.',((15,5),(17,3))),
    'Sealed Ember Vault':('Sunfall Edge','The edge was tempered in stormglass flame.',((9,4),(17,3))),
    'Cartographer of the Ashen Sky':('Ashen Meridian Lens','The maps follow the stars beyond the ash.',()),
    'Alchemist of the Stormglass':('Crucible of a Thousand Dawns','A rare workbench of celestial alchemy.',()),
    'The Great Meridian':('The Meridian of Lost Hours','A clock from the vanished observatory guild.',()),
    'The Constellation Key':('The Starfall Bow','Its ivory arcs echo the instrument above.',((19,4),(17,2))),
}
def compose(source,output,proof):
    profile_errors=validate_source_profiles()
    assert not profile_errors, f"source profile validation failed: {profile_errors}"
    if tree(source)!=(BASE,1591):raise ValueError('exact Study11 source required')
    if output.exists() or proof.exists():raise ValueError('fresh output required')
    shutil.copytree(source,output);proof.mkdir()
    v=observatory();clear=clear_supported_paths(v);assert clear['applied'],clear
    r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds
    r['routes']=route_audit(v);assert all(g['reachable'] for g in r['routes']['goals'])
    script=output/'structures/fantasy'/f'{ROOT}.tesf';r['cuboids']=write_script(v,script)
    text=script.read_text().replace('"minecraft:flowering_azalea_leaves"','"minecraft:flowering_azalea_leaves[persistent=true]"');actors=[];metadata=[]
    for (x,y,z),(name,items) in CHESTS.items():
        tags=[]
        for slot,item,count in items:
            extra=''
            if slot==4:
                title,lore,ench=RELICS[name]
                enchTag=(',ench:['+','.join(f'{{id:{e}s,lvl:{l}s}}' for e,l in ench)+']') if ench else ''
                extra=f",tag:{{display:{{Name:'{title}',Lore:['{lore}']}}{enchTag}}}"
                metadata.append((name,str(slot),title,lore,','.join(f'{e}:{l}' for e,l in ench) or '-'))
            tags.append(f"{{Slot:{slot}b,Name:'minecraft:{item}',Count:{count}b,Damage:0s,WasPickedUp:0b{extra}}}")
        literal="minecraft:chest[facing=north,type=single,waterlogged=false]{CustomName:'"+name+"',Items:["+",".join(tags)+"]}"
        base=f'block({x},{y},{z},"minecraft:chest",true);';assert text.count(base)==1
        text=text.replace(base,f'block({x},{y},{z},"{literal}",true);')
        actors.append({'position':[x,y,z],'type':'Chest','name':name,'items':items})
    assert len(metadata)==6
    for (x,y,z),entity in SPAWNERS.items():
        base=f'block({x},{y},{z},"minecraft:mob_spawner",true);';assert text.count(base)==1
        literal="minecraft:mob_spawner{EntityIdentifier:'"+entity+"',SpawnCount:1s,MinSpawnDelay:300s,MaxSpawnDelay:600s,MaxNearbyEntities:3s,RequiredPlayerRange:12s,SpawnRange:3s,Delay:100s}"
        text=text.replace(base,f'block({x},{y},{z},"{literal}",true);')
        actors.append({'position':[x,y,z],'type':'MobSpawner','entity':entity})
    script.write_text(text)
    feature=output/'features/fantasy/ashen_sky_observatories.yml';content=feature.read_text()
    cap=319-bounds[4];assert content.count('max: 223')==1 and cap<223
    feature.write_text(content.replace('max: 223',f'max: {cap}',1));r['max_origin_y']=cap
    r['persistent_leaf_cells']=sum(m=='flowering_azalea_leaves' for x,y,z,m in v.entries())
    (proof/(ROOT+'-persistent-leaf-count.txt')).write_text(str(r['persistent_leaf_cells'])+'\n')
    r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest();r['terrain_clearance']=clear;r['loot_and_guardian_intents']=actors;r['named_relics']=len(RELICS)
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}'+('[persistent=true]' if m=='flowering_azalea_leaves' else '')+'\n')
    PALETTE.update({BLACK:(44,41,49),BRONZE:(187,111,63),ORANGE:(253,135,45),RED:(164,57,38),'chest':(173,112,54),'mob_spawner':(47,64,69)})
    render(v,proof/(ROOT+'.png'),max_pixels=1500);render(v,proof/(ROOT+'-opposite.png'),angle=2,max_pixels=1500)
    cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,proof/(ROOT+'-cutaway.png'),max_pixels=1500)
    # Two interior section views from actual geometry, not concept art.
    for y,name in ((-9,'crypt'),(44,'meridian')):
        deck=copy.deepcopy(v);deck.a[:y-deck.low,:,:]=0;deck.a[y-deck.low+6:,:,:]=0
        render(deck,proof/(ROOT+'-'+name+'.png'),angle=1)
    (proof/'actors.tsv').write_text(''.join('\t'.join(map(str,a['position']))+'\t'+a['type']+'\t'+(a['name']+'\t'+','.join(f'{slot}:minecraft:{item}:{qty}' for slot,item,qty in a['items']) if a['type']=='Chest' else a['entity']+'\t-')+'\n' for a in actors))
    (proof/'relics.tsv').write_text(''.join('\t'.join(x)+'\n' for x in metadata))
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    (proof/'goals.tsv').write_text(''.join('\t'.join(map(str,(ROOT,*g)))+'\n' for g in r['goals']))
    new,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==['features/fantasy/ashen_sky_observatories.yml','structures/fantasy/'+ROOT+'.tesf']
    profile_doc=Path(__file__).with_name('source_profiles.v1.json')
    profile_entry=next(p for p in json.loads(profile_doc.read_text(encoding='utf-8'))['profiles'] if p['profileId']=='stormglass_observatory')
    result={'scope':'separate flagship clockwork observatory and crypt; no final artistic acceptance','base_tree_sha256':BASE,'candidate_tree_sha256':new,'candidate_files':count,'delta':delta,'authoring_source_profile':{'profileId':profile_entry['profileId'],'sourcePath':profile_entry['sourcePath'],'gitBlobSha1':profile_entry['gitBlobSha1'],'manifestSha256':hashlib.sha256(profile_doc.read_bytes()).hexdigest()},'structures':{ROOT:r}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print('FLAGSHIP_STORMGLASS_DRAFT',new,count,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(actors),'actors')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
