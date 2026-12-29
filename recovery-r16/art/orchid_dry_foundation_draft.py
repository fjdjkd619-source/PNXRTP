#!/usr/bin/env python3
"""Separate, not yet integrated terrain-aware Orchid Court foundation draft.
Every original authored cell is retained; only additional dry support below
exact footprint is allowed. Preflight rejects before first write."""
from pathlib import Path
import argparse,hashlib
from compose_study09 import DESIGNS
ROOT='fantasy_orchid_cloister'
RECTANGLES=((-41,41,-35,35,-3),(-5,5,-43,-37,1),(-26,26,-36,-36,1),(-26,26,36,36,1))
def foundation():
    v=DESIGNS[ROOT]();cells={(x,y,z):m for x,y,z,m in v.entries()}
    bottoms={}
    for (x,y,z),m in cells.items():
        if m!='air' and y<=1:bottoms[x,z]=min(y,bottoms.get((x,z),y))
    footprint={(x,z):y for x0,x1,z0,z1,y in RECTANGLES for x in range(x0,x1+1) for z in range(z0,z1+1)}
    assert footprint==bottoms and len(footprint)==6076
    assert not any((x,y-d,z) in cells for (x,z),y in footprint.items() for d in range(1,9))
    # check() is a noise sampler, not a block query! A wet native control
    # disproved using its LAND predicate for actual support. A narrow, solid
    # geological allowlist prevents water/lava/foliage from serving as footings.
    rock=('stone','deepslate','dirt','coarse_dirt','grass_block','rooted_dirt','moss_block',
          'andesite','diorite','granite','tuff','calcite','clay','sandstone',
          'red_sandstone','terracotta','mud','packed_mud',
          'podzol','mycelium','cobblestone','mossy_cobblestone')
    out=['// Orchid Court diagnostic only: bounded dry support; no terrain excavation.']
    for x0,x1,z0,z1,y in RECTANGLES:
        out.append(f'for(num x={x0};x<={x1};x=x+1){{for(num z={z0};z<={z1};z=z+1){{')
        out.append(f'str support=getBlock(x,{y},z);')
        out.append(f'if(support=="minecraft:air"){{for(num d=1;d<=9;d=d+1){{support=getBlock(x,{y}-d,z);if(support!="minecraft:air")break;}}}}')
        out.append('bool footOk=false;')
        for material in rock:
            out.append(f'if(support=="minecraft:{material}")footOk=true;')
        out.append('if(!footOk)fail;')
        out.append('}}')
    for x0,x1,z0,z1,y in RECTANGLES:
        out.append(f'for(num x={x0};x<={x1};x=x+1){{for(num z={z0};z<={z1};z=z+1){{')
        out.append(f'if(getBlock(x,{y},z)=="minecraft:air"){{for(num d=1;d<=8;d=d+1){{')
        out.append(f'if(getBlock(x,{y}-d,z)!="minecraft:air")break;block(x,{y}-d,z,"minecraft:stone_bricks",true);')
        out.append('}}}}')
    return '\n'.join(out)+'\n'
def main():
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    original=a.source.read_bytes()
    if hashlib.sha256(original).hexdigest()!='3ecea5991e711ebf74e34849f12e100664dd15fbf34bcbc6865466258e97774f':raise ValueError('exact Study10 Orchid source required')
    with a.output.open('xb') as f:f.write(foundation().encode()+original)
    print('ORCHID_DRY_FOUNDATION_DRAFT',hashlib.sha256(a.output.read_bytes()).hexdigest())
if __name__=='__main__':main()
