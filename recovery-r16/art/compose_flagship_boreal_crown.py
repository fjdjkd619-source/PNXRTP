#!/usr/bin/env python3
"""Separate Boreal Crown authored architecture + native trial/vault content."""
import argparse,copy,gzip,hashlib,json,shutil
from pathlib import Path
from architecture import write_script,metrics
from compose import full_bounds
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
from flagship_boreal_crown import boreal_crown,CHESTS,SPAWNER,TRIAL,VAULT,ROOT,FROST,DEEP,WHITE,SILVER
from compose_stormglass_trial_variant import rotate_facing,TRIAL_LITERAL,VAULT_LITERAL
from validate_source_profiles import validate as validate_source_profiles
from biomes.biome_art_recipe import tree
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
RELICS={
 'The Exiled Frostwright':('Glacierbrand Pick','Its edge sings beneath the frozen heart.',((15,5),(17,3))),
 'Winter Kings Secret':('Crown of the Last Aurora','The crown was never worn again.',((0,4),(17,3))),
 'Keeper of the Frozen Gardens':('Winter Garden Codex','A forgotten spellbook of the ice gardens.',((17,3),)),
 'The White Sentinel':('Northern Oath','The ancient white sentinel stood until dawn.',((9,4),(17,3))),
 'Aurora Chamber':('Lens of the Violet Sky','A lens to read the northern lights.',()),
 'The Heart of the Winter Crown':('Aurora String','A bow bound with the light of winter.',((19,4),(17,2))),
}
def replace_actor(text,pos,ident,literal,rotate=False):
    x,y,z=pos;base=f'block({x},{y},{z},"minecraft:{ident}",true);'
    assert text.count(base)==1,(pos,ident)
    line=f'block({x},{y},{z},"{literal}",true);'
    return text.replace(base,rotate_facing(line) if rotate else line)
