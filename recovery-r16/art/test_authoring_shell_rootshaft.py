#!/usr/bin/env python3
"""Exact synthetic author geometry for Pearlescent Tide-Shell Theatre and Amethyst Rootshaft Mining City."""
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
from validate_source_profiles import git_blob_sha1

CASES={
    'pearlescent_tide_shell_theatre':('pearlescent_tide_shell_theatre',[59,38,38],13941,8549,10,0,'e893ede8136e8ddbbd21ad7b79ecd478b2367a90','6ad6929b2125ee4a22aebe1a7a36b098d52817b92ad45edd627724d57058589d'),
    'amethyst_rootshaft_mining_city':('amethyst_rootshaft_mining_city',[97,79,85],125695,88755,20,0,'54fb999f7d3a48f9abc4329e606141efb817c2e9','6fecec3ba257b6c2b097d8d13a1d835b79d9930ea4a41e1ca81fc3c8e71e05cf'),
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
    if key=='pearlescent_tide_shell_theatre':
        cells={(x,y,z):m for x,y,z,m in v.entries()}
        assert min(y for x,y,z in cells)==0 and all(m!='air' for (x,y,z),m in cells.items() if y==0)
        feet={(x,y-1,z) for (x,y,z),m in cells.items() if y==0 and m not in ('air','water') and (x,y-1,z) not in cells}
        assert len(feet)==162 and all(y==-1 for x,y,z in feet)
        r['direct_bearing_cells']=len(feet)
    if key=='amethyst_rootshaft_mining_city':
        assert all(v.names[v.at(x,y,z)]=='air' for x in (4,5) for z in (10,11) for y in range(-29,2))
        r['continuous_shaft_air_cells']=124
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
