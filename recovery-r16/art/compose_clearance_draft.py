#!/usr/bin/env python3
"""Separate bounded approach-clearance draft, no main composition change."""
import argparse,gzip,hashlib,json,shutil
from pathlib import Path
from architecture import write_script,metrics
from architecture_study08 import STUDY08
from terrain_clearance import clear_supported_paths
from compose import full_bounds
from preview import route_audit
from biomes.biome_art_recipe import tree
BASE='d3ab7b2901b8b768e118d6307e48ecda07f21add8b912e4a25cc2cb68043824f'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compose(src,out,proof):
    if tree(src)!=(BASE,1591) or out.exists() or proof.exists():raise ValueError('exact baseline and new destinations required')
    shutil.copytree(src,out); proof.mkdir()
    records={};files={};total=0
    for root,fn in STUDY08.items():
        v=fn(); before=metrics(v); bounds=full_bounds(v)
        q=clear_supported_paths(v)
        if not q['applied']:raise AssertionError(root+' missing authored supported route')
        after=metrics(v);assert before['occupied_nonair']==after['occupied_nonair'] and full_bounds(v)==bounds
        p=out/'structures/fantasy'/f'{root}.tesf';old=sha(p);cuboids=write_script(v,p)
        after.update(bounds_all_writes=bounds,cuboids=cuboids,routes=route_audit(v),clearance=q,script_sha256=sha(p))
        if not all(g['reachable'] for g in after['routes']['goals']):raise AssertionError('proxy route regress')
        files[p.relative_to(out).as_posix()]={'before':old,'after':sha(p)}
        with gzip.open(proof/f'{root}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
            for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
        records[root]=after;total+=q['added']
    changed={p.relative_to(src).as_posix() for p in src.rglob('*') if p.is_file() and sha(p)!=sha(out/p.relative_to(src))}
    if changed!={p for p,v in files.items() if v['before']!=v['after']} or len(changed)!=4 or total!=999:raise AssertionError('unexpected draft delta')
    candidate,count=tree(out);result={'scope':'separate draft, authored supported route clearance only; no foundation/terrain acceptance','base_tree_sha256':BASE,'candidate_tree_sha256':candidate,'candidate_files':count,'structures':records,'files':files,'new_explicit_air':total}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    (proof/'profiles.tsv').write_text(''.join(i+'\t'+'\t'.join(map(str,r['bounds_all_writes']))+'\t'+str(r['explicit_cells'])+'\n' for i,r in records.items()))
    print(candidate,count,total)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('proof',type=Path);a=p.parse_args();compose(a.source,a.output,a.proof)
