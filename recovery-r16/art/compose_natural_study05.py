#!/usr/bin/env python3
"""Four natural landmarks from exact current art; separate draft, not production."""
import argparse,gzip,hashlib,json,shutil,re
from pathlib import Path
import numpy as np
from scipy.ndimage import label
import yaml
from architecture import write_script,metrics
from natural_designs import NATURAL_DESIGNS as OLD
from natural_designs_study05 import NATURAL_STUDY05
from biomes.biome_art_recipe import tree
from preview import render
from preview_natural import PALETTE

BASE='c0137703b8f87ffe0780d5573cc5c364471ac697633e19dbd7dda659687c296c'
DESIGNS={**OLD,**NATURAL_STUDY05}
FEATURES={'fantasy_elder_tree':'elder_tree','fantasy_floating_island_small':'floating_islands_small','fantasy_floating_island':'floating_islands','fantasy_floating_island_giant':'floating_islands_giant'}

def check_fast(v):
    solid=v.a>1
    labels,n=label(solid);counts=np.bincount(labels.ravel())[1:]
    if n!=1:raise ValueError(f'disconnected {n}, sizes={sorted(counts,reverse=True)[:8]}')
    water=v.a==v.ids.get('water',-1)
    # Pad the actual voxel array, check only side/bottom water faces.
    padded=np.pad(solid,1,constant_values=False)
    exposed=0
    for dy,dz,dx in ((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
        neigh=padded[1+dy:1+dy+solid.shape[0],1+dz:1+dz+solid.shape[1],1+dx:1+dx+solid.shape[2]]
        exposed+=int(np.sum(water & ~neigh))
    if exposed:raise ValueError(f'leaking water faces {exposed}')
    return {'connected_components_6':int(n),'largest_component':int(counts.max()),'water_cells':int(water.sum()),'exposed_below_or_horizontal_water_faces':exposed}

def compose(source,output,proof):
    if tree(source)!=(BASE,1591):raise ValueError('wrong routed art base')
    if output.exists() or proof.exists():raise ValueError('destination already exists')
    shutil.copytree(source,output);proof.mkdir();records={}
    for id,design in DESIGNS.items():
        v=design();r=metrics(v);r.update(check_fast(v));bounds=r['bounds_nonair']
        if r['explicit_cells']>2_000_000:raise ValueError('guard budget exceeded')
        script=output/'structures/fantasy'/f'{id}.tesf';r['cuboids']=write_script(v,script);r['script_sha256']=hashlib.sha256(script.read_bytes()).hexdigest()
        feature=output/'features/fantasy'/f'{FEATURES[id]}.yml';text=feature.read_text();old=yaml.safe_load(text);cap=319-bounds[4]
        if id=='fantasy_elder_tree':
            target='        max: 245';assert text.count(target)==1
            newcap=min(245,cap);text=text.replace(target,'        max: '+str(newcap));feature.write_text(text)
        else:
            oldcap=old['locator']['height']['max'];newcap=min(oldcap,cap)
            if newcap<153:raise ValueError('no altitude range')
            if newcap!=oldcap:feature.write_text(text.replace('    max: '+str(oldcap),'    max: '+str(newcap)))
        r['maximum_origin_y']=newcap;r['world_max_y']=newcap+bounds[4]
        with gzip.open(proof/f'{id}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
            for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
        # Real voxel preview; giant may be expensive but is explicitly a geometry render.
        render(v,proof/(id+'.png'));render(v,proof/(id+'-opposite.png'),angle=2)
        records[id]=r;print(id,r['dimensions'],r['explicit_cells'],r['water_cells'],flush=True)
    candidate,count=tree(output)
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    allowed={f'structures/fantasy/{i}.tesf' for i in DESIGNS}|{f'features/fantasy/{i}.yml' for i in FEATURES.values()}
    assert set(delta)<=allowed
    result={'scope':'separate natural draft, not accepted or integrated; geometry and water confinement only','base_tree_sha256':BASE,'candidate_tree_sha256':candidate,'candidate_files':count,'delta':delta,'structures':records}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    (proof/'profiles.tsv').write_text(''.join(i+'\t'+'\t'.join(map(str,r['bounds_nonair']))+'\t'+str(r['explicit_cells'])+'\n' for i,r in records.items()))
    print(candidate,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
