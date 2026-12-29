#!/usr/bin/env python3
"""Finite private Prism Colossus preflight. Preserves authored statue and
interiors, verifies dry exact volume/air shell, supported plinth and approach.
No protected or unknown material is removed; all preflight precedes any write.
"""
import argparse,copy,hashlib,json,shutil
from pathlib import Path
from architecture import Voxels,cuboids
from compose import full_bounds
from compose_boreal_pier_guard import GEO as BASE_GEO,LOOSE,ENGINEERED_ENDS,any_material,MAX_DEPTH
from compose_dawnwater_strict_guard import coords
from compose_dragon_pier_guard import group_plan
from flagship_prism_colossus import colossus,ROOT,ENTRY
from terrain_clearance import clear_supported_paths
from biomes.biome_art_recipe import tree
BASE='2cccf31a8c2dc51fdfb9d90fc95777f3bedfeb868fc87c464326653843408ff2'
GEO=tuple(dict.fromkeys(BASE_GEO+('amethyst_block','mossy_cobblestone'))) # actual regional natural crystal palette
N=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def floor(end,z):return round(end*(z-ENTRY)/11)
def approach():
    pre=['// Adaptive approach preserves all authored entry air.','num engineeredChoice=-1;'];write=[];exit=ENTRY+12
    for j,end in enumerate(ENGINEERED_ENDS):
        pre.append('if(engineeredChoice<0){bool chosen=true;')
        pre.append('for(num x=-1;x<=1;x=x+1){bool lane=false;')
        for feet in (end+1,end+2,end):
            name=f'exit{feet+10}';pre.append(f'str {name}=getBlock(x,{feet-1},{exit});bool stable{feet+10}=false;'+any_material(name,f'stable{feet+10}',GEO)+f'if(stable{feet+10}){{if(getBlock(x,{feet},{exit})=="minecraft:air"){{if(getBlock(x,{feet+1},{exit})=="minecraft:air"){{')
            pre.append((f'if(getBlock(x,{feet+2},{exit})=="minecraft:air")lane=true;' if feet==end else 'lane=true;')+'}}}')
        pre.append('if(!lane)chosen=false;}')
        for z in range(ENTRY+1,exit):
            y=floor(end,z)
            pre.append(f'if(chosen){{for(num x=-2;x<=2;x=x+1){{for(num dy=0;dy<=3;dy=dy+1){{str m=getBlock(x,{y}+dy,{z});bool dry=false;'+any_material('m','dry',GEO+LOOSE)+'if(!dry)chosen=false;}'
                       f'bool stable=false;for(num d=1;d<=13;d=d+1){{str m=getBlock(x,{y}-d,{z});bool bearing=false;'+any_material('m','bearing',GEO)+'if(bearing){stable=true;break;}bool loose=false;'+any_material('m','loose',LOOSE)+'if(!loose)break;}if(!stable)chosen=false;}}')
        pre.append(f'if(chosen)engineeredChoice={j};}}');write.append(f'if(engineeredChoice=={j}){{')
        for z in range(ENTRY+1,exit):
            y=floor(end,z)
            write.append(f'for(num x=-2;x<=2;x=x+1){{for(num d=1;d<=12;d=d+1){{str m=getBlock(x,{y}-d,{z});bool loose=false;'+any_material('m','loose',LOOSE)+f'if(!loose)break;block(x,{y}-d,{z},"minecraft:polished_deepslate",true);}}}}')
            for x in range(-2,3):
                mat='polished_deepslate' if abs(x)==2 else 'smooth_quartz';write.append(f'block({x},{y},{z},"minecraft:{mat}",true);')
                rail='sea_lantern' if z in (ENTRY+3,ENTRY+7) else 'polished_deepslate'
                for dy in (1,2,3):
                    mat=rail if abs(x)==2 and dy==1 and z<exit-1 else 'air';write.append(f'block({x},{y+dy},{z},"minecraft:{mat}",true);')
        write.append('}')
    pre.append('if(engineeredChoice<0)fail;');return pre,write

def mask(points):
    v=Voxels(radius=82,low=-27,high=143)
    for x,y,z in points:v.set(x,y,z,'stone')
    return cuboids(v)
