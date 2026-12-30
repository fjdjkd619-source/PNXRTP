#!/usr/bin/env python3
"""Separate aerial Astral Rift guarded structure; natural fit remains a test, not activation.
All authored cells are retained byte-for-byte; only bounded piers and entrance
stairs may add blocks, after every protected volume and selected pad is proved.
"""
import argparse,copy,hashlib,json,shutil
from collections import defaultdict
from itertools import product
from pathlib import Path
from architecture import cuboids
from compose import full_bounds
from compose_dawnwater_strict_guard import coords
from compose_boreal_pier_guard import GEO,LOOSE,MAX_DEPTH,ENGINEERED_ENDS,any_material,design,pad
from flagship_astral_sky_citadel import sky_citadel,ROOT
from terrain_clearance import clear_supported_paths
from biomes.biome_art_recipe import tree
BASE='0ad7c792620a6641ddc79214d4eb73ef977fe43f3e7a2532cfb3a2fde42643c1'
ENTRY=13
def floor(end,z):return round(end*(z-ENTRY)/11)
def approach():
    pre=['// Astral Rift adaptive approach, carved blackstone buttress and quartz stair.','num engineeredChoice=-1;']
    write=[];exit=ENTRY+12
    for j,end in enumerate(ENGINEERED_ENDS):
        pre.append('if(engineeredChoice<0){bool chosen=true;')
        pre.append('for(num x=-1;x<=1;x=x+1){bool lane=false;')
        for feet in (end+1,end+2,end):
            name=f'exit{feet+10}'
            pre.append(f'str {name}=getBlock(x,{feet-1},{exit});bool stable{feet+10}=false;'+any_material(name,f'stable{feet+10}',GEO)+f'if(stable{feet+10}){{if(getBlock(x,{feet},{exit})=="minecraft:air"){{if(getBlock(x,{feet+1},{exit})=="minecraft:air"){{')
            pre.append((f'if(getBlock(x,{feet+2},{exit})=="minecraft:air")lane=true;' if feet==end else 'lane=true;')+'}}}')
        pre.append('if(!lane)chosen=false;}')
        pre.append(f'if(chosen){{for(num x=-2;x<=2;x=x+1){{for(num y=1;y<=3;y=y+1){{str m=getBlock(x,y,{ENTRY});bool dry=false;'+any_material('m','dry',GEO+LOOSE)+'if(!dry)chosen=false;}}}')
        for z in range(ENTRY+1,exit):
            y=floor(end,z)
            pre.append(f'if(chosen){{for(num x=-2;x<=2;x=x+1){{for(num dy=0;dy<=3;dy=dy+1){{str m=getBlock(x,{y}+dy,{z});bool dry=false;'+any_material('m','dry',GEO+LOOSE)+'if(!dry)chosen=false;}'
                       f'bool stable=false;for(num d=1;d<=13;d=d+1){{str m=getBlock(x,{y}-d,{z});bool bearing=false;'+any_material('m','bearing',GEO)+'if(bearing){stable=true;break;}bool loose=false;'+any_material('m','loose',LOOSE)+'if(!loose)break;}if(!stable)chosen=false;}}')
        pre.append(f'if(chosen)engineeredChoice={j};}}')
        write.append(f'if(engineeredChoice=={j}){{for(num x=-2;x<=2;x=x+1){{for(num y=1;y<=3;y=y+1){{block(x,y,{ENTRY},"minecraft:air",true);}}}}')
        for z in range(ENTRY+1,exit):
            y=floor(end,z)
            write.append(f'for(num x=-2;x<=2;x=x+1){{for(num d=1;d<=12;d=d+1){{str m=getBlock(x,{y}-d,{z});bool loose=false;'+any_material('m','loose',LOOSE)+f'if(!loose)break;block(x,{y}-d,{z},"minecraft:polished_deepslate",true);}}}}')
            for x in range(-2,3):
                mat='polished_deepslate' if abs(x)==2 else 'smooth_quartz'
                write.append(f'block({x},{y},{z},"minecraft:{mat}",true);')
                rail='sea_lantern' if z in (ENTRY+3,ENTRY+7) else 'polished_deepslate'
                for dy in (1,2,3):
                    mat=rail if abs(x)==2 and dy==1 and z<exit-1 else 'air'
                    write.append(f'block({x},{y+dy},{z},"minecraft:{mat}",true);')
        write.append('}')
    pre.append('if(engineeredChoice<0)fail;')
    return pre,write

from compose_dragon_pier_guard import group_plan

