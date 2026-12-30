#!/usr/bin/env python3
"""Compare independently loaded native baseline and art panel route inventories."""
import argparse
from pathlib import Path
from compose_five_flagship_panel import ADDITIONS
def load(path):
    out={}
    for line in path.read_text().splitlines():
        biome,stage,features=line.split('\t');k=(biome,stage)
        if k in out:raise ValueError('duplicate route row')
        out[k]=features.split(',') if features else []
    return out
def compare(base,panel):
    a=load(base);b=load(panel)
    if a.keys()!=b.keys():raise ValueError('route keys changed')
    changed=[]
    for k in a:
        if a[k]==b[k]:continue
        if k!=('WRAITHBONE_STEPPE','structures'):raise ValueError(f'unexpected changed row {k}')
        if [f for f in b[k] if f not in ADDITIONS]!=a[k]:raise ValueError('base route order changed')
        if any(b[k].count(f)!=1 for f in ADDITIONS):raise ValueError('missing or duplicate additions')
        changed.append(k)
    if len(changed)!=1:raise ValueError('expected exactly one augmented route')
    return f'FIVE_FLAGSHIP_ROUTES_PASS all={len(a)} unchanged={len(a)-1} exactly one expected steppe route augmentation, order retained, two additions'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('panel',type=Path)
    a=p.parse_args();print(compare(a.baseline,a.panel))
