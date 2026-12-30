#!/usr/bin/env python3
"""Reproduce the Amber Span geometry proof; no native Terra/PNX claim."""
import argparse, copy, gzip, hashlib, json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render
from flagship_amber_span import amber_span,CHESTS,ROOT
from validate_source_profiles import git_blob_sha1

def generate():
    v=amber_span()
    clearance=clear_supported_paths(v)
    assert clearance['applied'] and not clearance['failed'],clearance
    geometry=check_geometry(v)
    routes=route_audit(v)
    assert all(g['walkable'] and g['reachable'] for g in routes['goals'])
    assert len(routes['goals'])==15
    for pos in CHESTS:
        assert v.names[v.at(*pos)]=='chest'
    r=metrics(v);r.update(geometry)
    assert r['dimensions']==[109,55,39] and r['explicit_cells']==45854 and r['occupied_nonair']==33286
    rows=''.join(f'{x}\t{y}\t{z}\t{m}\n' for x,y,z,m in sorted(v.entries()))
    r.update(routes=routes,clearance=clearance,rows_sha256=hashlib.sha256(rows.encode()).hexdigest())
    assert r['rows_sha256']=='328bf8b96b1e586479fd8cb3fb6576c6b491788e61c26ae002e63952df98a0bb'
    return v,rows,r

def main(output=None):
    v,rows,r=generate()
    # Independent authoring repeat must agree on every authored block.
    _,repeat,rr=generate()
    assert rows==repeat and rr['rows_sha256']==r['rows_sha256']
    # Negative: add one isolated solid and check the connectivity audit
    # actually rejects the mutated model.
    broken=copy.deepcopy(v);broken.set(-60,40,-60,'stone')
    try:check_geometry(broken)
    except ValueError as exc:assert 'disconnected' in str(exc)
    else:raise AssertionError('disconnected negative control accepted')
    r['negative_disconnected_rejected']=True
    r['scope']='unregistered author-only geometry; no compiled pack/native acceptance'
    r['source_blob_sha1']=git_blob_sha1(Path(__file__).with_name('flagship_amber_span.py').read_bytes())
    assert r['source_blob_sha1']=='271990d9d5ea4422c4eabeefcc924ac39f96a29a'
    if output is not None:
        output.mkdir(parents=True,exist_ok=False)
        with gzip.open(output/(ROOT+'.tsv.gz'),'wt') as f:f.write(rows)
        write_script(v,output/(ROOT+'.tesf'))
        render(v,output/(ROOT+'.png'));render(v,output/(ROOT+'-opposite.png'),angle=2)
        cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,output/(ROOT+'-cutaway.png'))
        (output/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
    print('AMBER_SPAN_AUTHOR_RESULT',json.dumps({'dimensions':r['dimensions'],'explicit_cells':r['explicit_cells'],'occupied':r['occupied_nonair'],'routes':len(r['routes']['goals']),'rows_sha256':r['rows_sha256'],'negative':True}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
