#!/usr/bin/env python3
"""Repeatable author geometry acceptance for three independent new concepts.
No TerraScript/native/client/feature registration claim.
"""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE.update({'dark_oak_log':(83,57,38),'stripped_dark_oak_log':(127,90,54),'oak_leaves':(88,136,68),'azalea_leaves':(74,131,75),'flowering_azalea_leaves':(111,153,87),'blackstone':(45,42,49),'basalt':(75,72,82),'iron_block':(190,190,195),'glowstone':(242,192,87),'magma_block':(181,74,25),'orange_stained_glass':(240,140,51),'red_stained_glass':(180,65,57)})
from validate_source_profiles import git_blob_sha1

CASES={
    'hollow_star_abyss':([123,97,121],452566,168803,25,'7ee988ed539b559ac650b233d60ec1a11bb53ba8'),
    'everbloom_city':([175,168,156],322401,268744,44,'cbac000a4b49c0eae0e7f79292d11dec4a5317fe'),
    'worldheart_forge':([109,112,119],179086,139759,27,'447a33c5e9ebae78741fef2368a3645a716d3ef4'),
    'worldheart_suspended':([109,127,119],191754,151667,29,'ab99c529fbc831c45097d793547c3decb29074d0'),
}
FUNCTIONS={'hollow_star_abyss':'abyss','everbloom_city':'arbor_city','worldheart_forge':'worldheart_forge','worldheart_suspended':'suspended_worldheart'}

def generate(key,module):
    v=getattr(module,FUNCTIONS[key])();clear=clear_supported_paths(v)
    assert clear['applied'] and not clear['failed'],clear
    geometry=check_geometry(v);routes=route_audit(v);r=metrics(v);r.update(geometry)
    dims,explicit,occupied,goals,blob=CASES[key]
    assert r['dimensions']==dims and r['explicit_cells']==explicit and r['occupied_nonair']==occupied
    assert len(routes['goals'])==goals and all(g['walkable'] and g['reachable'] for g in routes['goals'])
    for p in module.CHESTS:assert v.names[v.at(*p)]=='chest'
    if key in ('worldheart_forge','worldheart_suspended'):assert r['water_cells']==13 and r['exposed_below_or_horizontal_water_faces']==0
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
        if key in ('worldheart_forge','worldheart_suspended'):
            y=1 if key=='worldheart_forge' else 29
            leak=copy.deepcopy(v);assert leak.names[leak.at(28,y,29)]=='water'
            leak.set(28,y-1,29,'air')
            try:check_geometry(leak)
            except ValueError as exc:assert 'leaking' in str(exc),exc
            else:raise AssertionError('leaking negative accepted')
            r['negative_water_leak_rejected']=True
        r.update(negative_disconnected_rejected=True,source_blob_sha1=blob,scope='unregistered author-only geometry; no compiled pack/native acceptance')
        if output is not None:
            root=getattr(module,'ROOT','fantasy_worldheart_suspended_forge' if key=='worldheart_suspended' else 'fantasy_basalt_furnace')
            out=output/root;out.mkdir()
            with gzip.open(out/(root+'.tsv.gz'),'wt') as f:f.write(rows)
            write_script(v,out/(root+'.tesf'))
            render(v,out/(root+'.png'));render(v,out/(root+'-opposite.png'),angle=2)
            cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,out/(root+'-cutaway.png'))
            if key=='hollow_star_abyss':
                for low,high,tag in ((0,v.high+1,'entry'),(-16,-8,'middle'),(-32,-24,'deep'),(-57,-33,'abyss')):
                    deck=copy.deepcopy(v);deck.a[:low-v.low,:,:]=0;deck.a[high-v.low:,:,:]=0
                    render(deck,out/(root+'-'+tag+'.png'))
            (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
        print('AUTHOR_RESULT',key,json.dumps({'dimensions':r['dimensions'],'explicit_cells':r['explicit_cells'],'occupied':r['occupied_nonair'],'routes':len(r['routes']['goals']),'rows_sha256':r['rows_sha256'],'negative_controls':1}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