def compose(authored,proof,output,guardProof):
    manifest=json.loads((proof/'manifest.json').read_text())
    base=BASE;expected_cells=179502
    authoring=manifest.get('authoring_source_profile')
    if authoring is not None:
        from validate_source_profiles import validate,git_blob_sha1
        errors=validate();assert not errors,errors
        profile_file=Path(__file__).with_name('source_profiles.v1.json')
        actual=next(p for p in json.loads(profile_file.read_text())['profiles'] if p['profileId']=='prism_colossus')
        assert authoring['profileId']=='prism_colossus' and authoring['sourcePath']==actual['sourcePath']
        assert authoring['manifestSha256']==hashlib.sha256(profile_file.read_bytes()).hexdigest()
        assert authoring['gitBlobSha1']==actual['gitBlobSha1']==git_blob_sha1(Path(__file__).with_name('flagship_prism_colossus.py').read_bytes())
        base=manifest['candidate_tree_sha256'];expected_cells=manifest['structures'][ROOT]['explicit_cells']
    assert tree(authored)==(base,1591) and not output.exists() and not guardProof.exists()
    v=colossus();assert clear_supported_paths(v)['applied'];cells={(x,y,z):m for x,y,z,m in v.entries()};assert len(cells)==expected_cells
    bottoms={}
    for (x,y,z),m in cells.items():
        if m!='air' and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
    groups=group_plan(cells,bottoms)
    assert all(cells[x,y,ENTRY]=='air' for x in range(-2,3)for y in range(1,4))
    shell={tuple(a+b for a,b in zip(p,d)) for p,m in cells.items() if m=='air' for d in N if tuple(a+b for a,b in zip(p,d)) not in cells}
    # The approach may occupy a tiny entrance shell; still preflight exact
    # source materials below y5 and independently verify each route step.
    points=set(cells)|shell;upper={p for p in points if p[1]>=5};lower=points-upper
    lines=['// Prism Colossus exact structural and dry body guard. All checks precede any writes.']
    pre,writes=approach();lines.extend(pre)
    for i,b in enumerate(mask(upper)):
        loop,p,end=coords(b);lines.append(loop+'if(getBlock('+','.join(p)+')!="minecraft:air")fail;'+end)
    for i,b in enumerate(mask(lower)):
        loop,p,end=coords(b);name=f'material{i}';flag=f'dry{i}'
        lines.append(loop+f'str {name}=getBlock('+','.join(p)+f');bool {flag}=false;'+any_material(name,flag,GEO+LOOSE)+f'if(!{flag})fail;'+end)
    for i,(y,s,opts) in enumerate(groups):
        lines.append(f'num choice{i}=-1;')
        for j,(x,z,w,d) in enumerate(opts):
            loop,(xx,yy,zz),end=coords((x,y,z,x+w-1,y,z+w-1,0))
            lines.append(f'if(choice{i}<0){{bool good=true;'+loop+'bool supported=false;'
                   f'for(num depth=1;depth<=13;depth=depth+1){{str material=getBlock({xx},{yy}-depth,{zz});'
                   'bool stable=false;'+any_material('material','stable',GEO)+'if(stable){supported=true;break;}'
                   'bool loose=false;'+any_material('material','loose',LOOSE)+'if(!loose)break;}'
                   'if(!supported)good=false;'+end+f'if(good)choice{i}={j};}}')
        lines.append(f'if(choice{i}<0)fail;')
    for i,(y,s,opts) in enumerate(groups):
        for j,(x,z,w,d) in enumerate(opts):
            loop,(xx,yy,zz),end=coords((x,y,z,x+w-1,y,z+w-1,0))
            lines.append(f'if(choice{i}=={j}){{'+loop+f'for(num depth=1;depth<=12;depth=depth+1){{str material=getBlock({xx},{yy}-depth,{zz});bool loose=false;'+any_material('material','loose',LOOSE)+f'if(!loose)break;block({xx},{yy}-depth,{zz},"minecraft:polished_deepslate",true);}}'+end+'}')
    lines.extend(writes)
    shutil.copytree(authored,output);guardProof.mkdir();original=authored/'structures/fantasy'/f'{ROOT}.tesf';s=output/'structures/fantasy'/f'{ROOT}.tesf'
    expected=json.loads((proof/'manifest.json').read_text())['structures'][ROOT]['script_sha256'];assert hashlib.sha256(original.read_bytes()).hexdigest()==expected
    s.write_bytes(('\n'.join(lines)+'\n').encode()+original.read_bytes())
    for filename,rows in [('bottoms.tsv',(f'{x}\t{y}\t{z}\n' for (x,z),y in sorted(bottoms.items()))),('piers.tsv',(f'{i}\t{y}\t{j}\t{x}\t{z}\t{w}\t{d}\n' for i,(y,s,opts) in enumerate(groups) for j,(x,z,w,d) in enumerate(opts))),('slab_cells.tsv',(f'{i}\t{x}\t{y}\t{z}\n' for i,(y,s,opts) in enumerate(groups) for x,z in sorted(s))),('shell.tsv',(f'{x}\t{y}\t{z}\n' for x,y,z in sorted(shell)))]:
        (guardProof/filename).write_text(''.join(rows))
    digest,n=tree(output);pad_columns=sum(w*w for y,s,opts in groups for x,z,w,d in opts);selected_columns=sum(max(w*w for x,z,w,d in opts) for y,s,opts in groups)
    max_writes=len(cells)+12*selected_columns+55*12+220
    max_reads=len(points)+13*pad_columns+12*selected_columns+17*(3*3*4+55*(4+13))+55*12+max_writes
    result={'base':base,'candidate':digest,'candidate_files':n,'root':ROOT,'authored_cells':len(cells),'shell_cells':len(shell),'base_columns':len(bottoms),'groups':len(groups),'exact_single_columns':sum(len(s)==1 and opts[0][2]==1 for y,s,opts in groups),'candidate_pads':sum(len(opts) for y,s,opts in groups),'max_connected_slab_path':max(o[3] for y,s,opts in groups for o in opts),'max_support_depth':MAX_DEPTH,'max_selected_pad_columns':selected_columns,'bounds':full_bounds(v),'outer_write_max_z':ENTRY+11,'outer_read_max_z':ENTRY+12,'diagnostic_max_writes':max_writes,'diagnostic_max_reads':max_reads,'script_sha256':hashlib.sha256((output/'structures/fantasy'/f'{ROOT}.tesf').read_bytes()).hexdigest()}
    (guardProof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('authored','proof','output','guardProof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.authored,a.proof,a.output,a.guardProof)
