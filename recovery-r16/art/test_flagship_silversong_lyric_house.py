#!/usr/bin/env python3
"""Exact Silversong author geometry proof; no native registration claim."""
import argparse,copy,gzip,hashlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render
from flagship_silversong_lyric_house import silversong_lyric_house,CHESTS,ROOT
from validate_source_profiles import git_blob_sha1

def generate():
    v=silversong_lyric_house();clearance=clear_supported_paths(v)
    assert clearance['applied'] and not clearance['failed'],clearance
    geometry=check_geometry(v);routes=route_audit(v)
    assert len(routes['goals'])==15 and all(g['walkable'] and g['reachable'] for g in routes['goals'])
    for pos in CHESTS:assert v.names[v.at(*pos)]=='chest'
    r=metrics(v);r.update(geometry)
    assert r['dimensions']==[100,78,75] and r['explicit_cells']==170912 and r['occupied_nonair']==81008
    rows=''.join(f'{x}\t{y}\t{z}\t{m}\n' for x,y,z,m in sorted(v.entries()))
    r.update(routes=routes,clearance=clearance,rows_sha256=hashlib.sha256(rows.encode()).hexdigest())
    assert r['rows_sha256']=='8c7df4dd6ba17279bf3eae61ce122ed85aca48d930667978856a9ad32aacc5b8'
    return v,rows,r

def main(output=None):
    v,rows,r=generate();_,repeat,rr=generate()
    assert rows==repeat and r['rows_sha256']==rr['rows_sha256']
    broken=copy.deepcopy(v);broken.set(-60,69,-60,'stone')
    try:check_geometry(broken)
    except ValueError as exc:assert 'disconnected' in str(exc)
    else:raise AssertionError('disconnected negative accepted')
    r.update(negative_disconnected_rejected=True,scope='unregistered author-only geometry; no compiled pack/native acceptance')
    r['source_blob_sha1']=git_blob_sha1(Path(__file__).with_name('flagship_silversong_lyric_house.py').read_bytes())
    assert r['source_blob_sha1']=='93d9ebdc58628e07811ca0947d94892d62a4fb7e'
    if output is not None:
        output.mkdir(parents=True,exist_ok=False)
        with gzip.open(output/(ROOT+'.tsv.gz'),'wt') as f:f.write(rows)
        write_script(v,output/(ROOT+'.tesf'))
        render(v,output/(ROOT+'.png'));render(v,output/(ROOT+'-opposite.png'),angle=2)
        cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,output/(ROOT+'-cutaway.png'))
        auditorium=copy.deepcopy(v);auditorium.a[24-auditorium.low:,:,:]=0;render(auditorium,output/(ROOT+'-auditorium.png'))
        (output/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
    print('SILVERSONG_AUTHOR_RESULT',json.dumps({'dimensions':r['dimensions'],'explicit_cells':r['explicit_cells'],'occupied':r['occupied_nonair'],'routes':len(r['routes']['goals']),'rows_sha256':r['rows_sha256'],'negative_controls':1}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
