#!/usr/bin/env python3
"""Five additional architecture studies as a separate exact art composition."""
import argparse,gzip,hashlib,json,re,shutil
from pathlib import Path
import yaml
from architecture import write_script,metrics
from architecture_study05 import STUDY05
from preview import route_audit,render
from biomes.biome_art_recipe import tree
from compose import full_bounds
from compose_natural_draft import check_geometry

BASE='c0137703b8f87ffe0780d5573cc5c364471ac697633e19dbd7dda659687c296c'
FEATURES={'fantasy_dark_citadel':'dark_citadels','fantasy_mountain_viaduct':'mountain_viaducts','fantasy_high_pass_monastery':'high_pass_monasteries','fantasy_harbor_guildhall':'harbor_guildhalls','fantasy_echo_labyrinth':'echo_labyrinths'}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def compose(source,output,proof,*,base=BASE,designs=STUDY05,features=FEATURES,study="05",render_previews=True):
    if tree(source)!=(base,1591):raise ValueError('wrong routed art baseline')
    if output.exists() or proof.exists():raise ValueError('destination already exists')
    shutil.copytree(source,output);proof.mkdir();records={};delta={}
    for id,design in designs.items():
        v=design();r=metrics(v);r.update(check_geometry(v));bounds=full_bounds(v);r['bounds_all_writes']=bounds;r['routes']=route_audit(v)
        failures=[g['label'] for g in r['routes']['goals'] if not g['reachable']]
        if failures:raise ValueError(f'{id}: unreachable goals {failures}')
        script=output/'structures/fantasy'/f'{id}.tesf';r['cuboids']=write_script(v,script);r['script_sha256']=sha(script)
        maximum=319-bounds[4];feature=output/'features/fantasy'/f'{features[id]}.yml';text=feature.read_text()
        if id in ('fantasy_echo_labyrinth','fantasy_frost_throne','fantasy_crystal_choir'):
            old_min='      min: ${meta.yml:bottom-y} + 8';old_max='      max: ${meta.yml:ocean-level} - 12'
            if text.count(old_min)!=1 or text.count(old_max)!=1:raise ValueError('unexpected cave locator')
            clearance=max(8,-bounds[1]);feature.write_text(text.replace(old_min,'      min: ${meta.yml:bottom-y} + '+str(clearance)))
            cap=50
            if cap>maximum:raise ValueError('cave roof exceeds world height')
            r['minimum_origin_y']=-64+clearance
        elif id=='fantasy_coastal_beacon':
            expr='        max: ${meta.yml:ocean-level} + 18'
            if text.count(expr)!=1:raise ValueError('unexpected coastal locator')
            sea=yaml.safe_load((output/'meta.yml').read_text())['ocean-level'];cap=sea+18
            if cap>maximum:raise ValueError('coastal lighthouse exceeds height cap')
            r['maximum_origin_y']=cap
        else:
            matches=re.findall(r'(?m)^        max: (.+)$',text)
            if len(matches)!=1:raise ValueError(id+' unexpected feature cap')
            old=matches[0];cap=min(int(old),maximum) if old.isdigit() else maximum
            feature.write_text(re.sub(r'(?m)^        max: .+$',f'        max: {cap}',text))
        r['maximum_origin_y']=cap
        for f in (script,feature):
            rel=f.relative_to(output).as_posix();delta[rel]={'before':sha(source/rel),'after':sha(f)}
        with gzip.open(proof/f'{id}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
            for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
        if render_previews:
            render(v,proof/(id+'.png'));render(v,proof/(id+'-opposite.png'),angle=2)
        print(id,r['dimensions'],r['occupied_nonair'],len(r['routes']['goals']),cap);records[id]=r
    actual={p.relative_to(source).as_posix():{'before':sha(p),'after':sha(output/p.relative_to(source))} for p in source.rglob('*') if p.is_file() and sha(p)!=sha(output/p.relative_to(source))}
    if actual!={k:v for k,v in delta.items() if v['before']!=v['after']}:raise AssertionError('unexpected study delta')
    candidate,count=tree(output);result={'scope':f'separate draft, authored study{study}, not natural placement/client acceptance','base_tree_sha256':base,'candidate_tree_sha256':candidate,'candidate_files':count,'files':delta,'structures':records}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');(proof/'profiles.tsv').write_text(''.join(i+'\t'+'\t'.join(map(str,r['bounds_all_writes']))+'\t'+str(r['explicit_cells'])+'\n' for i,r in records.items()))
    print('tree',candidate,count,'delta',len(actual))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
