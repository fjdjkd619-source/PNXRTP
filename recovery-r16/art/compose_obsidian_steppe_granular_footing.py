#!/usr/bin/env python3
"""Separate strict below-foot bearing guard for the Obsidian Crown fortress.
No writes before every bounded terrain check passes. Does not authorize a new
production root or claim natural frequency. Actual TerraScript getBlock reads.
"""
import argparse,hashlib,json,shutil,copy
from pathlib import Path
from biomes.biome_art_recipe import tree
from architecture import Voxels,cuboids
from flagship_obsidian_crown import obsidian_crown,crag
from terrain_clearance import clear_supported_paths
BASE='d41e72f083eab8a236b540f265a21640abd21fc3faad50b083d8973686df32b7'
ROOT='fantasy_dark_citadel'
SOURCE_SHA='94139d920d94d8b1f8bb5712607e127cc445e97d025c80630fa33f69d8334952'
GEO=('stone','deepslate','dirt','coarse_dirt','grass_block','dirt_with_roots','moss_block','andesite','diorite','granite','tuff','calcite','clay','sandstone','red_sandstone','terracotta','mud','packed_mud','podzol','mycelium','cobblestone','blackstone','basalt','smooth_basalt','pale_moss_block','obsidian','crying_obsidian','polished_blackstone','polished_blackstone_bricks','packed_ice','blue_ice','snow_block','amethyst_block')
REGIONAL_GEO=('smooth_sandstone','white_terracotta','light_gray_terracotta','yellow_concrete','yellow_terracotta','orange_terracotta')
FLUID=('water','flowing_water','lava','flowing_lava')

def coords(box):
    x0,y0,z0,x1,y1,z1,_=box
    loops=[];pos=[]
    for axis,lo,hi in zip('xyz',(x0,y0,z0),(x1,y1,z1)):
        if lo==hi:pos.append(str(lo))
        else:pos.append(axis);loops.append(f'for(num {axis}={lo};{axis}<={hi};{axis}={axis}+1){{')
    return ''.join(loops),pos,'}'*len(loops)

