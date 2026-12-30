#!/usr/bin/env python3
"""Separate strict below-foot bearing guard for the suspended forge.
No writes before every bounded terrain check passes. Does not authorize a new
production root or claim natural frequency. Actual TerraScript getBlock reads.
"""
import argparse,hashlib,json,shutil,copy
from pathlib import Path
from biomes.biome_art_recipe import tree
from architecture import Voxels,cuboids
from flagship_worldheart_suspended import suspended_worldheart
from terrain_clearance import clear_supported_paths
BASE='e099a7c292e7e85d073537e40080e92079a82016ea5e060b34e0dd2d262c2461'
ROOT='fantasy_basalt_furnace'
SOURCE_SHA='6cbd39e8030d082fbcd1adad92f16e6e3a3fbcad71b33e8a95bb62a2a985f902'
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
    expected_cells=None;expected_foot=977
    if authoring_proof is not None:
        from validate_source_profiles import validate,git_blob_sha1
        errors=validate();assert not errors,errors
        manifest=json.loads((authoring_proof/'manifest.json').read_text())
        profile=manifest['authoring_source_profile'];profile_file=Path(__file__).with_name('source_profiles.v1.json')
        actual=next(p for p in json.loads(profile_file.read_text())['profiles'] if p['profileId']=='worldheart_suspended')
        assert profile['profileId']=='worldheart_suspended' and profile['sourcePath']==actual['sourcePath']
        assert profile['stagingRoot']==ROOT and profile['intendedRegisteredRoot']==actual['featureRootId']=='fantasy_worldheart_suspended_forge'
        assert profile['manifestSha256']==hashlib.sha256(profile_file.read_bytes()).hexdigest()
        assert profile['gitBlobSha1']==actual['gitBlobSha1']==git_blob_sha1(Path(__file__).with_name('flagship_worldheart_suspended.py').read_bytes())
        assert manifest['candidate_files']==1591
        base=manifest['candidate_tree_sha256'];source_sha=manifest['structures'][ROOT]['script_sha256']
        expected_cells=manifest['structures'][ROOT]['explicit_cells'];expected_foot=991
    if tree(source)!=(base,1591):raise ValueError('exact refined source required')
    if output.exists() or proof.exists():raise ValueError('fresh output required')
    v=suspended_worldheart();assert clear_supported_paths(v)['applied']
    cells={(x,y,z):m for x,y,z,m in v.entries()};bottoms={}
    if expected_cells is not None:assert len(cells)==expected_cells
    for (x,y,z),m in cells.items():
        if m!='air' and y<=1:bottoms[x,z]=min(bottoms.get((x,z),y),y)
    assert len(bottoms)==expected_foot and not any((x,y-d,z) in cells for (x,z),y in bottoms.items() for d in range(1,9))
    foot=Voxels(radius=v.radius,low=v.low,high=v.high)
    for (x,z),y in bottoms.items():foot.set(x,y,z,'stone')
    fboxes=cuboids(foot);assert sum((a[3]-a[0]+1)*(a[4]-a[1]+1)*(a[5]-a[2]+1) for a in fboxes)==len(bottoms)
    assert all(a[1]==a[4] for a in fboxes)
    upper=copy.deepcopy(v);upper.a[:5-v.low,:,:]=0;upper.a[upper.a!=0]=2
    lower=copy.deepcopy(v);lower.a[5-v.low:,:,:]=0;lower.a[lower.a!=0]=2
    uboxes=cuboids(upper);lboxes=cuboids(lower)
    geology=GEO+REGIONAL_GEO if regional_geology else GEO
    lines=['// Strict bearing diagnostic, check below every replaced footing before any writes.']
    for i,box in enumerate(fboxes):
        loops,(x,y,z),close=coords(box)
        logic=f'str support=getBlock({x},{y}-1,{z});if(support=="minecraft:air"){{for(num d=2;d<=9;d=d+1){{support=getBlock({x},{y}-d,{z});if(support!="minecraft:air")break;}}}}bool footOk=false;'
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
        lines.append(loops+f'for(num d=1;d<=8;d=d+1){{if(getBlock({x},{y}-d,{z})!="minecraft:air")break;block({x},{y}-d,{z},"minecraft:stone_bricks",true);}}'+close)
    shutil.copytree(source,output);proof.mkdir();p=output/'structures/fantasy'/f'{ROOT}.tesf';original=p.read_bytes();assert hashlib.sha256(original).hexdigest()==source_sha
    p.write_bytes(('\n'.join(lines)+'\n').encode()+original)
    rows=sorted((x,y,z) for (x,z),y in bottoms.items());(proof/'bottoms.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for x,y,z in rows))
    candidate,count=tree(output)
    report={'scope':'separate suspended forge strict below-foot dry foundation/overlap guard, no production activation','base':base,'candidate':candidate,'files':count,'authored_cells':len(cells),'base_columns':len(bottoms),'foot_rectangles':len(fboxes),'upper_read_cells':sum(y>=5 for x,y,z in cells),'lower_read_cells':sum(y<5 for x,y,z in cells),'upper_cuboids':len(uboxes),'lower_cuboids':len(lboxes),'max_added_support':8*len(bottoms),'script_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    (proof/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(n,type=Path) for n in ('source','output','proof')];p.add_argument('--regional-geology',action='store_true');p.add_argument('--authoring-proof',type=Path);a=p.parse_args();compose(a.source,a.output,a.proof,a.regional_geology,a.authoring_proof)
