#!/usr/bin/env python3
"""Separate exact Study11 Dragon's Last Oath candidate, native relics and trial vault."""
import argparse,copy,gzip,hashlib,json,shutil
from pathlib import Path
from architecture import write_script,metrics
from compose import full_bounds
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
from flagship_dragon_oath import dragon_oath,CHESTS,SPAWNERS,TRIAL,VAULT,ROOT,ONYX,BRONZE,BONE,EMBER,RUBY,GARNET
from compose_flagship_boreal_crown import replace_actor
from compose_stormglass_trial_variant import TRIAL_LITERAL,VAULT_LITERAL
from biomes.biome_art_recipe import tree
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
RELICS={
 'Oathkeeper Archive':('Codex of the Last Oath','The names of the lost dragon knights.',((17,3),)),
 'The Buried Wyrm':('Wyrmfang','The blade that sealed the old covenant.',((9,4),(17,3))),
 'The Hidden Scale':('The Obsidian Scale','Armor beneath the wings of the dead.',((0,4),(17,3))),
 'Keeper of the Last Egg':('Eggkeeper Pick','The egg chamber was never opened.',((15,5),(17,3))),
 'The Ash Pilgrim':('Sable Wind','A bow carried across the burning dunes.',((19,4),(17,2))),
 'The High Spine':('Eye of the Ancient Wyrm','The lens once watched the southern wastes.',()),
 'The Dragon Oath':('Crown of the Last Dragon','The last oath was carved into the jaw.',((0,4),(17,3))),
}
def compose(source,output,proof):
    assert tree(source)==(BASE,1591) and not output.exists() and not proof.exists()
    shutil.copytree(source,output);proof.mkdir()
    v=dragon_oath();clear=clear_supported_paths(v);assert clear['applied'],clear
    r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds
    r['routes']=route_audit(v);assert all(g['reachable'] for g in r['routes']['goals'])
    script=output/'structures/fantasy'/f'{ROOT}.tesf';r['cuboids']=write_script(v,script)
    text=script.read_text();actors=[];metadata=[]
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
    feature=output/'features/fantasy/dragon_roosts.yml';old=feature.read_text();cap=319-bounds[4]
    assert old.count('max: 265')==1 and cap<265
    feature.write_text(old.replace('max: 265',f'max: {cap}',1));r['max_origin_y']=cap
    r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest();r['terrain_clearance']=clear;r['loot_and_guardian_intents']=actors;r['named_relics']=len(RELICS)
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
    PALETTE.update({ONYX:(46,41,52),BRONZE:(187,111,63),BONE:(218,210,182),EMBER:(255,136,35),RUBY:(177,49,32),GARNET:(90,28,40),'chest':(179,127,81),'trial_spawner':(185,112,61),'vault':(185,113,58),'mob_spawner':(46,66,79)})
    render(v,proof/(ROOT+'.png'),max_pixels=1500);render(v,proof/(ROOT+'-opposite.png'),angle=2,max_pixels=1500)
    cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,proof/(ROOT+'-cutaway.png'),max_pixels=1500)
    for lower,upper,name in ((-26,-13,'reliquary'),(-13,-1,'archive'),(23,45,'spine'),(43,60,'jaw')):
        deck=copy.deepcopy(v);deck.a[:lower-deck.low,:,:]=0;deck.a[upper-deck.low:,:,:]=0
        render(deck,proof/(ROOT+'-'+name+'.png'),angle=1,max_pixels=1200)
    (proof/'relics.tsv').write_text(''.join('\t'.join(x)+'\n' for x in metadata))
    (proof/'actors.tsv').write_text(''.join('\t'.join(map(str,a['position']))+'\t'+a['type']+'\t'+(a['name']+'\t'+','.join(f'{slot}:minecraft:{item}:{qty}' for slot,item,qty in a['items']) if a['type']=='Chest' else a.get('entity',a.get('key'))+'\t-')+'\n' for a in actors))
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    (proof/'goals.tsv').write_text(''.join('\t'.join(map(str,(ROOT,*g)))+'\n' for g in r['goals']))
    digest,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==['features/fantasy/dragon_roosts.yml','structures/fantasy/'+ROOT+'.tesf']
    result={'scope':'separate Dragon Oath sculptural mausoleum, seven relics and native trial/vault; no final artistic acceptance','base_tree_sha256':BASE,'candidate_tree_sha256':digest,'candidate_files':count,'delta':delta,'structures':{ROOT:r}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print('DRAGON_OATH_DRAFT',digest,count,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(actors),'actors')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
