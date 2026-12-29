#!/usr/bin/env python3
"""Separate dry bearing and protected-volume guard for Stormglass.
No writes until entire terrain and exact support preflight passes.
"""
import argparse,copy,json,hashlib,shutil
from pathlib import Path
from architecture import Voxels,cuboids
from compose import full_bounds
from compose_dawnwater_strict_guard import coords,GEO,REGIONAL_GEO
from flagship_stormglass_observatory import observatory,ROOT
from terrain_clearance import clear_supported_paths
from biomes.biome_art_recipe import tree

def compose(source,proof,output,guardProof):
    assert not output.exists() and not guardProof.exists()
    manifest=json.loads((proof/'manifest.json').read_text())
    assert tree(source)==(manifest['candidate_tree_sha256'],1591)
    v=observatory();assert clear_supported_paths(v)['applied']
    cells={(x,y,z):m for x,y,z,m in v.entries()}
    r=manifest['structures'][ROOT]
    assert len(cells)==r['explicit_cells']
    # Each underground or ground-level authored solid column must be
    # supported by native stable ground within 12 cells, with no arbitrary
    # suspended base extensions. Overhanging upper branches are self-supported.
    bottoms={}
    for (x,y,z),m in cells.items():
        if m!='air' and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
    assert bottoms and not any((x,y-d,z) in cells for (x,z),y in bottoms.items() for d in range(1,13))
    foot=Voxels(radius=v.radius,low=v.low,high=v.high)
    for (x,z),y in bottoms.items():foot.set(x,y,z,'stone')
    fboxes=cuboids(foot);assert all(b[1]==b[4] for b in fboxes)
    upper=copy.deepcopy(v);upper.a[:5-v.low,:,:]=0;upper.a[upper.a!=0]=2
    lower=copy.deepcopy(v);lower.a[5-v.low:,:,:]=0;lower.a[lower.a!=0]=2
    uboxes=cuboids(upper);lboxes=cuboids(lower)
    geo=GEO+REGIONAL_GEO+("obsidian","crying_obsidian","polished_blackstone")
    lines=['// Stormglass dry-only exact footprint foundation. Complete read-only preflight before writes.']
    for i,b in enumerate(fboxes):
        loop,(x,y,z),end=coords(b);n=f'bearing{i}';ok=f'ground{i}'
        s=f'str {n}=getBlock({x},{y}-1,{z});if({n}=="minecraft:air"){{for(num d=2;d<=13;d=d+1){{{n}=getBlock({x},{y}-d,{z});if({n}!="minecraft:air")break;}}}}bool {ok}=false;'
        s+=''.join(f'if({n}=="minecraft:{m}"){ok}=true;' for m in geo)+f'if(!{ok})fail;'
        lines.append(loop+s+end)
    for b in uboxes:
        loop,p,end=coords(b);lines.append(loop+'if(getBlock('+','.join(p)+')!="minecraft:air")fail;'+end)
    for i,b in enumerate(lboxes):
        loop,p,end=coords(b);n=f'lo{i}';ok=f'dry{i}'
        lines.append(loop+f'str {n}=getBlock('+','.join(p)+f');bool {ok}=false;'+''.join(f'if({n}=="minecraft:{m}"){ok}=true;' for m in ('air',)+geo)+f'if(!{ok})fail;'+end)
    for b in fboxes:
        loop,(x,y,z),end=coords(b)
        lines.append(loop+f'for(num d=1;d<=12;d=d+1){{if(getBlock({x},{y}-d,{z})!="minecraft:air")break;block({x},{y}-d,{z},"minecraft:polished_blackstone_bricks",true);}}'+end)
    shutil.copytree(source,output);guardProof.mkdir();s=output/'structures/fantasy'/f'{ROOT}.tesf'
    old=s.read_bytes();assert hashlib.sha256(old).hexdigest()==r['script_sha256']
    s.write_bytes(('\n'.join(lines)+'\n').encode()+old)
    (guardProof/'bottoms.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for x,y,z in sorted((x,y,z) for (x,z),y in bottoms.items())))
    digest,n=tree(output)
    result={'base':manifest['candidate_tree_sha256'],'candidate':digest,'candidate_files':n,'root':ROOT,'authored_cells':len(cells),'base_columns':len(bottoms),'max_support_depth':12,'max_added_support':12*len(bottoms),'upper_read_cells':sum(y>=5 for x,y,z in cells),'lower_read_cells':sum(y<5 for x,y,z in cells),'bounds':full_bounds(v),'script_sha256':hashlib.sha256(s.read_bytes()).hexdigest()}
    (guardProof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','proof','output','guardProof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.proof,a.output,a.guardProof)
