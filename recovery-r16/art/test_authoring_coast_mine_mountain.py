#!/usr/bin/env python3
"""Repeatable author geometry acceptance for three independent new concepts.
No TerraScript/native/client/feature registration claim.
"""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render
from validate_source_profiles import git_blob_sha1

CASES={
    'pearlbreak_shipyard':([79,55,78],85424,65232,14,'577bbc47b6d05d844d4c71dfa0ecc6b169296ba1'),
    'deepglass_mine_exchange':([79,77,78],209313,82410,16,'7e3a1c64dc5b5acabf7b92e203443f03b921b88a'),
    'cloudbarley_pass':([114,60,84],112514,89657,18,'d965f1b861b83b880f42648c2f55dae4bac7325f'),
}
def generate(key,module):
    v=getattr(module,key)();clear=clear_supported_paths(v)
    assert clear['applied'] and not clear['failed'],clear
    geometry=check_geometry(v);routes=route_audit(v);r=metrics(v);r.update(geometry)
    dims,explicit,occupied,goals,blob=CASES[key]
    assert r['dimensions']==dims and r['explicit_cells']==explicit and r['occupied_nonair']==occupied
    assert len(routes['goals'])==goals and all(g['walkable'] and g['reachable'] for g in routes['goals'])
    for p in module.CHESTS:assert v.names[v.at(*p)]=='chest'
    rows=''.join(f'{x}\t{y}\t{z}\t{m}\n' for x,y,z,m in sorted(v.entries()))
    r.update(routes=routes,clearance=clear,rows_sha256=hashlib.sha256(rows.encode()).hexdigest())
    if key=='deepglass_mine_exchange':assert r['rows_sha256']=='d20ef87c910444979f4f8b376d52341a4c3d9bf583e4004e6eb211ae9ce68105'
    if key=='cloudbarley_pass':assert r['rows_sha256']=='db3894c6045207787648c093552333586b885f2f702b121903ce2466509c4749'
    return v,rows,r

def main(output=None):
    if output is not None:output.mkdir(parents=True,exist_ok=False)
    for key in CASES:
        module=importlib.import_module('flagship_'+key)
        v,rows,r=generate(key,module);_,repeat,rr=generate(key,module)
        assert rows==repeat and r['rows_sha256']==rr['rows_sha256']
        blob=git_blob_sha1(Path(module.__file__).read_bytes());assert blob==CASES[key][-1]
        broken=copy.deepcopy(v);broken.set(-v.radius+1,v.high,-v.radius+1,'stone')
        try:check_geometry(broken)
        except ValueError as exc:assert 'disconnected' in str(exc)
        else:raise AssertionError('disconnected negative accepted')
        r.update(negative_disconnected_rejected=True,source_blob_sha1=blob,scope='unregistered author-only geometry; no compiled pack/native acceptance')
        if output is not None:
            out=output/module.ROOT;out.mkdir()
            with gzip.open(out/(module.ROOT+'.tsv.gz'),'wt') as f:f.write(rows)
            write_script(v,out/(module.ROOT+'.tesf'))
            render(v,out/(module.ROOT+'.png'));render(v,out/(module.ROOT+'-opposite.png'),angle=2)
            cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,out/(module.ROOT+'-cutaway.png'))
            if key=='deepglass_mine_exchange':
                for low,high,tag in ((0,v.high+1,'surface'),(-12,-3,'payroll'),(-22,-13,'assay'),(-32,-23,'memorial')):
                    deck=copy.deepcopy(v);deck.a[:low-v.low,:,:]=0;deck.a[high-v.low:,:,:]=0
                    render(deck,out/(module.ROOT+'-'+tag+'.png'))
            elif key=='pearlbreak_shipyard':
                deck=copy.deepcopy(v);deck.a[8-v.low:,:,:]=0;render(deck,out/(module.ROOT+'-vessel-deck.png'))
            (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
        print('AUTHOR_RESULT',key,json.dumps({'dimensions':r['dimensions'],'explicit_cells':r['explicit_cells'],'occupied':r['occupied_nonair'],'routes':len(r['routes']['goals']),'rows_sha256':r['rows_sha256'],'negative_controls':1}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
