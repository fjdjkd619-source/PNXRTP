#!/usr/bin/env python3
"""Build a separate natural landmark draft; never modify the accepted art composition."""
import argparse, gzip, hashlib, json, shutil, re
from pathlib import Path
import numpy as np
import yaml
from architecture import write_script, metrics
from natural_designs import NATURAL_DESIGNS
from biomes.biome_art_recipe import tree
from preview import render
from preview_natural import PALETTE  # extends approximate colors; no external textures

BASE='1c321b925ce9796fc46eb5bcfc1bb224752f5b6ada6a0d54b8522c351dc7ad63'
FEATURES={'fantasy_elder_tree':'elder_tree','fantasy_floating_island_small':'floating_islands_small'}

def check_geometry(v):
    solid={(x,y,z) for x,y,z,m in v.entries() if m!='air'}
    if not solid:raise ValueError('empty natural draft')
    todo=set(solid);largest=0;components=0
    steps=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
    while todo:
        start=todo.pop();frontier=[start];size=1;components+=1
        while frontier:
            x,y,z=frontier.pop()
            for dx,dy,dz in steps:
                q=(x+dx,y+dy,z+dz)
                if q in todo:todo.remove(q);frontier.append(q);size+=1
        largest=max(largest,size)
    if components!=1:raise ValueError(f'disconnected natural draft {components}')
    water={(x,y,z) for x,y,z,m in v.entries() if m=='water'}
    # Water must be contained laterally and underneath, open sky permitted.
    exposed=sum((x+dx,y+dy,z+dz) not in solid for x,y,z in water for dx,dy,dz in ((1,0,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)))
    if exposed:raise ValueError(f'leaking natural draft water faces {exposed}')
    return {'connected_components_6':components,'largest_component':largest,'water_cells':len(water),'exposed_below_or_horizontal_water_faces':exposed}

def compose(source,output,proof):
    if tree(source)!=(BASE,1591):raise ValueError('wrong routed art base')
    if output.exists() or proof.exists():raise ValueError('destination already exists')
    shutil.copytree(source,output);proof.mkdir();records={}
    for id,design in NATURAL_DESIGNS.items():
        v=design();r=metrics(v);r.update(check_geometry(v));bounds=r['bounds_nonair'];script=output/'structures/fantasy'/f'{id}.tesf';r['cuboids']=write_script(v,script);r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest()
        feature=output/'features/fantasy'/f'{FEATURES[id]}.yml';text=feature.read_text();old=yaml.safe_load(text);cap=319-bounds[4]
        if id=='fantasy_elder_tree':
            target='        max: 245';assert text.count(target)==1
            newcap=min(245,cap);text=text.replace(target,'        max: '+str(newcap));feature.write_text(text)
            assert yaml.safe_load(text)['locator']['locators'][0]['range']['max']==newcap
        else:
            newcap=245;assert old['locator']['height']['max']==newcap and newcap<=cap
        r['maximum_origin_y']=newcap;r['world_max_y']=newcap+bounds[4]
        with gzip.open(proof/f'{id}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
            for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
        render(v,proof/(id+'.png'));render(v,proof/(id+'-opposite.png'),angle=2)
        records[id]=r
    candidate,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==sorted(['structures/fantasy/fantasy_elder_tree.tesf','structures/fantasy/fantasy_floating_island_small.tesf','features/fantasy/elder_tree.yml'])
    result={'scope':'separate natural draft, not accepted or integrated; geometry and water confinement only','base_tree_sha256':BASE,'candidate_tree_sha256':candidate,'candidate_files':count,'delta':delta,'structures':records}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    (proof/'profiles.tsv').write_text(''.join(i+'\t'+'\t'.join(map(str,r['bounds_nonair']))+'\t'+str(r['explicit_cells'])+'\n' for i,r in records.items()))
    print(candidate,[(i,r['dimensions'],r['explicit_cells'],r['world_max_y'],r['water_cells']) for i,r in records.items()])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
