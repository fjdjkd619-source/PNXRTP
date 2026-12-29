#!/usr/bin/env python3
"""Reproduce the three new author-only waystations with exact source and cell pins."""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE.update({'yellow_terracotta':(191,142,58),'orange_terracotta':(181,110,56),'orange_stained_glass':(220,137,68),'yellow_stained_glass':(218,184,100),'spruce_planks':(115,82,53),'stripped_spruce_log':(155,113,70),'stripped_birch_log':(235,213,167),'spruce_leaves':(54,85,62)})
PALETTE.update({'orange_stained_glass':(220,137,68),'red_terracotta':(155,65,41),'spruce_planks':(115,82,53),'stripped_spruce_log':(155,113,70),'spruce_leaves':(54,85,62),'oxidized_copper':(80,151,117)})
from validate_source_profiles import git_blob_sha1

CASES={
    'cinderwake_thermal_baths':('thermal_baths',[79,50,67],62981,57058,12,289,'a160ab30f9688b6c86ab2f2b02373fbae475063d','beefd4878f7186ce0e11ab99a4b1db43adbb85b1d1087c1ab46918e2932b5ebb'),
    'saltglass_caravanserai':('caravanserai',[83,37,67],60787,53131,16,2,'f01d64e9931d4bbbfa5ac2b095bc9f701383aa0b','b08b2ec61e33109e8fb1caacc2b466ffebfc99baf78ef704c3021da6a8361712'),
    'thornveil_courier_aerie':('courier_aerie',[68,82,51],34479,29778,11,0,'3cd26e26989b9fd82805bb2bbc1f4bdeb39fc96f','087b3decef00f5f3d64fc045f8d3e7d4220131c630f4cd8ce31bed3ae1fe8359'),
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
        if key in ('cinderwake_thermal_baths','saltglass_caravanserai'):
            wet=(0,0,0) if key=='cinderwake_thermal_baths' else (5,-5,17)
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
            cut=copy.deepcopy(v);cut.a[:,:,cut.radius+1:]=0;render(cut,out/(module.ROOT+'-section-orthogonal.png'))
            (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
        print('AUTHOR_RESULT',key,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(r['routes']['goals']),r['rows_sha256'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
