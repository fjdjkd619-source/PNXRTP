#!/usr/bin/env python3
"""Exact author geometry proof for Mirrorwater; no native registration claim."""
import argparse,copy,gzip,hashlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render
from flagship_mirrorwater_abbey import mirrorwater_abbey,CHESTS,ROOT
from validate_source_profiles import git_blob_sha1

def generate():
    v=mirrorwater_abbey();clearance=clear_supported_paths(v)
    assert clearance['applied'] and not clearance['failed'],clearance
    geometry=check_geometry(v);routes=route_audit(v)
    assert len(routes['goals'])==15 and all(g['walkable'] and g['reachable'] for g in routes['goals'])
    for pos in CHESTS:assert v.names[v.at(*pos)]=='chest'
    r=metrics(v);r.update(geometry)
    assert r['dimensions']==[95,61,95] and r['explicit_cells']==116294 and r['occupied_nonair']==68355
    assert r['water_cells']==313 and r['exposed_below_or_horizontal_water_faces']==0
    rows=''.join(f'{x}\t{y}\t{z}\t{m}\n' for x,y,z,m in sorted(v.entries()))
    r.update(routes=routes,clearance=clearance,rows_sha256=hashlib.sha256(rows.encode()).hexdigest())
    assert r['rows_sha256']=='a62d3958afe564b39385f3be8df0ba7022145fbc7be9943b87d77f851e41458a'
    return v,rows,r

def main(output=None):
    v,rows,r=generate();_,repeat,rr=generate()
    assert rows==repeat and r['rows_sha256']==rr['rows_sha256']
    broken=copy.deepcopy(v);broken.set(-64,69,-64,'stone')
    try:check_geometry(broken)
    except ValueError as exc:assert 'disconnected' in str(exc)
    else:raise AssertionError('disconnected negative accepted')
    leaking=copy.deepcopy(v);assert leaking.names[leaking.at(-5,-10,-6)]=='water'
    leaking.set(-5,-11,-6,'air')
    try:check_geometry(leaking)
    except ValueError as exc:assert 'leaking' in str(exc),exc
    else:raise AssertionError('leaking negative accepted')
    r.update(negative_disconnected_rejected=True,negative_water_leak_rejected=True,scope='unregistered author-only geometry; no compiled pack/native acceptance')
    r['source_blob_sha1']=git_blob_sha1(Path(__file__).with_name('flagship_mirrorwater_abbey.py').read_bytes())
    assert r['source_blob_sha1']=='ee269fc97ee9e13ae161a2d3b63ca6a1f0709ffc'
    if output is not None:
        output.mkdir(parents=True,exist_ok=False)
        with gzip.open(output/(ROOT+'.tsv.gz'),'wt') as f:f.write(rows)
        write_script(v,output/(ROOT+'.tesf'))
        render(v,output/(ROOT+'.png'));render(v,output/(ROOT+'-opposite.png'),angle=2)
        cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,output/(ROOT+'-cutaway.png'))
        underground=copy.deepcopy(v);underground.a[0-underground.low:,:,:]=0;render(underground,output/(ROOT+'-cistern.png'))
        (output/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
    print('MIRRORWATER_AUTHOR_RESULT',json.dumps({'dimensions':r['dimensions'],'explicit_cells':r['explicit_cells'],'occupied':r['occupied_nonair'],'routes':len(r['routes']['goals']),'water_cells':r['water_cells'],'rows_sha256':r['rows_sha256'],'negative_controls':2}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
