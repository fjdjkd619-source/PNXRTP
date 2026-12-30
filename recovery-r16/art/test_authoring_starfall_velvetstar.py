#!/usr/bin/env python3
"""Reproduce the three author-only structures: Starfall Shard Sanctuary and Velvetstar Marionette Theatre with exact source and cell pins."""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE.update({'blackstone':(45,42,49),'tuff':(100,111,101),'orange_stained_glass':(229,135,44),'red_stained_glass':(180,48,57),'pink_terracotta':(155,84,91),'cherry_planks':(222,171,167),'cherry_leaves':(235,159,187)})
PALETTE.update({'cyan_stained_glass':(85,191,190),'orange_stained_glass':(221,156,56),'pink_stained_glass':(211,144,177)})
PALETTE.update({'spruce_planks':(115,77,43),'light_blue_stained_glass':(134,191,215)})
PALETTE.update({'purple_stained_glass':(128,70,169),'purple_terracotta':(107,67,103),'crimson_planks':(115,43,69),'red_nether_brick':(100,31,37),'obsidian':(30,18,42)})
from validate_source_profiles import git_blob_sha1

CASES={
    'starfall_shard_sanctuary':('starfall_shard_sanctuary',[79,63,71],53724,48427,15,303,'7e914b4b3ae5697e07c776676ed8a9517f260df8','16515a6c6a94462dce8c411f5e835b9266278c5322a7c2738ab1d5d16066954e'),
    'velvetstar_marionette_theatre':('velvetstar_theatre',[71,48,74],79709,52222,17,0,'92eda6295f8228481984c9a1a0db2c1355159d21','22d0af09268e949d50884cff3ab2ca4daa08aeb2eb84194aff6d2eca1b56fecf'),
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
        if key=='starfall_shard_sanctuary':
            wet=(-6,-4,-12)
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
            if key=='velvetstar_marionette_theatre':
                # Exact cropped interior views: remove surrounding opaque
                # architecture only from the evidence copy, never source.
                cut=copy.deepcopy(v);cut.a[:7-v.low,:,:]=0;cut.a[24-v.low:,:,:]=0
                cut.a[:,:v.radius+18,:]=0;cut.a[:,v.radius+25:,:]=0
                cut.a[:,:,:v.radius-10]=0;cut.a[:,:,v.radius+11:]=0
                render(cut,out/(module.ROOT+'-puppet-detail.png'))
                cut=copy.deepcopy(v);cut.a[:0-v.low,:,:]=0;cut.a[9-v.low:,:,:]=0
                cut.a[:,:v.radius-24,:]=0;cut.a[:,v.radius+13:,:]=0
                cut.a[:,:,:v.radius-16]=0;cut.a[:,:,v.radius+17:]=0
                render(cut,out/(module.ROOT+'-auditorium-detail.png'))
            (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
        print('AUTHOR_RESULT',key,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(r['routes']['goals']),r['rows_sha256'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
