#!/usr/bin/env python3
"""Geometric proxy only. Two-block-high cardinal walking on solid full cubes, including ±one step.
Uses the recording world's flat stone-below-y96/air-above baseline. No real Bedrock collision or NPC.
Does not interpret non-full blocks, water as walkable, ladders, jump physics, doors or dynamic entities.
"""
import argparse, csv, gzip, json, collections
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('cells',type=Path);p.add_argument('--all-solid',action='store_true',help='Acknowledge this is only an approximate full-cube material proxy');a=p.parse_args()
if not a.all_solid:p.error('explicitly acknowledge geometric proxy')
d={}
with gzip.open(a.cells,'rt')as f:
 for row in csv.DictReader(f,delimiter='\t'):
  q=tuple(int(row[k]) for k in ('x','y','z'))
  if q in d:raise ValueError('duplicate cell')
  d[q]=row['native_state'].split('[')[0].split(':')[-1]
if not 0<len(d)<=500000:raise ValueError('outside bounded diagnostic')
xs,ys,zs=map(list,zip(*d));x0,x1=min(xs)-1,max(xs)+1;z0,z1=min(zs)-1,max(zs)+1;y0,y1=min(min(ys),96)-1,max(max(ys),97)+2
if (x1-x0+1)*(y1-y0+1)*(z1-z0+1)>3000000:raise ValueError('outside bounded diagnostic world')
def mat(x,y,z):return d.get((x,y,z),'stone' if y<96 else 'air')
clear=lambda x,y,z: mat(x,y,z)=='air'
standing=set();explicit=set()
for x in range(x0,x1+1):
 for z in range(z0,z1+1):
  for y in range(y0,y1+1):
   if mat(x,y-1,z) not in ('air','water','flowing_water') and clear(x,y,z) and clear(x,y+1,z):
    standing.add((x,y,z))
    if d.get((x,y,z))=='air' and d.get((x,y+1,z))=='air' and (x,y-1,z) in d:explicit.add((x,y,z))
def neighbors(q):
 x,y,z=q
 for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
  for dy in (0,-1,1):
   t=(x+dx,y+dy,z+dz)
   if t in standing and (dy<=0 or clear(x,y+2,z)) and (dy>=0 or clear(t[0],y+1,t[2])):yield t
def visit(starts):
 seen=set(starts);q=collections.deque(seen)
 while q:
  for t in neighbors(q.popleft()):
   if t not in seen:seen.add(t);q.append(t)
 return seen
outside=visit({q for q in standing if q[0] in (x0,x1) or q[2] in (z0,z1)});missing=explicit-outside;parts=[]
while missing:
 c=visit({next(iter(missing))});m=missing&c;parts.append({'feetCells':len(m),'example':min(m),'yRange':[min(x[1] for x in m),max(x[1] for x in m)]});missing-=m
print(json.dumps({'scope':'isolated full-cube flat-world walking proxy; NOT Bedrock/client/pathfinder or artistic approval','recordedCells':len(d),'allStandable':len(standing),'standableReachableFromExterior':len(outside),'explicitCarvedTwoHighFeetWithWrittenFloor':len(explicit),'reachableExplicitCarvedFeet':len(explicit&outside),'inaccessibleExplicitCarvedFeet':len(explicit-outside),'componentsOfInaccessibleExplicitCarvedFeet':sorted(parts,key=lambda x:-x['feetCells'])},indent=2))
