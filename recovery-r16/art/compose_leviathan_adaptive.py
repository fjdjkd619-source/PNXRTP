#!/usr/bin/env python3
"""Separate bounded vertical-offset guard based on measured native fit sites.
Never excavate superstructure, only exact bottom footprints; all wet routes
and body preflight before any write. Preserve original authored geometry.
"""
import argparse,json,hashlib,re,shutil
from pathlib import Path
from architecture import Voxels,cuboids
from flagship_leviathan_cage import leviathan_cage,swim_audit,ROOT
from compose_flagship_leviathan_cage import GEO,WET,loops
from biomes.biome_art_recipe import tree

LOOSE=('sand','red_sand','gravel')
def compose(source,proof,out,report):
    manifest=json.loads((proof/'manifest.json').read_text())
    model=manifest['structures'][ROOT]
    if tree(source)!=(manifest['candidate_tree_sha256'],manifest['candidate_files']):raise ValueError('exact unguarded source required')
    if out.exists() or report.exists():raise ValueError('fresh candidate required')
    v=leviathan_cage();audit,wet=swim_audit(v);assert all(g['reachable'] for g in audit['goals'])
    body=(source/'structures/fantasy'/f'{ROOT}.tesf').read_text();assert hashlib.sha256(body.encode()).hexdigest()==model['script_sha256']
    bottom=Voxels(radius=v.radius,low=0,high=v.high)
    upper=Voxels(radius=v.radius,low=0,high=v.high)
    for x,y,z,_ in v.entries():
        (bottom if y==0 else upper).set(x,y,z,'stone')
    for x,y,z in wet:
        assert v.at(x,y,z)==0;upper.set(x,y,z,'stone')
    fboxes=cuboids(bottom);uboxes=cuboids(upper)
    def matches(name,items,flag):return ''.join(f'if({name}=="minecraft:{m}"){flag}=true;' for m in items)
    def check_water(i,x,y,z):
        n=f'w{i}';flag=f'wOk{i}'
        return f'if(fit){{str {n}=getBlock({x},{y}+trial,{z});bool {flag}=false;'+matches(n,WET,flag)+f'if(!{flag})fit=false;}}'
    def check_foot(i,x,z):
        name=f'f{i}';flag=f'fOk{i}';b=f'b{i}';loose=f'loose{i}';stable=f'stable{i}'
        return (f'if(fit){{str {name}=getBlock({x},trial,{z});bool {flag}=false;'+matches(name,WET+GEO+LOOSE,flag)
            +f'if(!{flag})fit=false;if(fit){{str {b}=getBlock({x},trial-1,{z});bool {loose}=false;'+matches(b,WET+LOOSE,loose)
            +f'if({loose}){{for(num d=2;d<=17;d=d+1){{{b}=getBlock({x},trial-d,{z});{loose}=false;'+matches(b,WET+LOOSE,loose)
            +f'if(!{loose})break;}}}}bool {stable}=false;'+matches(b,GEO,stable)+f'if(!{stable})fit=false;}}}}')
    def support(i,x,z):
        n=f'gap{i}';flag=f'fill{i}'
        return f'for(num d=1;d<=16;d=d+1){{str {n}=getBlock({x},lift-d,{z});bool {flag}=false;'+matches(n,WET+LOOSE,flag)+f'if(!{flag})break;block({x},lift-d,{z},"minecraft:prismarine_bricks",true);}}'
    lines=['// Measured native site-fit candidate: select lowest safe lift, no writes before complete preflight.',
           'num lift=0;bool selected=false;for(num trial=0;trial<=16;trial=trial+4){bool fit=true;',
           'str roofWater=getBlock(0,60+trial,0);if(roofWater!="minecraft:water"){if(roofWater!="minecraft:flowing_water")fit=false;}']
    lines.extend('if(fit){'+loops(b,lambda x,y,z,i=i:check_water(i,x,y,z))+'}' for i,b in enumerate(uboxes))
    lines.extend('if(fit){'+loops(b,lambda x,y,z,i=i:check_foot(i,x,z))+'}' for i,b in enumerate(fboxes))
    lines.append('if(fit){lift=trial;selected=true;break;}}if(!selected)fail;')
    lines.extend(loops(b,lambda x,y,z,i=i:support(i,x,z)) for i,b in enumerate(fboxes))
    displaced,n=re.subn(r'block\(([^,]+),([^,]+),([^,]+),',lambda m:f'block({m[1]},{m[2]}+lift,{m[3]},',body)
    assert n==model['cuboids'],(n,model['cuboids'])
    shutil.copytree(source,out);script=out/'structures/fantasy'/f'{ROOT}.tesf';script.write_text('\n'.join(lines)+'\n'+displaced)
    feature=out/'features/fantasy/leviathan_cages.yml';old=feature.read_text()
    minToken='min: ${meta.yml:bottom-y} + 8';assert old.count(minToken)==1
    feature.write_text(old.replace(minToken,'min: ${meta.yml:bottom-y} + 17'))
    new,count=tree(out);assert count==manifest['candidate_files']
    result={'scope':'separate adaptive wet preflight; exact shape and actors shifted vertically together; not active','base_tree_sha256':manifest['candidate_tree_sha256'],'candidate_tree_sha256':new,'files':count,'script_sha256':hashlib.sha256(script.read_bytes()).hexdigest(),'lifts':[0,4,8,12,16],'max_bearing_depth':16,'max_extra_support':model['surface_footing_columns']*16,'bounds_write':[-63,-16,-78,63,74,66],'bounds_read':[-63,-17,-78,63,76,66],'wet_clearance_reads_per_trial':model['wet_clearance_reads'],'footing_columns':model['surface_footing_columns'],'loose_only_in_bearing':list(LOOSE)}
    report.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','proof','out','report'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.proof,a.out,a.report)
