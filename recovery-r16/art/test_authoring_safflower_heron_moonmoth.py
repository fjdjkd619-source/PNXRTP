#!/usr/bin/env python3
"""Reproduce the Safflower, Heron and Moonmoth author-only designs with exact source and cell pins."""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE.update({'yellow_terracotta':(191,142,58),'red_terracotta':(155,65,41),'green_terracotta':(88,105,63),'purple_terracotta':(116,86,138),'pink_terracotta':(198,132,142),'white_terracotta':(224,195,172),'white_stained_glass':(220,225,230),'pink_stained_glass':(210,160,197),'oxidized_copper':(80,151,117),'polished_diorite':(191,190,181),'stripped_birch_log':(235,213,167)})
from validate_source_profiles import git_blob_sha1

CASES={
    'safflower_court':('safflower_court',[117,53,101],147218,126431,24,60,'578147fd1b8f92b4a998377714f90eb85eb975d2','016fdb5d9bdda0503e6995ff16d50e14f9bc2f81649cc78c52a0f2bb9da0fe4a'),
    'gilded_heron_viaduct':('gilded_heron_viaduct',[107,58,23],31372,27141,12,0,'9086fb06b4e8b0e0a3947f06ba157a23340467ae','0f2c1d4808c03678ff6b598f7e044c773fab2f7b4d3e7783a26ffc4c950799da'),
    'moonmoth_hatchery':('moonmoth_hatchery',[55,45,53],37576,25542,10,0,'0174826bb34a9ef6b13ff82aedf3b783a5b5d6fb','d6fa70da97df7b7f8eb9b384505192c2f4a115c4131b7dedf11047eaf355ce7f'),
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
        if key=='safflower_court':
            wet=(-20,0,-7)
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