def compose(authored,proof,output,guardProof):
    manifest=json.loads((proof/'manifest.json').read_text())
    base=BASE;expected_cells=313329
    authoring=manifest.get('authoring_source_profile')
    if authoring is not None:
        from validate_source_profiles import validate,git_blob_sha1
        errors=validate();assert not errors,errors
        profile_file=Path(__file__).with_name('source_profiles.v1.json')
        actual=next(p for p in json.loads(profile_file.read_text())['profiles'] if p['profileId']=='astral_sky_citadel')
        assert authoring['profileId']=='astral_sky_citadel' and authoring['sourcePath']==actual['sourcePath']
        assert authoring['manifestSha256']==hashlib.sha256(profile_file.read_bytes()).hexdigest()
        assert authoring['gitBlobSha1']==actual['gitBlobSha1']==git_blob_sha1(Path(__file__).with_name('flagship_astral_sky_citadel.py').read_bytes())
        base=manifest['candidate_tree_sha256'];expected_cells=manifest['structures'][ROOT]['explicit_cells']
    assert tree(authored)==(base,1591) and not output.exists() and not guardProof.exists()
    v=sky_citadel();assert clear_supported_paths(v)['applied']
    cells={(x,y,z):m for x,y,z,m in v.entries()}
    assert len(cells)==expected_cells
    bottoms={}
    for (x,y,z),m in cells.items():
        if m!='air' and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
    groups=group_plan(cells,bottoms)
    assert all((x,y,ENTRY) not in cells for x in range(-2,3) for y in range(1,4))
    upper=copy.deepcopy(v);upper.a[:5-v.low,:,:]=0;upper.a[upper.a!=0]=2
    lower=copy.deepcopy(v);lower.a[5-v.low:,:,:]=0;lower.a[lower.a!=0]=2
    lines=['// Astral Rift exact structural foundation. All protection and support checks precede any write.']
    pre,writes=approach();lines.extend(pre)
    for b in cuboids(upper):
        loop,p,end=coords(b);lines.append(loop+'if(getBlock('+','.join(p)+')!="minecraft:air")fail;'+end)
    for i,b in enumerate(cuboids(lower)):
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
    shutil.copytree(authored,output);guardProof.mkdir()
    original=authored/'structures/fantasy'/f'{ROOT}.tesf';s=output/'structures/fantasy'/f'{ROOT}.tesf'
    expected=json.loads((proof/'manifest.json').read_text())['structures'][ROOT]['script_sha256']
    assert hashlib.sha256(original.read_bytes()).hexdigest()==expected
    s.write_bytes(('\n'.join(lines)+'\n').encode()+original.read_bytes())
    (guardProof/'bottoms.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for (x,z),y in sorted(bottoms.items())))
    (guardProof/'piers.tsv').write_text(''.join(f'{i}\t{y}\t{j}\t{x}\t{z}\t{w}\t{d}\n' for i,(y,s,opts) in enumerate(groups) for j,(x,z,w,d) in enumerate(opts)))
    (guardProof/'slab_cells.tsv').write_text(''.join(f'{i}\t{x}\t{y}\t{z}\n' for i,(y,s,opts) in enumerate(groups) for x,z in sorted(s)))
    digest,n=tree(output)
    pad_columns=sum(w*w for y,s,opts in groups for x,z,w,d in opts)
    selected_columns=sum(max(w*w for x,z,w,d in opts) for y,s,opts in groups)
    max_writes=len(cells)+12*selected_columns+55*12+235
    max_reads=len(cells)+13*pad_columns+12*selected_columns+17*(3*3*4+15+55*(4+13))+55*12+max_writes
    result={'base':base,'candidate':digest,'candidate_files':n,'root':ROOT,'authored_cells':len(cells),'base_columns':len(bottoms),'groups':len(groups),'exact_single_columns':sum(len(s)==1 and opts[0][2]==1 for y,s,opts in groups),'candidate_pads':sum(len(opts) for y,s,opts in groups),'max_connected_slab_path':max(o[3] for y,s,opts in groups for o in opts),'max_support_depth':MAX_DEPTH,'max_selected_pad_columns':selected_columns,'bounds':full_bounds(v),'outer_write_max_z':ENTRY+11,'outer_read_max_z':ENTRY+12,'diagnostic_max_writes':max_writes,'diagnostic_max_reads':max_reads,'script_sha256':hashlib.sha256(s.read_bytes()).hexdigest()}
    (guardProof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('authored','proof','output','guardProof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.authored,a.proof,a.output,a.guardProof)
