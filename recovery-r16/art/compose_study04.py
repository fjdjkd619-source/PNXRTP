#!/usr/bin/env python3
"""Five additional architecture studies as a separate exact art composition."""
import argparse,gzip,hashlib,json,re,shutil
from pathlib import Path
import yaml
from architecture import write_script,metrics
from architecture_study04 import STUDY04
from preview import route_audit,render
from biomes.biome_art_recipe import tree
from compose import full_bounds
from compose_natural_draft import check_geometry

BASE='0938753d0232ffe77f6ffcf92600a8b9adc01613f7dfd656118df2ccdc54ba6e'
FEATURES={'fantasy_crystal_cathedral':'crystal_cathedrals','fantasy_amphitheatre':'amphitheatres','fantasy_caravanserai':'caravanserais','fantasy_ancient_rib_vault':'ancient_rib_vaults','fantasy_glasshouse':'glasshouses'}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def compose(source,output,proof):
    if tree(source)!=(BASE,1591):raise ValueError('wrong routed art baseline')
    if output.exists() or proof.exists():raise ValueError('destination already exists')
    shutil.copytree(source,output);proof.mkdir();records={};delta={}
    for id,design in STUDY04.items():
        v=design();r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds;r['routes']=route_audit(v)
        failures=[g['label'] for g in r['routes']['goals'] if not g['reachable']]
        if failures:raise ValueError(f'{id}: unreachable goals {failures}')
        script=output/'structures/fantasy'/f'{id}.tesf';r['cuboids']=write_script(v,script);r['script_sha256']=sha(script)
        maximum=319-bounds[4];feature=output/'features/fantasy'/f'{FEATURES[id]}.yml';text=feature.read_text();matches=re.findall(r'(?m)^        max: (.+)$',text)
        if len(matches)!=1:raise ValueError(id+' unexpected feature cap')
        old=matches[0];cap=min(int(old),maximum) if old.isdigit() else maximum
        feature.write_text(re.sub(r'(?m)^        max: .+$',f'        max: {cap}',text));r['maximum_origin_y']=cap
        for f in (script,feature):
            rel=f.relative_to(output).as_posix();delta[rel]={'before':sha(source/rel),'after':sha(f)}
        with gzip.open(proof/f'{id}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
            for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
        render(v,proof/(id+'.png'));render(v,proof/(id+'-opposite.png'),angle=2)
        print(id,r['dimensions'],r['occupied_nonair'],len(r['routes']['goals']),cap);records[id]=r
    actual={p.relative_to(source).as_posix():{'before':sha(p),'after':sha(output/p.relative_to(source))} for p in source.rglob('*') if p.is_file() and sha(p)!=sha(output/p.relative_to(source))}
    if actual!={k:v for k,v in delta.items() if v['before']!=v['after']}:raise AssertionError('unexpected study delta')
    candidate,count=tree(output);result={'scope':'separate draft, authored study04, not natural placement/client acceptance','base_tree_sha256':BASE,'candidate_tree_sha256':candidate,'candidate_files':count,'files':delta,'structures':records}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');(proof/'profiles.tsv').write_text(''.join(i+'\t'+'\t'.join(map(str,r['bounds_all_writes']))+'\t'+str(r['explicit_cells'])+'\n' for i,r in records.items()))
    print('tree',candidate,count,'delta',len(actual))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
