#!/usr/bin/env python3
"""Separate exact Study11 Chronovault of the Four Seasons candidate, native relics and trial vault."""
import argparse,copy,gzip,hashlib,json,shutil
from pathlib import Path
from architecture import write_script,metrics
from compose import full_bounds
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
from flagship_hourglass_gardens import hourglass_gardens,CHESTS,SPAWNERS,TRIAL,VAULT,ROOT,BRONZE,VERDIGRIS,ROSE,AMBER,JADE
from validate_source_profiles import validate as validate_source_profiles
from compose_flagship_boreal_crown import replace_actor
from compose_stormglass_trial_variant import TRIAL_LITERAL,VAULT_LITERAL
from biomes.biome_art_recipe import tree
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
RELICS={
 'Spring Archive':('Codex of the First Bloom','The hourglass once grew the first spring.',((17,3),)),
 'Winter Archive':('Frost of the Last Hour','The blade that halted a thousand winters.',((9,4),(17,3))),
 'Roots of Time':('Rootkeeper Pick','Its edge remembers the oldest stone.',((15,5),(17,3))),
 'The Buried Clock':('Armor of the Borrowed Hour','The clock holds one impossible moment.',((0,4),(17,3))),
 'Gardener of Spring':('Bow of the Evergarden','The first garden has never forgotten.',((19,4),(17,2))),
 'The Autumn Keeper':('Lens of the Falling Leaf','Watch the light turn into autumn.',()),
 'Crown of the Four Seasons':('Crown of the Chronovault','The bearer guards the seasons themselves.',((0,4),(17,3))),
}
def compose(source,output,proof):
    profile_errors=validate_source_profiles()
    assert not profile_errors, f"source profile validation failed: {profile_errors}"
    assert tree(source)==(BASE,1591) and not output.exists() and not proof.exists()
    shutil.copytree(source,output);proof.mkdir()
    v=hourglass_gardens();clear=clear_supported_paths(v);assert clear['applied'],clear
    r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds
    r['routes']=route_audit(v);assert all(g['reachable'] for g in r['routes']['goals'])
    script=output/'structures/fantasy'/f'{ROOT}.tesf';r['cuboids']=write_script(v,script)
    leaves={'azalea_leaves','flowering_azalea_leaves'}
    text=script.read_text()
    for leaf in leaves:text=text.replace(f'"minecraft:{leaf}"',f'"minecraft:{leaf}[persistent=true]"')
    r['persistent_leaf_cells']=sum(r['counts'].get(leaf,0) for leaf in leaves)
    (proof/(ROOT+'-persistent-leaf-count.txt')).write_text(str(r['persistent_leaf_cells'])+'\n')
    actors=[];metadata=[]
    for pos,(name,items) in CHESTS.items():
        tags=[]
        for slot,item,count in items:
            extra=''
            if slot==4:
                title,lore,ench=RELICS[name]
                tag=(',ench:['+','.join(f'{{id:{e}s,lvl:{l}s}}' for e,l in ench)+']') if ench else ''
                extra=f",tag:{{display:{{Name:'{title}',Lore:['{lore}']}}{tag}}}"
                metadata.append((name,str(slot),title,lore,','.join(f'{e}:{l}' for e,l in ench) or '-'))
            tags.append(f"{{Slot:{slot}b,Name:'minecraft:{item}',Count:{count}b,Damage:0s,WasPickedUp:0b{extra}}}")
        literal="minecraft:chest[facing=north,type=single,waterlogged=false]{CustomName:'"+name+"',Items:["+",".join(tags)+"]}"
        text=replace_actor(text,pos,'chest',literal,True)
        actors.append({'position':pos,'type':'Chest','name':name,'items':items})
    for pos,entity in SPAWNERS.items():
        literal="minecraft:mob_spawner{EntityIdentifier:'"+entity+"',SpawnCount:1s,MinSpawnDelay:300s,MaxSpawnDelay:600s,MaxNearbyEntities:3s,RequiredPlayerRange:12s,SpawnRange:3s,Delay:100s}"
        text=replace_actor(text,pos,'mob_spawner',literal)
        actors.append({'position':pos,'type':'MobSpawner','entity':entity})
    text=replace_actor(text,TRIAL,'trial_spawner',TRIAL_LITERAL)
    text=replace_actor(text,VAULT,'vault',VAULT_LITERAL,True)
    actors.extend([{'position':TRIAL,'type':'TrialSpawner','entity':'minecraft:breeze'},{'position':VAULT,'type':'Vault','key':'minecraft:trial_key'}])
    script.write_text(text)
    feature=output/'features/fantasy/glasshouses.yml';old=feature.read_text();cap=319-bounds[4]
    assert old.count('max: 280')==1 and cap<265
    feature.write_text(old.replace('max: 280',f'max: {cap}',1));r['max_origin_y']=cap
    r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest();r['terrain_clearance']=clear;r['loot_and_guardian_intents']=actors;r['named_relics']=len(RELICS)
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}'+('[persistent=true]' if m in leaves else '')+'\n')
    PALETTE.update({VERDIGRIS:(66,149,136),ROSE:(210,94,163),AMBER:(221,142,60),JADE:(129,178,81),BRONZE:(194,124,73),'chest':(179,127,81),'trial_spawner':(185,112,61),'vault':(185,113,58),'mob_spawner':(46,66,79)})
    render(v,proof/(ROOT+'.png'),max_pixels=1500);render(v,proof/(ROOT+'-opposite.png'),angle=2,max_pixels=1500)
    cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,proof/(ROOT+'-cutaway.png'),max_pixels=1500)
    for lower,upper,name in ((-16,-1,'crypt'),(0,19,'garden'),(23,54,'waist'),(72,116,'observatory')):
        deck=copy.deepcopy(v);deck.a[:lower-deck.low,:,:]=0;deck.a[upper-deck.low:,:,:]=0
        render(deck,proof/(ROOT+'-'+name+'.png'),angle=1,max_pixels=1200)
    (proof/'relics.tsv').write_text(''.join('\t'.join(x)+'\n' for x in metadata))
    (proof/'actors.tsv').write_text(''.join('\t'.join(map(str,a['position']))+'\t'+a['type']+'\t'+(a['name']+'\t'+','.join(f'{slot}:minecraft:{item}:{qty}' for slot,item,qty in a['items']) if a['type']=='Chest' else a.get('entity',a.get('key'))+'\t-')+'\n' for a in actors))
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    (proof/'goals.tsv').write_text(''.join('\t'.join(map(str,(ROOT,*g)))+'\n' for g in r['goals']))
    digest,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==['features/fantasy/glasshouses.yml','structures/fantasy/'+ROOT+'.tesf']
    profile_doc=Path(__file__).with_name('source_profiles.v1.json')
    profile_data=json.loads(profile_doc.read_text(encoding='utf-8'))
    profile_entry=next(p for p in profile_data['profiles'] if p['profileId']=='hourglass_gardens')
    result={'scope':'separate Chronovault hourglass and four gardens, seven relics and native trial/vault; no final artistic acceptance','base_tree_sha256':BASE,'candidate_tree_sha256':digest,'candidate_files':count,'delta':delta,'authoring_source_profile':{'profileId':profile_entry['profileId'],'sourcePath':profile_entry['sourcePath'],'gitBlobSha1':profile_entry['gitBlobSha1'],'manifestSha256':hashlib.sha256(profile_doc.read_bytes()).hexdigest()},'structures':{ROOT:r}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print('CHRONOVAULT_DRAFT',digest,count,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(actors),'actors')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
