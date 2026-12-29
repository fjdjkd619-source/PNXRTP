#!/usr/bin/env python3
"""Reproduce the three contrasting architectural families: rock-cut desert city, Nordic timber, shell archive and independent canal lockworks with exact source and cell pins."""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE.update({'red_sandstone':(173,104,57),'orange_stained_glass':(229,135,44),'yellow_stained_glass':(218,180,76),'dark_oak_log':(83,57,38),'spruce_planks':(127,90,54),'pink_stained_glass':(211,144,177),'pink_terracotta':(155,84,91)})
from validate_source_profiles import git_blob_sha1

CASES={
    'emberwadi_cliff_city':('emberwadi_cliff_city',[132,67,81],149864,112392,21,149,'7bc154b2b8c7cf88a92cdb78774ed424a5441d18','6ed3089a3d1dcb1c98d92ead6d4e655641e2dc287523cb87e18fbc70cc6b3fb9'),
    'frosthollow_clan_hall':('frosthollow_clan_hall',[67,43,59],37749,29189,14,0,'c845ae0e46c29e4c0133becb0ed227bb4b92c143','9013cc45c0cb596cc1afc960e563c56b34156188faab0477892b38823c67b032'),
    'coralwake_tidal_archive':('coralwake_archive',[65,36,61],32564,26509,12,319,'2f519533c5dd9a746a95217c69c488424b94e680','39367cb7aa137e89b7a1ae0a52c8277775230a8416826bf0f8b766ed7e57874f'),
    'siltreed_canal_gateworks':('siltreed_gateworks',[75,43,82],58298,52807,18,832,'965e6587bd8a05c4f191eebccfeb6152f74d9bc8','20f7dc217bcd5ed60f8e44a3fbc10f0eeddf55fb75134c528b970ebd59939743'),
}

def generate(key,module):
    fun,dims,explicit,occupied,goals,water,blob,rowsha=CASES[key]
    v=getattr(module,fun)();clear=clear_supported_paths(v)
    assert clear['applied'] and not clear['failed'],clear
    geometry=check_geometry(v);routes=route_audit(v);r=metrics(v);r.update(geometry)
    assert r['dimensions']==dims and r['explicit_cells']==explicit and r['occupied_nonair']==occupied
    assert geometry['connected_components_6']==1 and geometry['water_cells']==water and geometry['exposed_below_or_horizontal_water_faces']==0
    assert len(routes['goals'])==goals and all(g['walkable'] and g['reachable'] for g in routes['goals'])
    for p in module.CHESTS:assert v.names[v.at(*p)]=='chest'
    rows=''.join(f'{x}\t{y}\t{z}\t{m}\n' for x,y,z,m in sorted(v.entries()))
    assert hashlib.sha256(rows.encode()).hexdigest()==rowsha
    r.update(routes=routes,clearance=clear,rows_sha256=rowsha)
    return v,rows,r

def main(output=None):
    if output is not None:output.mkdir(parents=True,exist_ok=False)
    for key in CASES:
        module=importlib.import_module('flagship_'+key)
        v,rows,r=generate(key,module);_,repeat,rr=generate(key,module)
        assert rows==repeat and rr['rows_sha256']==r['rows_sha256']
        blob=git_blob_sha1(Path(module.__file__).read_bytes());assert blob==CASES[key][-2]
        n=copy.deepcopy(v);n.set(-v.radius+1,v.high,-v.radius+1,'stone')
        try:check_geometry(n)
        except ValueError as exc:assert 'disconnected' in str(exc)
        else:raise AssertionError('disconnected negative accepted')
        if key in ('emberwadi_cliff_city','coralwake_tidal_archive','siltreed_canal_gateworks'):
            wet=(0,0,-19) if key=='emberwadi_cliff_city' else ((-6,0,-35) if key=='siltreed_canal_gateworks' else (-10,0,-21))
            leak=copy.deepcopy(v);assert leak.names[leak.at(*wet)]=='water'
            leak.set(wet[0],wet[1]-1,wet[2],'air')
            try:check_geometry(leak)
            except ValueError as exc:assert 'leaking' in str(exc)
            else:raise AssertionError('water breach negative accepted')
            r['water_breach_negative_rejected']=True
        r.update(source_blob_sha1=blob,negative_disconnected_rejected=True,scope='author-only. No TerraScript/native/client admission')
        if output is not None:
            out=output/module.ROOT;out.mkdir()
            with gzip.open(out/(module.ROOT+'.tsv.gz'),'wt') as f:f.write(rows)
            write_script(v,out/(module.ROOT+'.tesf'))
            render(v,out/(module.ROOT+'.png'));render(v,out/(module.ROOT+'-opposite.png'),angle=2)
            cut=copy.deepcopy(v);cut.a[:,cut.radius+1:,:]=0;render(cut,out/(module.ROOT+'-section.png'))
            cut=copy.deepcopy(v);cut.a[:,:,cut.radius+1:]=0;render(cut,out/(module.ROOT+'-orthogonal-section.png'))
            (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
        print('AUTHOR_RESULT',key,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(r['routes']['goals']),r['rows_sha256'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
