#!/usr/bin/env python3
"""Correlate a strict mismatch report with same-run native successful gravel moves.

This explains a scoped failure, NEVER returns a persistence PASS or exempts a state.
The caller must establish the same-run log, WAL, DB and prephysics receipts.
"""
import argparse
from pathlib import Path
import re

TRACE=re.compile(r'NATIVE_GRAVEL_(SOURCE|LANDING) id=(\d+) world=(\S+) x=(-?\d+) y=(-?\d+) z=(-?\d+)(?: replaced=(minecraft:[a-z0-9_]+))?\b')
DIFF=re.compile(r'^PHYSICAL_MISMATCH x=(-?\d+) y=(-?\d+) z=(-?\d+) layer=(\d+) expected=(minecraft:[a-z0-9_]+) actual=(minecraft:[a-z0-9_]+)\b')
GRAVEL='minecraft:gravel'; AIR='minecraft:air'

def explain(log, mismatches, world):
    claimed={}
    for line in mismatches.splitlines():
        if not line.startswith('PHYSICAL_MISMATCH '): continue
        m=DIFF.match(line)
        if not m: raise ValueError('malformed strict mismatch')
        x,y,z,layer=map(int,m.groups()[:4]); before,after=m.groups()[4:]
        if layer!=0 or (x,y,z) in claimed: raise ValueError('nonprimary or duplicate mismatch')
        claimed[x,y,z]=(before,after)
    if not claimed: raise ValueError('no strict mismatch rows to explain')
    moves={};seen=set();events=[]
    for m in TRACE.finditer(log):
        kind,num,w,x,y,z,replaced=m.groups(); pos=tuple(map(int,(x,y,z)))
        if w!=world: continue
        if (kind=='SOURCE') != (replaced is None): raise ValueError('malformed source/landing row')
        k=(kind,num)
        if k in seen: raise ValueError('duplicate event for native runtime ID')
        if kind=='LANDING' and ('SOURCE',num) not in seen: raise ValueError('landing without earlier source')
        seen.add(k);moves.setdefault(num,{})[kind]=(pos,replaced);events.append((kind,num,pos,replaced))
    # A cascade may vacate an intermediate cell and refill it with gravel from
    # higher in the same column. That cell is correctly absent from the strict
    # difference report. Include the complete connected move component, not
    # just entities with one endpoint in the reported difference set.
    relevant=set();cells=set(claimed)
    changed=True
    while changed:
        changed=False
        for num,move in moves.items():
            if num in relevant or not any(row[0] in cells for row in move.values()): continue
            if set(move)!={'SOURCE','LANDING'}: raise ValueError('unpaired traced move affecting a mismatch')
            src,_=move['SOURCE'];dst,_=move['LANDING']
            if src[0]!=dst[0] or src[2]!=dst[2] or src[1]<=dst[1]: raise ValueError('not same-column downward motion')
            relevant.add(num);cells.update((src,dst));changed=True
    initial={};current={}
    for kind,num,pos,replaced in events:
        if num not in relevant:continue
        before,after=(GRAVEL,AIR) if kind=='SOURCE' else (replaced,GRAVEL)
        if pos in current and current[pos]!=before:raise ValueError('inconsistent native trace state sequence')
        initial.setdefault(pos,before);current[pos]=after
    net={pos:(initial[pos],after) for pos,after in current.items() if initial[pos]!=after}
    if net!=claimed:raise ValueError('strict difference set is not the exact net traced transition set')
    pairs=[(num,moves[num]['SOURCE'][0],moves[num]['LANDING'][0],moves[num]['LANDING'][1]) for num in relevant]
    return sorted(pairs,key=lambda p:(p[1],p[2])),len(net)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('native_log',type=Path);p.add_argument('strict_diff',type=Path);p.add_argument('--world',required=True);a=p.parse_args()
    pairs,net=explain(a.native_log.read_text(errors='replace'),a.strict_diff.read_text(),a.world)
    for num,src,dst,before in pairs: print(f'{num}\t{src}\t{dst}\t{before}')
    print(f'NATIVE_GRAVEL_TRACE_EXPLAINS {net} strict differences by {len(pairs)} same-run moves; strict persistence verdict UNCHANGED')

if __name__=='__main__':main()
