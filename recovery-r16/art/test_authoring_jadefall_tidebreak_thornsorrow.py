#!/usr/bin/env python3
"""Reproduce the three author-only structures: ancient ruins, maritime harbour and derelict gaol with exact source and cell pins."""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE.update({'packed_mud':(137,106,82),'mossy_stone_bricks':(107,128,100),'dark_oak_log':(83,57,38),'spruce_planks':(127,90,54),'white_terracotta':(218,190,175),'blackstone':(45,42,49),'tuff':(100,111,101),'iron_bars':(115,120,125)})
from validate_source_profiles import git_blob_sha1

CASES={
    'jadefall_ruins':('jadefall_ruins',[102,45,97],69863,64104,18,162,'ac1572d73ddedd3700952db1602c44ab0c10de95','04240e146aeb08806e29f91288cc032c8dafa1dd011d744f85beecd90f50deb6'),
    'tidebreak_harbour':('tidebreak_harbour',[98,56,73],53978,47430,25,2256,'502982d9c3e6b4af18b681acc7d768d0d4f59004','5497516a9b48aa8411fff75c41b01f3113e073b2f80b4cba302e1bbb83eb1340'),
    'thornsorrow_gaol':('thornsorrow_gaol',[70,30,61],44285,32149,14,0,'470c8646a8a7f03297bc293a73168304d3b0223a','27eedb4090955c87827be8d1127f974bca534f7be00f1c67ee83e93525386077'),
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
    for p in module.SPAWNERS:assert v.names[v.at(*p)]=='mob_spawner'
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
        if key in ('jadefall_ruins','tidebreak_harbour'):
            wet=(-16,0,-25) if key=='jadefall_ruins' else (-40,0,-13)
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
