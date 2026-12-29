#!/usr/bin/env python3
"""Separate Boreal deluxe reinforced slab/terrain-adaptive pier study.

The exact authored two solid layers remain. Partition each lowest slab into
8x8 tiles; every supported cell must have a bounded connected slab path to
every candidate 2x2 bearing pad in its tile. A genuinely disconnected edge
uses its own exact column, never a waived footing. Choose first viable dry
pad and replace only air/loose dry material until stable bearing. All
volumes and every selected pad are checked BEFORE writing. Not production.
"""
import argparse,copy,gzip,hashlib,json,shutil
from collections import defaultdict,deque
from itertools import product
from pathlib import Path
from architecture import Voxels,cuboids
from compose import full_bounds
from compose_dawnwater_strict_guard import coords,GEO,REGIONAL_GEO
from compose_boreal_guard import COLD_GEO,DELUXE
from flagship_boreal_deluxe import boreal_deluxe,ROOT
from terrain_clearance import clear_supported_paths
from biomes.biome_art_recipe import tree
NORTHERN='4e62de54a240c025a22728d6d0e7e308fc6b69f5495755ce79e8ea805b2f2370'
GEO=GEO+REGIONAL_GEO+COLD_GEO+('rooted_dirt',)
LOOSE=('air','gravel','sand','red_sand')
SIZE=8;MAX_DISTANCE=12;MAX_DEPTH=12;MAX_OPTIONS=6
def pad(x,z):return {(x+i,z+j) for i,j in product((0,1),repeat=2)}
def distances(slab,start):
    d=dict.fromkeys(start,0);queue=deque(start)
    while queue:
        x,z=queue.popleft()
        if d[x,z]==MAX_DISTANCE:continue
        for p in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if p in slab and p not in d:d[p]=d[x,z]+1;queue.append(p)
    return d
