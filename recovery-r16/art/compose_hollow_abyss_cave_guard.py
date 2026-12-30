#!/usr/bin/env python3
"""Reusable, finite dry cave approach + connected pocket and foundation guard.
Every check precedes writes. Candidate paths are relative templates, not
site coordinates; none may excavate protected material or its support.
No production promotion until native placement and profile proof.
"""
import argparse,copy,csv,gzip,hashlib,json,shutil
from collections import defaultdict
from pathlib import Path
from architecture import Voxels,cuboids
from compose_dawnwater_strict_guard import coords
from compose_boreal_pier_guard import design,any_material,MAX_DEPTH
from flagship_hollow_star_abyss import abyss,ROOT
from biomes.biome_art_recipe import tree
BASE='9c1ebb8de97ab8dc91c3355fb8ecf84dd4981f0673f71e62db1007a2b9f6ebc0'
SOURCE='3aa9eb992779e1bccc1ef46cce8fa479e7bd1cf57034e2ac003f089e9e8d1b1c'
# Exact native regional base materials, plus common stable cave substrate.
ROCK=('stone','deepslate','andesite','diorite','granite','tuff','calcite','clay','sandstone','red_sandstone','terracotta','mud','packed_mud','dripstone_block','pale_moss_block','moss_block','dirt_with_roots','rooted_dirt','dirt','smooth_basalt')
BODY=('air',*ROCK,'pale_oak_wood','podzol','mycelium','sand','brown_mushroom_block')
NEIGHBORS=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
GATE={(x,y,-59) for x in range(-3,4) for y in range(1,6)}
def add(p,d):return tuple(x+y for x,y in zip(p,d))
def rows(path):
    with path.open(newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def templates(plan,pockets,cells):
    tracks=defaultdict(list);cert=defaultdict(list)
    for r in rows(plan):
        if r['role']=='route':tracks[(int(r['seed']),int(r['quarter']))].append((int(r['order']),tuple(int(r[k]) for k in ('relX','relY','relZ'))))
    for r in rows(pockets):
        cert[(int(r['seed']),int(r['quarter']))].append((tuple(int(r[k]) for k in ('relX','relY','relZ')),tuple(int(r[k]) for k in ('parentX','parentY','parentZ'))))
    out=[]
    for k,raw in tracks.items():
        if k not in cert:continue
        route=[p for _,p in sorted(raw)];assert route[0]==(0,1,-59) and cert[k][0]==(route[-1],route[-1])
        supports=set();clear=set();pocketAir=set();pocketFloor=set();seen=set()
        def step(p,q,head):
            assert abs(p[0]-q[0])+abs(p[2]-q[2])==1 and abs(p[1]-q[1])<=1
            if p[1]!=q[1]:
                low=min((p,q),key=lambda v:v[1]);h=add(low,(0,2,0))
                if h not in GATE:head.add(h)
        for p,q in zip(route,route[1:]):
            supports.add(add(q,(0,-1,0)));clear|={q,add(q,(0,1,0))};step(p,q,clear)
        for p,parent in cert[k]:
            if seen:assert parent in seen;step(parent,p,pocketAir)
            seen.add(p);pocketAir|={p,add(p,(0,1,0))};pocketFloor.add(add(p,(0,-1,0)))
        assert len({(x,z) for x,y,z in seen})>=32
        supports|=pocketFloor
        assert not clear&supports and not pocketAir&supports
        clear-=pocketAir # preserve already-natural pocket, no redundant carve
        assert not (clear|supports|pocketAir)&cells.keys()
        adjacency={add(p,d) for p in clear|pocketAir for d in NEIGHBORS}-GATE
        adjacency-=supports|clear|pocketAir
        out.append((k,route,supports,clear,pocketAir,adjacency))
    return sorted(out,key=lambda a:(len(a[1]),a[0]))
def mask(points):
    v=Voxels(radius=110,low=-71,high=42)
    for x,y,z in points:v.set(x,y,z,'stone')
    return cuboids(v)
def check_box(b,materials,label,action):
    loop,p,end=coords(b);name=f'm{label}';flag=f'ok{label}'
    return loop+f'str {name}=getBlock({",".join(p)});bool {flag}=false;'+any_material(name,flag,materials)+f'if(!{flag})'+action+';'+end
def compose(source,proof,plan,pockets,output,guard):
    manifest=json.loads((proof/'manifest.json').read_text())
    base,source_sha,expected_cells=BASE,SOURCE,449699
    authoring=manifest.get('authoring_source_profile')
    if authoring is not None:
        from validate_source_profiles import validate,git_blob_sha1
        errors=validate();assert not errors,errors
        profile_file=Path(__file__).with_name('source_profiles.v1.json')
        actual=next(p for p in json.loads(profile_file.read_text())['profiles'] if p['profileId']=='hollow_star_abyss')
        assert authoring['profileId']=='hollow_star_abyss' and authoring['sourcePath']==actual['sourcePath']
        assert authoring['manifestSha256']==hashlib.sha256(profile_file.read_bytes()).hexdigest()
        assert authoring['gitBlobSha1']==actual['gitBlobSha1']==git_blob_sha1(Path(__file__).with_name('flagship_hollow_star_abyss.py').read_bytes())
        base=manifest['candidate_tree_sha256'];source_sha=manifest['structures'][ROOT]['script_sha256'];expected_cells=manifest['structures'][ROOT]['explicit_cells']
    assert tree(source)==(base,1591) and not output.exists() and not guard.exists()
    v=abyss()
    if authoring is not None:
        from terrain_clearance import clear_supported_paths
        assert clear_supported_paths(v)['applied']
    cells={(x,y,z):m for x,y,z,m in v.entries()}
    assert len(cells)==expected_cells
    body=mask(cells)
    shell={add(p,d) for p,m in cells.items() if m=='air' for d in NEIGHBORS if add(p,d) not in cells}
    shellBoxes=mask(shell|GATE)
    bottoms={(x,z):y for (x,y,z),m in cells.items() if y==-57 and m!='air'}
    assert len(bottoms)==4865
    groups=design(bottoms)
    ts=templates(plan,pockets,cells)
    lines=['// Reusable Hollow Star preflight. Dry exact volume, finite cave templates, 32 connected natural pocket columns and bounded bearing pads; no writes until ALL checks pass.']
    reads=0
    def box_count(b):return (b[3]-b[0]+1)*(b[4]-b[1]+1)*(b[5]-b[2]+1)
    for i,b in enumerate(body+shellBoxes):
        lines.append(check_box(b,BODY,f'b{i}','fail'));reads+=box_count(b)
    # Piers are selected only after every exact dry volume and shell cell passes.
    pierWrite=[]
    for i,(y,slab,opts) in enumerate(groups):
        lines.append(f'num choice{i}=-1;')
        for j,(x,z,width,maxdist) in enumerate(opts):
            loop,(xx,yy,zz),end=coords((x,y,z,x+width-1,y,z+width-1,0))
            check=(f'if(choice{i}<0){{bool good=true;'+loop+'bool supported=false;'
                   f'for(num depth=1;depth<=13;depth=depth+1){{str material=getBlock({xx},{yy}-depth,{zz});'
                   'bool stable=false;'+any_material('material','stable',ROCK)+'if(stable){supported=true;break;}'
                   'if(material!="minecraft:air")break;}if(!supported)good=false;'+end+f'if(good)choice{i}={j};}}')
            lines.append(check);reads+=13*width*width
            pierWrite.append(f'if(choice{i}=={j}){{'+loop+f'for(num depth=1;depth<=12;depth=depth+1){{str material=getBlock({xx},{yy}-depth,{zz});if(material!="minecraft:air")break;block({xx},{yy}-depth,{zz},"minecraft:polished_deepslate",true);}}'+end+'}')
        lines.append(f'if(choice{i}<0)fail;')
    lines.append('num routeChoice=-1;')
    routeWrite=[];maxClear=0
    for i,(k,route,supports,clear,air,adjacency) in enumerate(ts):
        lines.append('if(routeChoice<0){bool possible=true;')
        for kind,points,allowed in (('floor',supports,ROCK),('clear',clear,('air',*ROCK)),('pocket',air,('air',)),('side',adjacency,BODY)):
            for j,b in enumerate(mask(points)):
                lines.append(check_box(b,allowed,f't{i}{kind}{j}','possible=false'));reads+=box_count(b)
        lines.append(f'if(possible)routeChoice={i};}}')
        routeWrite.append(f'if(routeChoice=={i}){{')
        for x,y,z in sorted(clear):routeWrite.append(f'block({x},{y},{z},"minecraft:air",true);')
        routeWrite.append('}');maxClear=max(maxClear,len(clear))
    lines.append('if(routeChoice<0)fail;')
    lines.extend(pierWrite)
    shutil.copytree(source,output);guard.mkdir()
    target=output/'structures/fantasy'/f'{ROOT}.tesf'
    original=target.read_bytes();assert hashlib.sha256(original).hexdigest()==source_sha
    gateWrite=''.join(f'block({x},{y},{z},"minecraft:air",true);\n' for x,y,z in sorted(GATE))
    target.write_bytes(('\n'.join(lines)+'\n').encode()+original+gateWrite.encode()+('\n'.join(routeWrite)+'\n').encode())
    feature=output/'features/fantasy/echo_labyrinths.yml'
    s=feature.read_text();assert s.count('min: ${meta.yml:bottom-y} + 58')==1
    feature.write_text(s.replace('min: ${meta.yml:bottom-y} + 58','min: ${meta.yml:bottom-y} + 71',1))
    (guard/'piers.tsv').write_text(''.join(f'{i}\t{y}\t{j}\t{x}\t{z}\t{width}\t{d}\n' for i,(y,slab,opts) in enumerate(groups) for j,(x,z,width,d) in enumerate(opts)))
    (guard/'slab_cells.tsv').write_text(''.join(f'{i}\t{x}\t{y}\t{z}\n' for i,(y,slab,opts) in enumerate(groups) for x,z in sorted(slab)))
    with (guard/'templates.tsv').open('w') as f:
        f.write('template\trole\tx\ty\tz\n')
        for i,(k,route,supports,clear,air,adjacency) in enumerate(ts):
            for role,points in [('support',supports),('clear',clear),('pocket',air),('side',adjacency),('goal',[route[-1]])]:
                for x,y,z in sorted(points):f.write(f'{i}\t{role}\t{x}\t{y}\t{z}\n')
    (guard/'shell.tsv').write_text(''.join(f'{x}\t{y}\t{z}\n' for x,y,z in sorted(shell|GATE)))
    maxPier=12*sum(max(o[2]**2 for o in opts) for _,_,opts in groups)
    maxWrites=len(cells)+maxPier+len(GATE)+maxClear
    maxReads=reads+maxPier+maxWrites # implicit native reads during block writes, safe upper bound
    digest,n=tree(output)
    result={'scope':'reusable dry cave body/connected pocket/bearing; not full production acceptance','base':base,'candidate':digest,'candidate_files':n,
            'authored_cells':len(cells),'shell_gate_cells':len(shell|GATE),'body_cuboids':len(body),'shell_cuboids':len(shellBoxes),
            'foundation':len(bottoms),'groups':len(groups),'candidate_pads':sum(len(o) for _,_,o in groups),
            'max_connected_path':max(x[3] for _,_,o in groups for x in o),'templates':len(ts),'template_sources':[list(t[0]) for t in ts],
            'max_added_piers':maxPier,'max_route_carve':maxClear,'max_writes':maxWrites,'max_reads':maxReads,'min_origin_offset':71,
            'script_sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
    (guard/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','proof','plan','pockets','output','guard'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.proof,a.plan,a.pockets,a.output,a.guard)
