#!/usr/bin/env python3
"""Repair nine PROVEN horizontal orientation defects, in a separate exact Study11 draft.
No global change to TerraScript semantics, no material or coordinate changes.
"""
from pathlib import Path
import argparse,hashlib,json,re,shutil
from biomes.biome_art_recipe import tree
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
COUNTS={'abandoned_mine':1,'beached_cutter':3,'bell_tower':3,'broken_drydock':1,'fishing_blind':1,'quarry_crane':1,'whale_skeleton':32,'wrecked_galley':2,'wreckers_cove':10}
# Only the nine inspected scripts, and these complete simple block statements.
STATEMENT=re.compile(r'block\([^;\n]*?"minecraft:(?:spruce_log|oak_log|bone_block|stone_brick_stairs)\[(axis=[xz]|facing=(?:north|west|south|east))\]"(?:\s*,\s*true)?\);')
def rewrite(text):
    def fix(m):
        stmt=m.group(); prop=m.group(1)
        if prop.startswith('axis='):
            flipped='axis='+('z' if prop.endswith('x') else 'x')
            return ''.join(f'if(rotationDegrees()=={deg}){{{stmt if deg%180==0 else stmt.replace(prop,flipped)}}}' for deg in (0,90,180,270))
        faces=['north','west','south','east']; ix=faces.index(prop.split('=')[1])
        return ''.join(f'if(rotationDegrees()=={deg}){{{stmt.replace(prop,"facing="+faces[(ix+deg//90)%4])}}}' for deg in (0,90,180,270))
    return STATEMENT.subn(fix,text)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compose(src,dst,manifest):
    digest,n=tree(src)
    if digest!=BASE or n!=1591:raise ValueError(f'not exact Study11: {digest} {n}')
    if dst.exists() or manifest.exists():raise ValueError('fresh output required')
    shutil.copytree(src,dst); changes={}
    for id,expected in COUNTS.items():
        relative=Path('structures/fantasy')/f'fantasy_{id}.tesf'
        p=dst/relative; before=sha(p); text,count=rewrite(p.read_text())
        assert count==expected,(id,count,expected)
        p.write_text(text);changes[str(relative)]={'before':before,'after':sha(p),'source_literals':count}
    a={p.relative_to(src).as_posix() for p in src.rglob('*') if p.is_file() and p.read_bytes()!=(dst/p.relative_to(src)).read_bytes()}
    assert a==set(changes)
    d,n=tree(dst); assert n==1591
    manifest.write_text(json.dumps({'scope':'nine explicit horizontal state orientation fixes; separate draft, no global semantics or active pack changes','base_tree_sha256':digest,'candidate_tree_sha256':d,'candidate_files':n,'changes':changes},indent=2)+'\n')
    print(d)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('source','output','manifest'):p.add_argument(name,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.manifest)
