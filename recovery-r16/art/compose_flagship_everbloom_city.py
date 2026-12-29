#!/usr/bin/env python3
"""Separate living tree-city draft using exact actual Study11 source. No active pack changes."""
from pathlib import Path
import argparse,copy,gzip,hashlib,json,shutil
from architecture import write_script,metrics
from compose import full_bounds
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
from flagship_everbloom_city import arbor_city,CHESTS,SPAWNERS,ROOT
from validate_source_profiles import validate as validate_source_profiles
from biomes.biome_art_recipe import tree

BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
# Real Bedrock enchantment IDs. Metadata is independently checked by native ItemHelper
# and by the actual LevelDB chest inventory/raw verifier in the actor-only fixture.
RELICS={
    ("Rootbound Royal Crypt",4):("Rootbreaker of the First Arbor","The last blade of the buried dynasty.",((9,4),(17,2))),
    ("Archivist’s Oath",4):("Chronicle of the Living Crown","The archive records each age of the elder tree.",()),
    ("Guild of the Verdant Ring",4):("Guildmaster’s Heartwood Pick","A gift of the subterranean guild.",((15,4),(17,2))),
    ("Sanctuary of the Bloom",4):("Crest of the Blossom Keeper","Blessed by the flowering sanctuary.",((0,3),(17,2))),
    ("Astronomer’s Leafglass Cabinet",4):("Lens of the Living Constellation","The observatory charts the sky between the leaves.",()),
    ("Crown of the First Arbor",4):("Longbow of the First Spring","Inherited from the ancient royal guard.",((19,4),(17,2))),
}

def compose(source,output,proof):
    profile_errors=validate_source_profiles()
    assert not profile_errors, f"source profile validation failed: {profile_errors}"
    assert tree(source)==(BASE,1591)
    assert not output.exists() and not proof.exists()
    shutil.copytree(source,output);proof.mkdir()
    v=arbor_city();clearance=clear_supported_paths(v);assert clearance['applied']
    r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds
    r['routes']=route_audit(v);assert all(g['reachable'] for g in r['routes']['goals'])
    script=output/'structures/fantasy'/f'{ROOT}.tesf';r['cuboids']=write_script(v,script)
    text=script.read_text();actors=[];metadata=[];found=set()
    # Real Bedrock persistent_bit via the native Terra Java-state mapping.
    leaves=('oak_leaves','azalea_leaves','flowering_azalea_leaves')
    for leaf in leaves:
        text=text.replace(f'"minecraft:{leaf}"',f'"minecraft:{leaf}[persistent=true]"')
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
    feature=output/'features/fantasy/canopy_walks.yml';content=feature.read_text()
    cap=319-bounds[4];assert content.count('max: $meta.yml:top-y')==1
    feature.write_text(content.replace('max: $meta.yml:top-y',f'max: {cap}',1))
    r['max_origin_y']=cap
    r['persistent_leaf_cells']=sum(m in leaves for x,y,z,m in v.entries())
    (proof/(ROOT+'-persistent-leaf-count.txt')).write_text(str(r['persistent_leaf_cells'])+'\n')
    r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest()
    r['terrain_clearance']=clearance;r['loot_and_guardian_intents']=actors;r['named_relics']=len(RELICS)
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
    PALETTE.update({'chest':(173,112,54),'mob_spawner':(47,64,69),'dark_oak_log':(75,49,32),'stripped_dark_oak_log':(105,71,42),'oak_leaves':(94,138,69)})
    render(v,proof/(ROOT+'.png'),max_pixels=1500);render(v,proof/(ROOT+'-opposite.png'),angle=2,max_pixels=1500)
    cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,proof/(ROOT+'-cutaway.png'),max_pixels=1500)
    (proof/'actors.tsv').write_text(''.join('\t'.join(map(str,a['position']))+'\t'+a['type']+'\t'+(a['name']+'\t'+','.join(f'{slot}:minecraft:{item}:{qty}' for slot,item,qty in a['items']) if a['type']=='Chest' else a['entity']+'\t-')+'\n' for a in actors))
    (proof/'relics.tsv').write_text(''.join('\t'.join(x)+'\n' for x in metadata))
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    (proof/'goals.tsv').write_text(''.join('\t'.join(map(str,(ROOT,*g)))+'\n' for g in r['goals']))
    new,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==['features/fantasy/canopy_walks.yml','structures/fantasy/'+ROOT+'.tesf']
    profile_doc=Path(__file__).with_name('source_profiles.v1.json')
    profile_data=json.loads(profile_doc.read_text(encoding='utf-8'))
    profile_entry=next(p for p in profile_data['profiles'] if p['profileId']=='everbloom_city')
    result={'scope':'separate flagship living tree city and persistent foliage, no final artistic acceptance','base_tree_sha256':BASE,'candidate_tree_sha256':new,'candidate_files':count,'delta':delta,'authoring_source_profile':{'profileId':profile_entry['profileId'],'sourcePath':profile_entry['sourcePath'],'gitBlobSha1':profile_entry['gitBlobSha1'],'manifestSha256':hashlib.sha256(profile_doc.read_bytes()).hexdigest()},'structures':{ROOT:r}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print('FLAGSHIP_EVERBLOOM_DRAFT',new,count,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(actors),'actors')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