def compose(source,output,proof,*,deluxe=False):
    profile_errors=validate_source_profiles()
    assert not profile_errors, f"source profile validation failed: {profile_errors}"
    assert tree(source)==(BASE,1591) and not output.exists() and not proof.exists()
    shutil.copytree(source,output);proof.mkdir()
    if deluxe:
        from flagship_boreal_deluxe import boreal_deluxe,CHESTS as chests,SPAWNER as spawner,TRIAL as trial,VAULT as vault
        v=boreal_deluxe()
    else:
        v=boreal_crown();chests,spawner,trial,vault=CHESTS,SPAWNER,TRIAL,VAULT
    clear=clear_supported_paths(v);assert clear['applied'],clear
    r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds
    r['routes']=route_audit(v);assert all(g['reachable'] for g in r['routes']['goals'])
    script=output/'structures/fantasy'/f'{ROOT}.tesf';r['cuboids']=write_script(v,script)
    text=script.read_text();actors=[];metadata=[]
    for pos,(name,items) in chests.items():
        tags=[]
        for slot,item,count in items:
            extra=''
            if slot==4:
                title,lore,ench=RELICS[name]
                # Always verify ItemHelper/actual enchantments; ordinary named items use no ench tag.
                tag=(',ench:['+','.join(f'{{id:{e}s,lvl:{l}s}}' for e,l in ench)+']') if ench else ''
                extra=f",tag:{{display:{{Name:'{title}',Lore:['{lore}']}}{tag}}}"
                metadata.append((name,str(slot),title,lore,','.join(f'{e}:{l}' for e,l in ench) or '-'))
            tags.append(f"{{Slot:{slot}b,Name:'minecraft:{item}',Count:{count}b,Damage:0s,WasPickedUp:0b{extra}}}")
        literal="minecraft:chest[facing=north,type=single,waterlogged=false]{CustomName:'"+name+"',Items:["+",".join(tags)+"]}"
        text=replace_actor(text,pos,'chest',literal,True)
        actors.append({'position':pos,'type':'Chest','name':name,'items':items})
    text=replace_actor(text,spawner,'mob_spawner',"minecraft:mob_spawner{EntityIdentifier:'minecraft:skeleton',SpawnCount:1s,MinSpawnDelay:300s,MaxSpawnDelay:600s,MaxNearbyEntities:3s,RequiredPlayerRange:12s,SpawnRange:3s,Delay:100s}")
    text=replace_actor(text,trial,'trial_spawner',TRIAL_LITERAL.replace("minecraft:breeze","minecraft:stray"))
    text=replace_actor(text,vault,'vault',VAULT_LITERAL,True)
    actors.extend([{'position':spawner,'type':'MobSpawner','entity':'minecraft:skeleton'},{'position':trial,'type':'TrialSpawner','entity':'minecraft:stray'},{'position':vault,'type':'Vault','key':'minecraft:trial_key'}])
    script.write_text(text)
    feature=output/'features/fantasy/snow_labyrinths.yml'
    old=feature.read_text();cap=319-bounds[4]
    # Preserve the route and distribution; height cap prevents out-of-world generation.
    assert old.count('max: $meta.yml:top-y')==1
    feature.write_text(old.replace('max: $meta.yml:top-y',f'max: {cap}',1))
    r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest();r['terrain_clearance']=clear;r['loot_and_guardian_intents']=actors;r['named_relics']=len(RELICS)
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
    PALETTE.update({FROST:(167,222,243),DEEP:(56,135,205),WHITE:(224,227,234),SILVER:(185,198,213),'chest':(179,127,81),'trial_spawner':(185,112,61),'vault':(185,113,58),'mob_spawner':(46,66,79)})
    render(v,proof/(ROOT+'.png'),max_pixels=1500);render(v,proof/(ROOT+'-opposite.png'),angle=2,max_pixels=1500)
    cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,proof/(ROOT+'-cutaway.png'),max_pixels=1500)
    crypt=copy.deepcopy(v);crypt.a[-6-crypt.low:,:,:]=0
    if deluxe:crypt.a[:-15-crypt.low,:,:]=0
    render(crypt,proof/(ROOT+'-crypt.png'),max_pixels=1500)
    if deluxe:
        deep=copy.deepcopy(v);deep.a[-16-deep.low:,:,:]=0
        render(deep,proof/(ROOT+'-deep-reliquary.png'),max_pixels=1500)
    (proof/'relics.tsv').write_text(''.join('\t'.join(x)+'\n' for x in metadata))
    (proof/'actors.tsv').write_text(''.join('\t'.join(map(str,a['position']))+'\t'+a['type']+'\t'+(a['name']+'\t'+','.join(f'{slot}:minecraft:{item}:{qty}' for slot,item,qty in a['items']) if a['type']=='Chest' else a.get('entity',a.get('key'))+'\t-')+'\n' for a in actors))
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    (proof/'goals.tsv').write_text(''.join('\t'.join(map(str,(ROOT,*g)))+'\n' for g in r['goals']))
    digest,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==['features/fantasy/snow_labyrinths.yml','structures/fantasy/'+ROOT+'.tesf']
    result={'scope':'separate Boreal Crown '+('deluxe two-level ' if deluxe else '')+'labyrinth, giant heart and native trial/vault; no final artistic acceptance','base_tree_sha256':BASE,'candidate_tree_sha256':digest,'candidate_files':count,'delta':delta,'structures':{ROOT:r}}
    if not deluxe:
        profile_doc=Path(__file__).with_name('source_profiles.v1.json')
        profile_entry=next(p for p in json.loads(profile_doc.read_text(encoding='utf-8'))['profiles'] if p['profileId']=='boreal_crown')
        result['authoring_source_profile']={'profileId':profile_entry['profileId'],'sourcePath':profile_entry['sourcePath'],'gitBlobSha1':profile_entry['gitBlobSha1'],'manifestSha256':hashlib.sha256(profile_doc.read_bytes()).hexdigest()}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print('BOREAL_CROWN_DRAFT',digest,count,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(actors),'actors')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    p.add_argument('--deluxe',action='store_true');a=p.parse_args();compose(a.source,a.output,a.proof,deluxe=a.deluxe)