def design(bottoms):
    groups=[]
    for y in sorted(set(bottoms.values())):
        slab={p for p,yy in bottoms.items() if yy==y};tiles=defaultdict(set)
        for x,z in slab:tiles[x//SIZE,z//SIZE].add((x,z))
        valid={};orphans=[]
        for k,s in sorted(tiles.items()):
            centers=[(x,z) for x,z in sorted(s) if pad(x,z)<=s]
            if centers:valid[k]=[s.copy(),centers]
            else:orphans.extend(s)
        for x,z in sorted(orphans):
            k=min(valid,key=lambda k:min(abs(x-a)+abs(z-b) for a,b in valid[k][1]))
            valid[k][0].add((x,z))
        for k,(s,centers) in valid.items():
            eligible=[]
            for x,z in centers:
                d=distances(slab,pad(x,z));m=max(d.get(p,999) for p in s)
                if m<=MAX_DISTANCE:eligible.append((m,x,z))
            if not eligible:
                # Geometrically disconnected from this slab's candidate pads.
                # Preserve the old precise requirement for every such cell.
                for x,z in sorted(s):groups.append((y,{(x,z)},[(x,z,1,0)]))
                continue
            eligible.sort();first=eligible.pop(0);chosen=[first]
            while eligible and len(chosen)<MAX_OPTIONS:
                nxt=min(eligible,key=lambda c:(-min(abs(c[1]-a[1])+abs(c[2]-a[2]) for a in chosen),c))
                chosen.append(nxt);eligible.remove(nxt)
            groups.append((y,s,[(x,z,2,d) for d,x,z in chosen]))
    covered=set()
    all_pads={}
    for i,(y,s,opts) in enumerate(groups):
        assert not covered.intersection((x,y,z) for x,z in s)
        covered.update((x,y,z) for x,z in s)
        for x,z,width,d in opts:
            for a,b in product(range(width),repeat=2):
                pos=(x+a,y,z+b)
                assert all_pads.get(pos,i)==i,'different piers overlap'
                all_pads[pos]=i
    assert covered=={(x,y,z) for (x,z),y in bottoms.items()}
    return groups
def any_material(name,flag,materials):
    return ''.join(f'if({name}=="minecraft:{m}"){flag}=true;' for m in materials)
def approach_preflight():
    """Exact 3-lane bounded step graph from authored forecourt z68/y1 to
    natural z72. No dynamic coordinates, no world writes, no unsupported
    jumps, no liquids/loose bearing, no claim of wider world pathfinding."""
    lines=['// Three direct walkable lanes from forecourt to natural terrain, all before writes.']
    for lane in (-1,0,1):
        pre=f'lane{lane+1}'
        lines.append(f'if(getBlock({lane},1,69)!="minecraft:air")fail;')
        lines.append(f'if(getBlock({lane},2,69)!="minecraft:air")fail;')
        prev={1:None}
        for z in range(70,73):
            current={}
            reach=z-69
            for y in range(1-reach,2+reach):
                name=f'{pre}z{z}h{y+4}';floor=f'{name}floor';stable=f'{name}stable'
                lines.append(f'bool {name}=false;str {floor}=getBlock({lane},{y-1},{z});bool {stable}=false;'+any_material(floor,stable,GEO))
                cond=f'if({stable}){{if(getBlock({lane},{y},{z})=="minecraft:air"){{if(getBlock({lane},{y+1},{z})=="minecraft:air"){{'
                transitions=[]
                for py in (y,y-1,y+1):
                    if py not in prev:continue
                    before=prev[py]
                    effect=f'{name}=true;'
                    if py<y:effect=f'if(getBlock({lane},{y+1},{z-1})=="minecraft:air"){{{effect}}}'
                    elif py>y:effect=f'if(getBlock({lane},{y+2},{z})=="minecraft:air"){{{effect}}}'
                    if before is not None:effect=f'if({before}){{{effect}}}'
                    transitions.append(effect)
                lines.append(cond+''.join(transitions)+'}}}')
                current[y]=name
            prev=current
        success=f'{pre}success';lines.append(f'bool {success}=false;'+''.join(f'if({n}){success}=true;' for n in prev.values())+f'if(!{success})fail;')
    return lines

ENGINEERED_ENDS=(0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6,7,-7,8,-8)
def slope_floor(end,z):return round(end*(z-69)/11)
def engineered_approach():
    """Five-wide stepped quartz/deepslate approach, 11 blocks long plus
    original forecourt headroom. All cuts, piers and natural 3-lane exit
    preflight before any write. Selected slope can rise/fall 8 blocks."""
    pre=['// Sculpted 5-wide adaptive stair/bridge, no floating path or protected geology cut.','num engineeredChoice=-1;']
    write=[]
    for j,end in enumerate(ENGINEERED_ENDS):
        pre.append(f'if(engineeredChoice<0){{bool chosen=true;')
        # Check natural endpoint across all three walkable lanes.
        pre.append('for(num x=-1;x<=1;x=x+1){bool lane=false;')
        for feet in (end+1,end+2,end):
            name=f'exit{feet+10}';pre.append(f'str {name}=getBlock(x,{feet-1},81);bool stable{feet+10}=false;'+any_material(name,f'stable{feet+10}',GEO)+f'if(stable{feet+10}){{if(getBlock(x,{feet},81)=="minecraft:air"){{if(getBlock(x,{feet+1},81)=="minecraft:air"){{')
            pre.append((f'if(getBlock(x,{feet+2},81)=="minecraft:air")lane=true;' if feet==end else 'lane=true;')+'}}}')
        pre.append('if(!lane)chosen=false;}')
        # The forecourt already has floor; only check three high headroom.
        pre.append('if(chosen){for(num x=-2;x<=2;x=x+1){for(num y=1;y<=3;y=y+1){str m=getBlock(x,y,69);bool dry=false;'+any_material('m','dry',GEO+LOOSE)+'if(!dry)chosen=false;}}}')
        for z in range(70,81):
            y=slope_floor(end,z)
            pre.append(f'if(chosen){{for(num x=-2;x<=2;x=x+1){{for(num dy=0;dy<=3;dy=dy+1){{str m=getBlock(x,{y}+dy,{z});bool dry=false;'+any_material('m','dry',GEO+LOOSE)+'if(!dry)chosen=false;}'
                       f'bool stable=false;for(num d=1;d<=13;d=d+1){{str m=getBlock(x,{y}-d,{z});bool bearing=false;'+any_material('m','bearing',GEO)+'if(bearing){stable=true;break;}bool loose=false;'+any_material('m','loose',LOOSE)+'if(!loose)break;}if(!stable)chosen=false;}}')
        pre.append(f'if(chosen)engineeredChoice={j};}}')
        write.append(f'if(engineeredChoice=={j}){{for(num x=-2;x<=2;x=x+1){{for(num y=1;y<=3;y=y+1)block(x,y,69,"minecraft:air",true);}}')
        for z in range(70,81):
            y=slope_floor(end,z)
            write.append(f'for(num x=-2;x<=2;x=x+1){{for(num d=1;d<=12;d=d+1){{str m=getBlock(x,{y}-d,{z});bool loose=false;'+any_material('m','loose',LOOSE)+f'if(!loose)break;block(x,{y}-d,{z},"minecraft:polished_deepslate",true);}}}}')
            for x in range(-2,3):
                floor='polished_deepslate' if abs(x)==2 else 'smooth_quartz'
                write.append(f'block({x},{y},{z},"minecraft:{floor}",true);')
                rail='sea_lantern' if z in (72,76) else 'polished_deepslate'
                for dy in (1,2,3):
                    material=rail if abs(x)==2 and dy==1 and z<80 else 'air'
                    write.append(f'block({x},{y+dy},{z},"minecraft:{material}",true);')
        write.append('}')
    pre.append('if(engineeredChoice<0)fail;')
    return pre,write

def compose(northern,authored,proof,output,guardProof,*,approach=False,engineered=False):
    assert tree(northern)==(NORTHERN,1592) and tree(authored)==(DELUXE,1591)
    assert not output.exists() and not guardProof.exists()
    v=boreal_deluxe();assert clear_supported_paths(v)['applied']
    cells={(x,y,z):m for x,y,z,m in v.entries()}
    assert len(cells)==296000
    bottoms={}
    for (x,y,z),m in cells.items():
        if m!='air' and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
    assert len(bottoms)==11423
    assert all(cells.get((x,y+1,z)) not in (None,'air') for (x,z),y in bottoms.items())
    groups=design(bottoms)
    # No selected support may write into any authored cell.
    for y,s,opts in groups:
        for x,z,width,d in opts:
            assert all((x+i,y-depth,z+j) not in cells for i,j in product(range(width),repeat=2) for depth in range(1,MAX_DEPTH+1))
    upper=copy.deepcopy(v);upper.a[:5-v.low,:,:]=0;upper.a[upper.a!=0]=2
    lower=copy.deepcopy(v);lower.a[5-v.low:,:,:]=0;lower.a[lower.a!=0]=2
    lines=['// Boreal deluxe: engineered 2x2 adaptive piers, max 12 connected slab cells to pad, exact disconnected edge footings.']
    assert not (approach and engineered)
    if approach:lines.extend(approach_preflight())
    engineered_writes=[]
    if engineered:
        pre,engineered_writes=engineered_approach();lines.extend(pre)
        assert all((x,y,69) not in cells for x in range(-2,3) for y in range(1,4))
    # Preserve complete collision and protected-volume check. Lower dry loose geology
    # can be excavated, never water, powder snow, sculk, ore or other unlisted blocks.
    for b in cuboids(upper):
        loop,p,end=coords(b);lines.append(loop+'if(getBlock('+','.join(p)+')!="minecraft:air")fail;'+end)
    for i,b in enumerate(cuboids(lower)):
        loop,p,end=coords(b);name=f'material{i}';flag=f'dry{i}';lines.append(loop+f'str {name}=getBlock('+','.join(p)+f');bool {flag}=false;'+any_material(name,flag,GEO+LOOSE)+f'if(!{flag})fail;'+end)
    # Complete preflight, then write only the selected non-overlapping pads.
    for i,(y,s,opts) in enumerate(groups):
        lines.append(f'num choice{i}=-1;')
        for j,(x,z,width,maxdist) in enumerate(opts):
            loop,(xx,yy,zz),end=coords((x,y,z,x+width-1,y,z+width-1,0))
            check=(f'if(choice{i}<0){{bool good=true;'+loop+'bool supported=false;'
                   f'for(num depth=1;depth<=13;depth=depth+1){{str material=getBlock({xx},{yy}-depth,{zz});'
                   'bool stable=false;'+any_material('material','stable',GEO)+'if(stable){supported=true;break;}'
                   'bool loose=false;'+any_material('material','loose',LOOSE)+'if(!loose)break;}'
                   'if(!supported)good=false;'+end+f'if(good)choice{i}={j};}}')
            lines.append(check)
        lines.append(f'if(choice{i}<0)fail;')
    for i,(y,s,opts) in enumerate(groups):
        for j,(x,z,width,maxdist) in enumerate(opts):
            loop,(xx,yy,zz),end=coords((x,y,z,x+width-1,y,z+width-1,0))
            lines.append(f'if(choice{i}=={j}){{'+loop+f'for(num depth=1;depth<=12;depth=depth+1){{str material=getBlock({xx},{yy}-depth,{zz});bool loose=false;'+any_material('material','loose',LOOSE)+f'if(!loose)break;block({xx},{yy}-depth,{zz},"minecraft:polished_deepslate",true);}}'+end+'}')
    lines.extend(engineered_writes)
    shutil.copytree(northern,output);guardProof.mkdir()
    original=authored/'structures/fantasy'/f'{ROOT}.tesf';s=output/'structures/fantasy'/f'{ROOT}.tesf'
    expected=json.loads((proof/'manifest.json').read_text())['structures'][ROOT]['script_sha256']
    assert hashlib.sha256(original.read_bytes()).hexdigest()==expected
    s.write_bytes(('\n'.join(lines)+'\n').encode()+original.read_bytes())
    (guardProof/'bottoms.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for (x,z),y in sorted(bottoms.items())))
    (guardProof/'piers.tsv').write_text(''.join(f'{i}\t{y}\t{j}\t{x}\t{z}\t{width}\t{d}\n' for i,(y,s,opts) in enumerate(groups) for j,(x,z,width,d) in enumerate(opts)))
    (guardProof/'slab_cells.tsv').write_text(''.join(f'{i}\t{x}\t{y}\t{z}\n' for i,(y,s,opts) in enumerate(groups) for x,z in sorted(s)))
    digest,n=tree(output)
    result={'base':NORTHERN,'candidate':digest,'candidate_files':n,'root':ROOT,'authored_cells':len(cells),'base_columns':len(bottoms),'groups':len(groups),'exact_single_columns':sum(len(s)==1 and opts[0][2]==1 for y,s,opts in groups),'candidate_pads':sum(len(opts) for y,s,opts in groups),'max_connected_slab_path':max(o[3] for y,s,opts in groups for o in opts),'max_support_depth':MAX_DEPTH,'max_selected_pad_columns':sum(opts[0][2]**2 for y,s,opts in groups),'bounds':full_bounds(v),'direct_outer_approach_guard':approach,'engineered_outer_approach':engineered,'outer_write_max_z':80 if engineered else 69,'outer_read_max_z':81 if engineered else 72 if approach else 69,'script_sha256':hashlib.sha256(s.read_bytes()).hexdigest()}
    (guardProof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('northern','authored','proof','output','guardProof'):p.add_argument(n,type=Path)
    p.add_argument("--approach",action="store_true");p.add_argument("--engineered",action="store_true");a=p.parse_args();compose(a.northern,a.authored,a.proof,a.output,a.guardProof,approach=a.approach,engineered=a.engineered)
