#!/usr/bin/env python3
"""Reproduce the three author-only structures: undercity, fortress, blossom tea pavilion and deep water lantern exchange with exact source and cell pins."""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE.update({'blackstone':(45,42,49),'tuff':(100,111,101),'orange_stained_glass':(229,135,44),'red_stained_glass':(180,48,57),'pink_terracotta':(155,84,91),'cherry_planks':(222,171,167),'cherry_leaves':(235,159,187)})
PALETTE.update({'cyan_stained_glass':(85,191,190),'orange_stained_glass':(221,156,56),'pink_stained_glass':(211,144,177)})
from validate_source_profiles import git_blob_sha1

CASES={
    'gloamvault_undercity':('gloamvault_undercity',[98,60,67],179030,124687,24,80,'c69d3f82c799781d603cdfc97cc1b892326f0467','3d6c38f36c53f0bd2108ced330403b3791b065c4f5c1f6ef66e4f22d228b22cf'),
    'ravencrag_fortress':('ravencrag_fortress',[95,51,86],116702,92943,22,0,'54c252b21fba3b9e316af7701095fb6e15b25014','3d57f6edf03bd25474ee4a5341d387e13c9580ec551d5f463addac1d30e0fd95'),
    'petalmoon_tea_pavilion':('petalmoon_pavilion',[62,32,56],24847,21240,14,65,'7b116f5794d17d53681324e5e68766d239fa80ae','673822377b9facda6f2dd4e68e741c7766dd4357babe16275d4c20716de23d5c'),
    'abyssal_lantern_exchange':('abyssal_lantern_exchange',[82,55,80],86813,76971,15,18005,'4e202f9cba986e596b74f0ab327a34e927b92fee','8027a1a53cff8ce2259bfdc50e3582417c2e21b1611b05a81a291a957ea4d7dd'),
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
        if key in ('gloamvault_undercity','petalmoon_tea_pavilion','abyssal_lantern_exchange'):
            wet=(-18,-29,21) if key=='gloamvault_undercity' else ((-12,-6,-27) if key=='abyssal_lantern_exchange' else (-10,0,-20))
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
            if key=='gloamvault_undercity':
                for low,high,tag in ((-4,5,'market'),(-16,-7,'workshop'),(-30,-21,'shrine')):
                    cut=copy.deepcopy(v);cut.a[:low-v.low,:,:]=0;cut.a[high-v.low:,:,:]=0
                    render(cut,out/(module.ROOT+'-'+tag+'.png'))
            (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
        print('AUTHOR_RESULT',key,r['dimensions'],r['explicit_cells'],r['occupied_nonair'],len(r['routes']['goals']),r['rows_sha256'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args();main(a.output)
