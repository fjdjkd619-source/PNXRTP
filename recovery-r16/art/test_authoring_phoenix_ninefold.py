#!/usr/bin/env python3
"""Exact synthetic author geometry for Golden Phoenix Ascension Citadel and Ivory Ninefold Bridge City."""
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
PALETTE.update({'white_wool':(229,226,217),'blue_wool':(53,91,157),'orange_wool':(203,109,48),'brown_wool':(118,77,49),'spruce_planks':(115,77,43),'red_sandstone':(173,104,57),'orange_stained_glass':(229,135,44)})
PALETTE.update({'purple_terracotta':(107,67,103),'blue_terracotta':(74,76,108),'pink_terracotta':(155,84,91),'cherry_leaves':(238,144,177),'azalea_leaves':(48,91,36),'flowering_azalea_leaves':(104,151,64),'moss_block':(112,143,80)})
PALETTE.update({'terracotta':(155,99,79),'brown_terracotta':(89,56,40),'mud_bricks':(164,132,108),'cut_copper':(195,112,68),'oak_leaves':(75,111,48),'yellow_stained_glass':(218,184,80)})
PALETTE.update({'calcite':(225,219,198),'cyan_terracotta':(65,102,104),'brown_terracotta':(89,56,40),'cut_copper':(195,112,68),'oxidized_copper':(79,152,127),'tuff':(100,111,101)})
PALETTE.update({'calcite':(225,219,198),'pink_terracotta':(155,84,91),'pink_stained_glass':(211,144,177),'orange_stained_glass':(221,156,56),'crimson_planks':(115,43,69),'red_terracotta':(143,57,38),'purple_terracotta':(107,67,103),'tuff':(100,111,101)})
PALETTE.update({'calcite':(225,219,198),'brown_terracotta':(89,56,40),'cut_copper':(195,112,68),'orange_stained_glass':(221,156,56),'blackstone':(45,42,49),'tuff':(100,111,101)})
PALETTE.update({'calcite':(225,219,198),'cut_copper':(195,112,68),'oxidized_copper':(79,152,127),'yellow_stained_glass':(218,184,80),'blackstone':(45,42,49),'tuff':(100,111,101)})
PALETTE.update({'calcite':(225,219,198),'oxidized_copper':(79,152,127),'pink_terracotta':(155,84,91),'pink_stained_glass':(211,144,177),'light_blue_stained_glass':(134,191,215),'cherry_planks':(222,171,167),'cherry_leaves':(238,144,177)})
PALETTE.update({'blackstone':(45,42,49),'magma':(192,75,27),'red_nether_brick':(100,31,37),'cyan_terracotta':(65,102,104),'red_terracotta':(143,57,38),'orange_stained_glass':(221,156,56),'tuff':(100,111,101)})
PALETTE.update({'blackstone':(45,42,49),'calcite':(225,219,198),'purple_terracotta':(107,67,103),'pink_terracotta':(155,84,91),'yellow_stained_glass':(218,184,80),'packed_ice':(142,181,231),'blue_ice':(90,139,220),'spruce_planks':(115,82,53),'light_blue_stained_glass':(134,191,215)})
PALETTE.update({'calcite':(225,219,198),'purple_terracotta':(107,67,103),'oxidized_copper':(79,152,127),'spruce_planks':(115,82,53),'tuff':(100,111,101),'red_sandstone':(173,104,57),'orange_terracotta':(181,110,56),'cyan_stained_glass':(85,191,190)})
PALETTE.update({'red_wool':(170,38,45),'yellow_wool':(223,177,49),'white_wool':(229,226,217)})
PALETTE.update({'red_mushroom_block':(178,47,44),'brown_mushroom_block':(144,96,55),'mushroom_stem':(218,203,177),'snow_block':(235,240,244)})
from validate_source_profiles import git_blob_sha1

CASES={
    'golden_phoenix_ascension_citadel':('golden_phoenix_ascension_citadel',[127,112,76],161785,93208,13,196,'560714be7fa849a2d4ad495e2d05bdb2ecfa3f7e','12c9823aee41ecdcb2dfdc4876fafbb931504c63dbe8dd7829f94523fb193856'),
    'ivory_ninefold_bridge_city':('ivory_ninefold_bridge_city',[99,91,89],140583,83326,26,1145,'6e227c5c90d6e9ee82df974986ae6fa710815fa3','81fae1c0762f554400bcb98efef3609f28271dc87453ad7cdd496881cf5f01b4'),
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
    for p in getattr(module,'SPAWNERS',{}):assert v.names[v.at(*p)]=='mob_spawner'
    if key=='ivory_ninefold_bridge_city':
        expected={(0,lev+1,z) for z,lev in ((-28,3),(-22,3),(-17,2),(17,2),(28,3))}
        expected|={(x,lev+1,0) for x,lev in ((-36,3),(-19,2),(19,2),(36,3))}
        bridges={tuple(g['position']) for g in routes['goals'] if g['label'].startswith(('North/south bridge ','East/west bridge '))}
        assert bridges==expected and len(bridges)==9
        r['reachable_bridge_crossings']=len(bridges)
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
        r.update(source_blob_sha1=blob,negative_disconnected_rejected=True,scope='author-only. No TerraScript/native/client admission')
        if r['water_cells']:
            x,y,z=next((x,y,z) for x,y,z,mat in v.entries() if mat=='water' and v.names[v.at(x,y-1,z)]!='water')
            n=copy.deepcopy(v);n.set(x,y-1,z,'air')
            try:check_geometry(n)
            except ValueError as exc:assert 'leaking' in str(exc)
            else:raise AssertionError('water breach negative accepted')
            r['water_breach_negative_rejected']=True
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
