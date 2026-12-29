#!/usr/bin/env python3
"""Separate gameplay trial variant of the exact Stormglass draft.
Preserves every other authored block, all six chest payloads and one skeleton.
Adds actual native Breeze trial spawner and key-operated vault, not a boss claim.
"""
import argparse,gzip,hashlib,json,re,shutil
from pathlib import Path
from architecture import write_script,metrics,AIR
from compose import full_bounds
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit
from flagship_stormglass_observatory import observatory,ROOT,CHESTS
from biomes.biome_art_recipe import tree
BASE='2d28aff2f1ab8746f1753ea4b4f5ccbdb210954d160a7a0e944a4a5a69bfce66'
TRIAL=(16,-8,-16)
VAULT=(22,-8,-18)
OLD=(20,-8,-10)
TRIAL_LITERAL="minecraft:trial_spawner{spawn_data:{TypeId:'minecraft:breeze',Weight:1},required_player_range:10,normal_config:{spawn_range:4,ticks_between_spawn:60,target_cooldown_length:36000,total_mobs:6f,total_mobs_added_per_player:2f,simultaneous_mobs:2f,simultaneous_mobs_added_per_player:1f}}"
VAULT_LITERAL="minecraft:vault[facing=north]{config:{loot_table:'loot_tables/chests/trial_chambers/reward.json',activation_range:4f,deactivation_range:4.5f,key_item:{Name:'minecraft:trial_key',Count:1b,Damage:0s}}}"
def rotate_facing(line):
    """TerraScript block() rotates coordinates only. Explicitly rotate the
    native front for every orientation, without changing its inline NBT."""
    assert "facing=north" in line
    return "\n".join(f"if(rotationDegrees()=={deg}){{"+line.replace("facing=north","facing="+face)+"}" for deg,face in ((0,"north"),(90,"west"),(180,"south"),(270,"east")))
def compose(source,output,proof):
    assert tree(source)==(BASE,1591) and not output.exists() and not proof.exists()
    shutil.copytree(source,output);proof.mkdir()
    v=observatory();assert clear_supported_paths(v)['applied']
    assert v.names[v.at(*OLD)]=='mob_spawner'
    assert all(v.names[v.at(*p)]=='air' and v.at(p[0],p[1]-1,p[2])>1 for p in (TRIAL,VAULT))
    v.set(*OLD,AIR);v.set(*TRIAL,'trial_spawner');v.set(*VAULT,'vault')
    r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds
    assert r['explicit_cells']==248830
    r['routes']=route_audit(v);assert all(g['reachable'] for g in r['routes']['goals'])
    src=source/'structures/fantasy'/f'{ROOT}.tesf';dst=output/'structures/fantasy'/f'{ROOT}.tesf'
    old=src.read_text();r['cuboids']=write_script(v,dst);text=dst.read_text()
    text=text.replace('"minecraft:flowering_azalea_leaves"','"minecraft:flowering_azalea_leaves[persistent=true]"')
    native=[]
    for p,m in [(p,'chest') for p in CHESTS]+[((-21,-8,9),'mob_spawner')]:
        coords=','.join(map(str,p));base=f'block({coords},"minecraft:{m}",true);'
        found=re.findall(r'^block\('+re.escape(coords)+r',"minecraft:'+m+r'[^"\n]*",true\);$',old,re.M)
        assert len(found)==1 and text.count(base)==1
        text=text.replace(base,rotate_facing(found[0]) if m=="chest" else found[0]);native.append(found[0])
    for p,m,literal in [(TRIAL,'trial_spawner',TRIAL_LITERAL),(VAULT,'vault',VAULT_LITERAL)]:
        coords=','.join(map(str,p));base=f'block({coords},"minecraft:{m}",true);';assert text.count(base)==1
        line=f'block({coords},"{literal}",true);'
        text=text.replace(base,rotate_facing(line) if m=="vault" else line)
    dst.write_text(text);r['script_sha256']=hashlib.sha256(dst.read_bytes()).hexdigest();r['explicit_rotated_facing']=7
    r['persistent_leaf_cells']=sum(m=='flowering_azalea_leaves' for x,y,z,m in v.entries())
    (proof/(ROOT+'-persistent-leaf-count.txt')).write_text(str(r['persistent_leaf_cells'])+'\n')
    with gzip.open(proof/f'{ROOT}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
        for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}'+('[persistent=true]' if m=='flowering_azalea_leaves' else '')+'\n')
    (proof/'profiles.tsv').write_text(ROOT+'\t'+'\t'.join(map(str,bounds))+'\t'+str(r['explicit_cells'])+'\n')
    (proof/'goals.tsv').write_text(''.join('\t'.join(map(str,(ROOT,*g)))+'\n' for g in r['goals']))
    digest,n=tree(output);assert n==1591
    result={'base':BASE,'candidate_tree_sha256':digest,'candidate_files':n,'scope':'separate actual Breeze trial/vault content draft; unchanged six chest SNBT and one skeleton, 3 exact changed block positions plus corrected horizontal chest/vault facings','changed_cells':[OLD,TRIAL,VAULT],'structures':{ROOT:r}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result['candidate_tree_sha256'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
