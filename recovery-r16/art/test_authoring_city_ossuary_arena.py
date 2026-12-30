#!/usr/bin/env python3
"""Reproduce the three new author-only structures: alpine town, ossuary and arena with exact source and cell pins."""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE.update({'orange_stained_glass':(220,137,68),'red_terracotta':(155,65,41),'spruce_planks':(115,82,53),'stripped_spruce_log':(155,113,70),'spruce_leaves':(54,85,62),'oxidized_copper':(80,151,117)})
PALETTE.update({'spruce_planks':(115,82,53),'stripped_spruce_log':(155,113,70),'spruce_leaves':(54,85,62),'oxidized_copper':(80,151,117),'bone_block':(225,219,196),'tuff':(117,125,109)})
from validate_source_profiles import git_blob_sha1

CASES={
    'rimepass_cliff_town':('rimepass_cliff_town',[128,69,81],222169,182167,28,207,'b4c38d29d2568e7d52efdb4bab9cdc188ed3675c','e515c6e44308ace0ed7af809d62e6220b7185aba4572588923ef4a061e0db4a0'),
    'wyrmjaw_ossuary':('wyrmjaw_ossuary',[65,66,60],69867,57120,16,18,'c02f0f7b1a0404f27e29a5637c991ee0cbca2c61','13549407b3a08c2e8043696ee11770ebc365efe868d17a4044b19de4bdda49d0'),
    'sunring_trials':('sunring_trials',[75,56,76],80143,71628,18,0,'01a8b7afff11647031863d95c3eddb385e099758','b0b93a3b8bb5d4d478e1f55c4009cd8c1e6d2a668f567641d565794f8e738688'),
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
        if key in ('wyrmjaw_ossuary','rimepass_cliff_town'):
            wet=(9,-21,26) if key=='wyrmjaw_ossuary' else (8,-1,0)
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
