#!/usr/bin/env python3
"""Merge only exact previously tested independent guarded art variants.
Separate pack, not active. Two rare-steppe route additions collide at a
single YAML path; merge insertions without dropping or reordering base routes.
"""
import argparse,difflib,hashlib,json,shutil
from pathlib import Path
import yaml
from biomes.biome_art_recipe import tree
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
CANDIDATES={
'dawnwater':('c6be9dc866b020c9fcc9d2792f799508541ec7e3cbe72054dba5f3fe7d617d85',1591),
'eclipse':('9dcea0269cdf1f36293d1d5bea08104a3ea390cd9fbc131e30f8cff8b73a0c33',1591),
'worldheart':('c56dfe208ac9b2eddc8b9060759b1f423983f4b251b069d91675fa9d36697806',1593),
'obsidian':('93b5241e8b0b5a82c4db9209b8236bc9420e082f7271e1278f2a0d3f3d749a4e',1592),
'leviathan':('0e40466253e27762dd04e527971c446e2aa149059335a6404a14676983ab794f',1591)}
CONFLICT='biomes/land/dry/cold_semi_arid/wraithbone_steppe.yml'
ADDITIONS=['FANTASY_WORLDHEART_SUSPENDED_FORGES','FANTASY_OBSIDIAN_CROWN_STEPPE']
def digest(b):return hashlib.sha256(b).hexdigest()
def merge_insertions(base,variants):
    lines=base.decode().splitlines(keepends=True);insertions={}
    original=yaml.safe_load(base);original_routes=original['features']['structures']
    seen=[]
    for label,data in variants:
        obj=yaml.safe_load(data);routes=obj['features']['structures']
        extras=[v for v in routes if v not in original_routes]
        if len(extras)!=1 or extras[0] not in ADDITIONS or extras[0] in seen:raise ValueError('unexpected inserted regional route')
        seen.extend(extras);obj['features']['structures']=[v for v in routes if v not in extras]
        if obj!=original:raise ValueError('regional YAML modified beyond route insertion')
        new=data.decode().splitlines(keepends=True)
        for tag,i,j,k,l in difflib.SequenceMatcher(None,lines,new,autojunk=False).get_opcodes():
            if tag=='equal':continue
            if tag!='insert' or i!=j or l-k!=1:raise ValueError('non-insertion conflict')
            insertions.setdefault(i,[]).extend(new[k:l])
    if set(seen)!=set(ADDITIONS):raise ValueError('missing regional route')
    result=[]
    for i,line in enumerate(lines):result.extend(insertions.get(i,[]));result.append(line)
    result.extend(insertions.get(len(lines),[]));out=''.join(result).encode()
    obj=yaml.safe_load(out);routes=obj['features']['structures']
    if any(routes.count(v)!=1 for v in ADDITIONS):raise ValueError('duplicate route')
    obj['features']['structures']=[v for v in routes if v not in ADDITIONS]
    if obj!=original:raise ValueError('merged YAML changed base')
    return out,routes
def compose(base,out,proof,inputs):
    if tree(base)!=(BASE,1591):raise ValueError('wrong active reference')
    if out.exists() or proof.exists():raise ValueError('fresh output required')
    if set(inputs)!=set(CANDIDATES):raise ValueError('five exact art variants required')
    base_files={p.relative_to(base).as_posix():p.read_bytes() for p in base.rglob('*') if p.is_file()}
    changes={}
    for label,root in inputs.items():
        if tree(root)!=CANDIDATES[label]:raise ValueError(f'wrong exact candidate {label}: {tree(root)}')
        files={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file()}
        if base_files.keys()-files.keys():raise ValueError('deleted base files forbidden')
        for path,data in files.items():
            if data!=base_files.get(path):changes.setdefault(path,[]).append((label,data))
    merged={};records=[]
    for path,variants in sorted(changes.items()):
        if len(variants)==1:data=variants[0][1]
        elif path==CONFLICT:data,routes=merge_insertions(base_files[path],variants)
        else:raise ValueError(f'unexpected conflicting candidate edits {path}')
        if not path.startswith(('structures/fantasy/','features/fantasy/','biomes/')):raise ValueError(f'unexpected scope {path}')
        merged[path]=data
        records.append({'path':path,'author_candidates':[x[0] for x in variants],'sha256':digest(data),
                        'original':digest(base_files[path]) if path in base_files else None})
    if CONFLICT not in merged:raise ValueError('missing explicit route conflict')
    shutil.copytree(base,out);proof.mkdir()
    for path,data in merged.items():
        p=out/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    expected=1591+sum(path not in base_files for path in merged)
    new,count=tree(out);assert count==expected
    report={'scope':'separate art candidate composed from five exact guarded drafts, not an accepted active content pack',
            'active_reference':BASE,'inputs':{k:v[0] for k,v in CANDIDATES.items()},'candidate':new,'files':count,
            'distinct_flagship_roots':5,'changes':records,'merged_steppe_routes':routes}
    (proof/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');print('FIVE_FLAGSHIP_PANEL',new,count,len(merged),'changed files')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('base','out','proof',*CANDIDATES):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.base,a.out,a.proof,{k:getattr(a,k) for k in CANDIDATES})
