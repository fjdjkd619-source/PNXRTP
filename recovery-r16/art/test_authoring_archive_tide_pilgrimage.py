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
    'vesper_loom_archive':([100,77,63],104748,73552,13,'ad3c8ebe95053c37923a39d4f8d77d83eba6a9e8'),
    'sable_tide_sanctuary':([86,61,68],91331,48228,11,'41ee675c11b69581b5ec75fb47305bf2d2d04ff6'),
    'sunscar_pilgrimage':([81,73,94],159403,75802,10,'f8c09995c65f8c85577e4a9f9e978adaaa7756fc'),
}

def generate(key,module):
    v=getattr(module,key)();clear=clear_supported_paths(v)
    assert clear['applied'] and not clear['failed'],clear
    geometry=check_geometry(v);routes=route_audit(v);r=metrics(v);r.update(geometry)
    dims,explicit,occupied,goals,blob=CASES[key]
    assert r['dimensions']==dims and r['explicit_cells']==explicit and r['occupied_nonair']==occupied
    assert len(routes['goals'])==goals and all(g['walkable'] and g['reachable'] for g in routes['goals'])
    for p in module.CHESTS:assert v.names[v.at(*p)]=='chest'
    if key=='sable_tide_sanctuary':assert r['water_cells']==148 and r['exposed_below_or_horizontal_water_faces']==0
    if key=='sunscar_pilgrimage':assert r['water_cells']==161 and r['exposed_below_or_horizontal_water_faces']==0
    rows=''.join(f'{x}\t{y}\t{z}\t{m}\n' for x,y,z,m in sorted(v.entries()))
    r.update(routes=routes,clearance=clear,rows_sha256=hashlib.sha256(rows.encode()).hexdigest())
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
        if key in ('sable_tide_sanctuary','sunscar_pilgrimage'):
            x,z=(2,0) if key=='sable_tide_sanctuary' else (24,28)
            leak=copy.deepcopy(v);assert leak.names[leak.at(x,1,z)]=='water'
            leak.set(x,0,z,'air')
            try:check_geometry(leak)
            except ValueError as exc:assert 'leaking' in str(exc),exc
            else:raise AssertionError('leaking negative accepted')
            r['negative_water_leak_rejected']=True
        r.update(negative_disconnected_rejected=True,source_blob_sha1=blob,scope='unregistered author-only geometry; no compiled pack/native acceptance')
        if output is not None:
            out=output/module.ROOT;out.mkdir()
            with gzip.open(out/(module.ROOT+'.tsv.gz'),'wt') as f:f.write(rows)
            write_script(v,out/(module.ROOT+'.tesf'))
            render(v,out/(module.ROOT+'.png'));render(v,out/(module.ROOT+'-opposite.png'),angle=2)
            cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,out/(module.ROOT+'-cutaway.png'))
            if key=='sable_tide_sanctuary':
                deck=copy.deepcopy(v);deck.a[12-v.low:,:,:]=0;render(deck,out/(module.ROOT+'-pressure-interior.png'))
            (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
        print('AUTHOR_RESULT',key,json.dumps({'dimensions':r['dimensions'],'explicit_cells':r['explicit_cells'],'occupied':r['occupied_nonair'],'routes':len(r['routes']['goals']),'rows_sha256':r['rows_sha256'],'negative_controls':1}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
