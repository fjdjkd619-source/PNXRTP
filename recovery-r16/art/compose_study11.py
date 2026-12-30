#!/usr/bin/env python3
"""Separate Study11 draft. Preserve coastal locator, rarity and all unrelated files."""
from pathlib import Path
import argparse,gzip,hashlib,json,shutil
import yaml
from architecture import write_script,metrics
from architecture_study11 import STUDY11
from compose_study09 import clear
from compose_natural_draft import check_geometry
from compose import full_bounds
from preview import route_audit,render
from biomes.biome_art_recipe import tree
BASE='8b48b53a28df4ca069df7c4320924ab3b8976353b093f524f2f1de4ab7072141'
def compose(source,output,proof,*,render_previews=True):
    if tree(source)!=(BASE,1591):raise ValueError('exact Study10 required')
    if output.exists() or proof.exists():raise ValueError('fresh destination required')
    shutil.copytree(source,output);proof.mkdir()
    records={};files={}
    for id,design in STUDY11.items():
        v=clear(design)();r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds;r['routes']=route_audit(v)
        assert all(g['reachable'] for g in r['routes']['goals'])
        rel=f'structures/fantasy/{id}.tesf';p=output/rel
        before=hashlib.sha256(p.read_bytes()).hexdigest();r['cuboids']=write_script(v,p)
        after=hashlib.sha256(p.read_bytes()).hexdigest();r['script_sha256']=after
        old=(source/rel).read_text()
        import re
        assert set(re.findall(r'"minecraft:([a-z0-9_]+)"',old))<=set(r['counts'])
        feature=source/'features/fantasy/tidal_clocks.yml'
        sea=yaml.safe_load((source/'meta.yml').read_text())['ocean-level']
        assert 'max: ${meta.yml:ocean-level} + 18' in feature.read_text() and sea+18+bounds[4]<=319
        with gzip.open(proof/f'{id}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
            for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
        if render_previews:
            render(v,proof/(id+'.png'));render(v,proof/(id+'-opposite.png'),angle=2)
        records[id]=r;files[rel]={'before':before,'after':after}
    actual={p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes()}
    assert actual==set(files)
    candidate,count=tree(output)
    result={'scope':'separate draft, authored study11, not natural placement/client acceptance','base_tree_sha256':BASE,'candidate_tree_sha256':candidate,'candidate_files':count,'files':files,'structures':records}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    (proof/'profiles.tsv').write_text(''.join(i+'\t'+'\t'.join(map(str,r['bounds_all_writes']))+'\t'+str(r['explicit_cells'])+'\n' for i,r in records.items()))
    print('STUDY11_DRAFT',candidate,count,[(i,r['dimensions'],r['explicit_cells']) for i,r in records.items()])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
