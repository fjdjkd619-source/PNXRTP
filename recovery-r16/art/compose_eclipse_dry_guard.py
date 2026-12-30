#!/usr/bin/env python3
"""Separate conservative general dry-footprint guard for Eclipse Necropolis.
No writes before every bounded terrain check passes. Does not authorize a new
production root or claim natural frequency. Actual TerraScript getBlock reads.
"""
import argparse,hashlib,json,shutil,copy
from pathlib import Path
from biomes.biome_art_recipe import tree
from architecture import Voxels,cuboids
from flagship_eclipse_necropolis import eclipse_necropolis
from terrain_clearance import clear_supported_paths
BASE='43f3fca21591ae8ca8240c2979f7ff25f200cdc6036240e860378b1434c0e0bc'
ROOT='fantasy_sky_burial'
SOURCE_SHA='398584c95290dc4aa08d16f3f8ef983b9c2bc8efa291d042216d695cfeafca16'
GEO=('stone','deepslate','dirt','coarse_dirt','grass_block','dirt_with_roots','moss_block','andesite','diorite','granite','tuff','calcite','clay','sandstone','red_sandstone','terracotta','mud','packed_mud','podzol','mycelium','cobblestone','blackstone','basalt','smooth_basalt','pale_moss_block')
REGIONAL_GEO=('smooth_sandstone','white_terracotta','light_gray_terracotta','yellow_concrete','yellow_terracotta','orange_terracotta')
FLUID=('water','flowing_water','lava','flowing_lava')

def coords(box):
    x0,y0,z0,x1,y1,z1,_=box
    loops=[];pos=[]
    for axis,lo,hi in zip('xyz',(x0,y0,z0),(x1,y1,z1)):
        if lo==hi:pos.append(str(lo))
        else:pos.append(axis);loops.append(f'for(num {axis}={lo};{axis}<={hi};{axis}={axis}+1){{')
    return ''.join(loops),pos,'}'*len(loops)

def compose(source,output,proof,regional_geology=False,authoring_proof=None):
    base,source_sha=BASE,SOURCE_SHA
    expected_cells=None
    if authoring_proof is not None:
        from validate_source_profiles import validate,git_blob_sha1
        errors=validate();assert not errors,errors
        manifest=json.loads((authoring_proof/'manifest.json').read_text())
        profile=manifest['authoring_source_profile'];profile_file=Path(__file__).with_name('source_profiles.v1.json')
        actual_profile=next(p for p in json.loads(profile_file.read_text())['profiles'] if p['profileId']=='eclipse_necropolis')
        assert profile['profileId']=='eclipse_necropolis' and profile['sourcePath']==actual_profile['sourcePath']
        assert profile['manifestSha256']==hashlib.sha256(profile_file.read_bytes()).hexdigest()
        assert profile['gitBlobSha1']==actual_profile['gitBlobSha1']==git_blob_sha1(Path(__file__).with_name('flagship_eclipse_necropolis.py').read_bytes())
        assert manifest['candidate_files']==1591
        base=manifest['candidate_tree_sha256'];source_sha=manifest['structures'][ROOT]['script_sha256']
        expected_cells=manifest['structures'][ROOT]['explicit_cells']
    if tree(source)!=(base,1591):raise ValueError('exact refined source required')
    if output.exists() or proof.exists():raise ValueError('fresh output required')
    v=eclipse_necropolis();assert clear_supported_paths(v)['applied']
    cells={(x,y,z):m for x,y,z,m in v.entries()};bottoms={}
    if expected_cells is not None:assert len(cells)==expected_cells
    for (x,y,z),m in cells.items():
        if m!='air' and y<=1:bottoms[x,z]=min(bottoms.get((x,z),y),y)
    assert len(bottoms)==1039 and not any((x,y-d,z) in cells for (x,z),y in bottoms.items() for d in range(1,9))
    foot=Voxels(radius=v.radius,low=v.low,high=v.high)
    for (x,z),y in bottoms.items():foot.set(x,y,z,'stone')
    fboxes=cuboids(foot);assert sum((a[3]-a[0]+1)*(a[4]-a[1]+1)*(a[5]-a[2]+1) for a in fboxes)==len(bottoms)
    assert all(a[1]==a[4] for a in fboxes)
    upper=copy.deepcopy(v);upper.a[:5-v.low,:,:]=0;upper.a[upper.a!=0]=2
    lower=copy.deepcopy(v);lower.a[5-v.low:,:,:]=0;lower.a[lower.a!=0]=2
    uboxes=cuboids(upper);lboxes=cuboids(lower)
    geology=GEO+REGIONAL_GEO if regional_geology else GEO
    lines=['// Separate dry site diagnostic, no block writes until every check succeeds.']
    for i,box in enumerate(fboxes):
        loops,(x,y,z),close=coords(box)
        logic=f'str support=getBlock({x},{y},{z});if(support=="minecraft:air"){{for(num d=1;d<=9;d=d+1){{support=getBlock({x},{y}-d,{z});if(support!="minecraft:air")break;}}}}bool footOk=false;'
        logic+=''.join(f'if(support=="minecraft:{m}")footOk=true;' for m in geology)+'if(!footOk)fail;'
        lines.append(loops+logic.replace('support',f'support{i}').replace('footOk',f'footOk{i}')+close)
    for box in uboxes:
        loops,p,close=coords(box);lines.append(loops+f'if(getBlock({",".join(p)})!="minecraft:air")fail;'+close)
    for i,box in enumerate(lboxes):
        loops,p,close=coords(box);lines.append(loops+f'str base{i}=getBlock({",".join(p)});'+''.join(f'if(base{i}=="minecraft:{m}")fail;' for m in FLUID)+close)
    # After the complete read-only preflight, only dry air may be filled below
    # the exact existing footprint. No existing authored block can be overwritten.
    for box in fboxes:
        loops,(x,y,z),close=coords(box)
        lines.append(loops+f'if(getBlock({x},{y},{z})=="minecraft:air"){{for(num d=1;d<=8;d=d+1){{if(getBlock({x},{y}-d,{z})!="minecraft:air")break;block({x},{y}-d,{z},"minecraft:stone_bricks",true);}}}}'+close)
    shutil.copytree(source,output);proof.mkdir();p=output/'structures/fantasy'/f'{ROOT}.tesf';original=p.read_bytes();assert hashlib.sha256(original).hexdigest()==source_sha
    p.write_bytes(('\n'.join(lines)+'\n').encode()+original)
    rows=sorted((x,y,z) for (x,z),y in bottoms.items());(proof/'bottoms.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for x,y,z in rows))
    candidate,count=tree(output)
    report={'scope':'separate bounded Eclipse dry foundation/overlap guard, no production activation','base':base,'candidate':candidate,'files':count,'authored_cells':len(cells),'base_columns':len(bottoms),'foot_rectangles':len(fboxes),'upper_read_cells':sum(y>=5 for x,y,z in cells),'lower_read_cells':sum(y<5 for x,y,z in cells),'upper_cuboids':len(uboxes),'lower_cuboids':len(lboxes),'max_added_support':8*len(bottoms),'script_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    (proof/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(n,type=Path) for n in ('source','output','proof')];p.add_argument('--regional-geology',action='store_true');p.add_argument('--authoring-proof',type=Path);a=p.parse_args();compose(a.source,a.output,a.proof,a.regional_geology,a.authoring_proof)
