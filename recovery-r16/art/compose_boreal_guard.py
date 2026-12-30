#!/usr/bin/env python3
"""Dry exact bearing and protected-volume guard for Boreal Crown.
Fully preflight before writing; no unsupported snow layers or powder snow.
"""
import argparse,copy,json,hashlib,shutil
from pathlib import Path
from architecture import Voxels,cuboids
from compose import full_bounds
from compose_dawnwater_strict_guard import coords,GEO,REGIONAL_GEO
from flagship_boreal_crown import boreal_crown,ROOT
from terrain_clearance import clear_supported_paths
from biomes.biome_art_recipe import tree
BASE='3f22f8141828b12ac0e6113ab339de15d2e6280c63bd213c1dd52509999eff3d'
DELUXE='5480b9dc652db60b3d1d09fc3d3faef2a016ffa6d783d5036e13201845cb5036'
COLD_GEO=('packed_ice','blue_ice','snow_block')
MASONRY='polished_deepslate'
def compose(source,proof,output,guardProof,*,deluxe=False):
    assert not output.exists() and not guardProof.exists()
    manifest=json.loads((proof/'manifest.json').read_text())
    base=DELUXE if deluxe else BASE
    authored_profile=manifest.get('authoring_source_profile')
    if authored_profile is not None:
        assert not deluxe,'deluxe variant requires independent pinned provenance'
        from validate_source_profiles import validate,git_blob_sha1
        errors=validate();assert not errors,errors
        profile_file=Path(__file__).with_name('source_profiles.v1.json')
        actual=next(p for p in json.loads(profile_file.read_text())['profiles'] if p['profileId']=='boreal_crown')
        assert authored_profile['profileId']=='boreal_crown' and authored_profile['sourcePath']==actual['sourcePath']
        assert authored_profile['manifestSha256']==hashlib.sha256(profile_file.read_bytes()).hexdigest()
        assert authored_profile['gitBlobSha1']==actual['gitBlobSha1']==git_blob_sha1(Path(__file__).with_name('flagship_boreal_crown.py').read_bytes())
        base=manifest['candidate_tree_sha256']
    assert tree(source)==(base,1591) and manifest['candidate_tree_sha256']==base
    if deluxe:
        from flagship_boreal_deluxe import boreal_deluxe
        v=boreal_deluxe()
    else:v=boreal_crown()
    assert clear_supported_paths(v)['applied']
    cells={(x,y,z):m for x,y,z,m in v.entries()}
    r=manifest['structures'][ROOT];assert len(cells)==r['explicit_cells']
    if authored_profile is None:assert len(cells)==(296000 if deluxe else 241722)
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
    geo=GEO+REGIONAL_GEO+COLD_GEO
    lines=['// Boreal Crown dry-only exact footprint. Snow layers and powder snow are not bearing media.']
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
        lines.append(loop+f'for(num d=1;d<=12;d=d+1){{if(getBlock({x},{y}-d,{z})!="minecraft:air")break;block({x},{y}-d,{z},"minecraft:{MASONRY}",true);}}'+end)
    shutil.copytree(source,output);guardProof.mkdir();s=output/'structures/fantasy'/f'{ROOT}.tesf'
    old=s.read_bytes();assert hashlib.sha256(old).hexdigest()==r['script_sha256']
    s.write_bytes(('\n'.join(lines)+'\n').encode()+old)
    (guardProof/'bottoms.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for x,y,z in sorted((x,y,z) for (x,z),y in bottoms.items())))
    digest,n=tree(output)
    result={'base':base,'candidate':digest,'candidate_files':n,'root':ROOT,'authored_cells':len(cells),'base_columns':len(bottoms),'max_support_depth':12,'max_added_support':12*len(bottoms),'upper_read_cells':sum(y>=5 for x,y,z in cells),'lower_read_cells':sum(y<5 for x,y,z in cells),'bounds':full_bounds(v),'script_sha256':hashlib.sha256(s.read_bytes()).hexdigest()}
    (guardProof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','proof','output','guardProof'):p.add_argument(n,type=Path)
    p.add_argument('--deluxe',action='store_true');a=p.parse_args();compose(a.source,a.proof,a.output,a.guardProof,deluxe=a.deluxe)
