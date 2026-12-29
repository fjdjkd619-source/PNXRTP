#!/usr/bin/env python3
"""Reproduce the Safflower, Heron and Moonmoth author-only designs with exact source and cell pins."""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE.update({'yellow_terracotta':(191,142,58),'red_terracotta':(155,65,41),'green_terracotta':(88,105,63),'purple_terracotta':(116,86,138),'pink_terracotta':(198,132,142),'white_terracotta':(224,195,172),'white_stained_glass':(220,225,230),'oxidized_copper':(80,151,117),'polished_diorite':(191,190,181),'stripped_birch_log':(235,213,167)})
from validate_source_profiles import git_blob_sha1

CASES={
    'safflower_court':('safflower_court',[99,49,85],98367,77836,19,60,'e0112151c146d60232cb378717e43427ee318d28','bad0d6dc5963b293d21793fc2904cbb5c736b6d1f576fb78605bdeb8bde4d2b5'),
    'gilded_heron_viaduct':('gilded_heron_viaduct',[107,57,23],34096,29891,12,0,'08ad2e1a2edc5d09729077bcd1f256b2cc769ed3','0bbf1c75c5c552ac99b17e7b2770e9593fa2e268ec828fdc51592b76abe198a9'),
    'moonmoth_hatchery':('moonmoth_hatchery',[53,38,53],32705,20631,10,0,'365de5d39f672f06b2df38c35bef590ed04cbf47','981b2dcb73ab411d5791ba4efb7e9dfcbfe2d4c57f261489136fe0fe152ab8d2'),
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