def compose(source,output,proof,regional_geology=False):
    if tree(source)!=(BASE,1591):raise ValueError('exact refined source required')
    if output.exists() or proof.exists():raise ValueError('fresh output required')
    v=obsidian_crown();assert clear_supported_paths(v)['applied']
    cells={(x,y,z):m for x,y,z,m in v.entries()};bottoms={}
    for (x,y,z),m in cells.items():
        if m not in ('air','lava') and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
    assert len(bottoms)==5032 and not any((x,y-d,z) in cells for (x,z),y in bottoms.items() for d in range(1,9))
    # The taper overhang is carried by the connected geological crag. Select
    # actual lowest-plane contacts on each of four tapered masses and the
    # entrance slab; do not require a separate earth column under every ledge.
    regions={};contacts=set()
    for label,cx,cz,base,top,r0,r1,phase in [('central',0,0,-18,22,17,34,.2),('east',70,0,-2,32,12,22,1.9),('west',-70,0,-2,40,11,22,3.8),('north',0,-64,-2,39,13,28,5.1)]:
        raw=Voxels(radius=v.radius,low=v.low,high=v.high);crag(raw,cx,cz,base,top,r0,r1,phase)
        group={(x,z) for x,y,z,m in raw.entries() if y==base and m!='air' and v.at(x,y,z)>1};regions[label]=len(group);contacts.update(group)
    gate={(x,z) for x in range(-5,6) for z in range(85,94) if v.at(x,-2,z)>1};regions['gate']=len(gate);contacts.update(gate)
    assert regions=={'central':1045,'east':541,'west':445,'north':617,'gate':99}
    bottoms={p:bottoms[p] for p in contacts};assert len(bottoms)==2747
    assert not any((x,y-d,z) in cells for (x,z),y in bottoms.items() for d in range(1,17))
    foot=Voxels(radius=v.radius,low=v.low,high=v.high)
    for (x,z),y in bottoms.items():foot.set(x,y,z,'stone')
    fboxes=cuboids(foot);assert sum((a[3]-a[0]+1)*(a[4]-a[1]+1)*(a[5]-a[2]+1) for a in fboxes)==len(bottoms)
    assert all(a[1]==a[4] for a in fboxes)
    upper=copy.deepcopy(v);upper.a[:5-v.low,:,:]=0;upper.a[upper.a!=0]=2
    lower=copy.deepcopy(v);lower.a[5-v.low:,:,:]=0;lower.a[lower.a!=0]=2
    # Recreate the original four authored crag masses before any architecture.
    # Only the exact intersection with authored writes above Y=4 may carve
    # natural stable geology. All exterior architecture remains air-only.
    rock=Voxels(radius=v.radius,low=v.low,high=v.high)
    crag(rock,0,0,-18,22,17,34,.2);crag(rock,70,0,-2,32,12,22,1.9)
    crag(rock,-70,0,-2,40,11,22,3.8);crag(rock,0,-64,-2,39,13,28,5.1)
    excav=copy.deepcopy(upper);excav.a[rock.a==0]=0;upper.a[rock.a!=0]=0
    excavated=[(x,y,z) for x,y,z,m in v.entries() if y>=5 and rock.at(x,y,z)>1 and m=='air']
    assert excavated, 'no bounded actual carved chamber'
    uboxes=cuboids(upper);lboxes=cuboids(lower);eboxes=cuboids(excav)
    geology=GEO+REGIONAL_GEO if regional_geology else GEO
    lines=['// Strict bearing diagnostic, check below every replaced footing before any writes.']
    for i,box in enumerate(fboxes):
        loops,(x,y,z),close=coords(box)
        logic=f'str support=getBlock({x},{y}-1,{z});bool loose=false;if(support=="minecraft:air")loose=true;if(support=="minecraft:white_concrete_powder")loose=true;if(support=="minecraft:snow")loose=true;if(support=="minecraft:sand")loose=true;if(support=="minecraft:red_sand")loose=true;if(support=="minecraft:gravel")loose=true;if(loose){{for(num d=2;d<=17;d=d+1){{support=getBlock({x},{y}-d,{z});loose=false;if(support=="minecraft:air")loose=true;if(support=="minecraft:white_concrete_powder")loose=true;if(support=="minecraft:snow")loose=true;if(support=="minecraft:sand")loose=true;if(support=="minecraft:red_sand")loose=true;if(support=="minecraft:gravel")loose=true;if(!loose)break;}}}}bool footOk=false;'
        logic+=''.join(f'if(support=="minecraft:{m}")footOk=true;' for m in geology)+'if(!footOk)fail;'
        lines.append(loops+logic.replace('support',f'support{i}').replace('loose',f'loose{i}').replace('footOk',f'footOk{i}')+close)
    for box in uboxes:
        loops,p,close=coords(box);lines.append(loops+f'if(getBlock({",".join(p)})!="minecraft:air")fail;'+close)
    for i,box in enumerate(eboxes):
        loops,p,close=coords(box);logic=f'str carve{i}=getBlock({",".join(p)});bool geo{i}=false;'
        logic+=f'if(carve{i}=="minecraft:air")geo{i}=true;if(carve{i}=="minecraft:white_concrete_powder")geo{i}=true;if(carve{i}=="minecraft:snow")geo{i}=true;if(carve{i}=="minecraft:sand")geo{i}=true;if(carve{i}=="minecraft:red_sand")geo{i}=true;if(carve{i}=="minecraft:gravel")geo{i}=true;'+''.join(f'if(carve{i}=="minecraft:{m}")geo{i}=true;' for m in geology)+f'if(!geo{i})fail;'
        lines.append(loops+logic+close)
    for i,box in enumerate(lboxes):
        loops,p,close=coords(box);lines.append(loops+f'str base{i}=getBlock({",".join(p)});'+''.join(f'if(base{i}=="minecraft:{m}")fail;' for m in FLUID)+close)
    # After the complete read-only preflight, only dry air may be filled below
    # the exact existing footprint. No existing authored block can be overwritten.
    for i,box in enumerate(fboxes):
        loops,(x,y,z),close=coords(box)
        lines.append(loops+f'for(num d=1;d<=16;d=d+1){{str gap{i}=getBlock({x},{y}-d,{z});bool replace{i}=false;if(gap{i}=="minecraft:air")replace{i}=true;if(gap{i}=="minecraft:white_concrete_powder")replace{i}=true;if(gap{i}=="minecraft:snow")replace{i}=true;if(gap{i}=="minecraft:sand")replace{i}=true;if(gap{i}=="minecraft:red_sand")replace{i}=true;if(gap{i}=="minecraft:gravel")replace{i}=true;if(!replace{i})break;block({x},{y}-d,{z},"minecraft:polished_blackstone_bricks",true);}}'+close)
    shutil.copytree(source,output);proof.mkdir();p=output/'structures/fantasy'/f'{ROOT}.tesf';original=p.read_bytes();assert hashlib.sha256(original).hexdigest()==SOURCE_SHA
    p.write_bytes(('\n'.join(lines)+'\n').encode()+original)
    rows=sorted((x,y,z) for (x,z),y in bottoms.items());(proof/'bottoms.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for x,y,z in rows))
    (proof/'carved-cell.tsv').write_text('\t'.join(map(str,sorted(excavated)[len(excavated)//2]))+'\n')
    biome=output/'biomes/land/dry/cold_semi_arid/wraithbone_steppe.yml'
    text=biome.read_text();assert 'FANTASY_DARK_CITADELS' not in text and '  - FANTASY_WRAITHBONE_OSSUARIES' in text
    biome.write_text(text.replace('  - FANTASY_WRAITHBONE_OSSUARIES','  - FANTASY_WRAITHBONE_OSSUARIES\n  - FANTASY_OBSIDIAN_CROWN_STEPPE'))
    orig=output/'features/fantasy/dark_citadels.yml';feature=output/'features/fantasy/obsidian_crown_steppe.yml'
    data=orig.read_text().replace('id: FANTASY_DARK_CITADELS','id: FANTASY_OBSIDIAN_CROWN_STEPPE').replace('width: 2560','width: 1536').replace('padding: 192','padding: 256').replace('salt: 51040','salt: 55131')
    assert not feature.exists();feature.write_text(data)
    candidate,count=tree(output)
    report={'scope':'separate Obsidian Crown fortress compact crag bearing; replace only loose powder/snow/sand/gravel in intended foundations over stable geology, separate rare steppe distributor; not active','base':BASE,'candidate':candidate,'files':count,'authored_cells':len(cells),'base_columns':len(bottoms),'foot_rectangles':len(fboxes),'upper_read_cells':sum(y>=5 for x,y,z in cells),'lower_read_cells':sum(y<5 for x,y,z in cells),'upper_cuboids':len(uboxes),'crag_intersection_cells':int((excav.a!=0).sum()),'crag_intersection_cuboids':len(eboxes),'carved_air_cells':len(excavated),'lower_cuboids':len(lboxes),'max_added_support':16*len(bottoms),'bearing_region_counts':regions,'script_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    (proof/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(n,type=Path) for n in ('source','output','proof')];p.add_argument('--regional-geology',action='store_true');a=p.parse_args();compose(a.source,a.output,a.proof,a.regional_geology)
