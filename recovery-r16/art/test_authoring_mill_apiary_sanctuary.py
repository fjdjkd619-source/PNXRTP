#!/usr/bin/env python3
"""Reproduce the three new author-only guild and temple concepts with exact source and cell pins."""
import argparse,copy,gzip,hashlib,importlib,json
from pathlib import Path
from architecture import metrics,write_script
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit,render,PALETTE
PALETTE['yellow_stained_glass']=(218,180,76)
PALETTE.update({'yellow_terracotta':(191,142,58),'orange_terracotta':(181,110,56),'orange_stained_glass':(220,137,68),'yellow_stained_glass':(218,184,100),'spruce_planks':(115,82,53),'stripped_spruce_log':(155,113,70),'stripped_birch_log':(235,213,167),'spruce_leaves':(54,85,62)})
PALETTE.update({'spruce_planks':(115,82,53),'stripped_spruce_log':(155,113,70),'spruce_leaves':(54,85,62),'oxidized_copper':(80,151,117),'bone_block':(225,219,196),'tuff':(117,125,109)})
from validate_source_profiles import git_blob_sha1

CASES={
    'rainspoke_mill':('rainspoke_mill',[72,37,61],48832,40252,16,230,'57e70eff7fd4b6c841c00c10954b84ee6cfae3fe','f414702d0d07b6b098401e7f0c433c70973255ac3ca59d9312cb7a68e9679955'),
    'honeyveil_apiary':('honeyveil_apiary',[57,45,49],35180,28300,14,0,'d7fd91d9243d43c3c87bf2239177d8959f0567ca','f0b97372f0c6c1e7ae1500677c6a1db3a4637b1d02d7f68c0a45ae562da67e28'),
    'moonrift_cliff_sanctuary':('moonrift_sanctuary',[71,82,74],108361,92329,15,77,'25d28ef14c93dfc0a5369c912a4c4d09417d1f00','77159a57bed3eedaaafab52b8205de93a656a287d5c95259225348927e8b09e2'),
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
        if key in ('rainspoke_mill','moonrift_cliff_sanctuary'):
            wet=(3,-1,0) if key=='rainspoke_mill' else (5,-7,16)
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
