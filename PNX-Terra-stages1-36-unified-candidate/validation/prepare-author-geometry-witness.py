#!/usr/bin/env python3
"""Independent exact authored proof inputs for a synthetic admitted native terrain.
No real terrain or block-entity persistence claim."""
import argparse,hashlib,itertools,json,re
from pathlib import Path
LOOP=re.compile(r'for\(num ([xyz])=(-?\d+);\1<=(-?\d+);\1=\1\+1\)\{')
POS=re.compile(r'(?:material=getBlock\(|if\(getBlock\()([xyz]|-?\d+),([xyz]|-?\d+),([xyz]|-?\d+)\)')
p=argparse.ArgumentParser()
for n in ('pack','proof','output'):p.add_argument(n,type=Path)
a=p.parse_args();a.output.mkdir()
m=json.loads((a.proof/'manifest.json').read_text())
with (a.output/'profiles.tsv').open('x') as out:
 for id,v in sorted(m['records'].items()):
  root=a.pack/v['script'];src=root.read_text();assert hashlib.sha256(root.read_bytes()).hexdigest()==v['script_sha256']
  water=set();reads=0
  for line in src.splitlines()[3:]:
   if 'getBlock(' not in line:break
   ix=0;axes={}
   while (match:=LOOP.match(line,ix)):
    axis,lo,hi=match.groups();assert axis not in axes and int(lo)<int(hi)
    axes[axis]=range(int(lo),int(hi)+1);ix=match.end()
   match=POS.match(line,ix);assert match,line[:200]
   coords=[]
   for axis,expr in zip('xyz',match.groups()):
    if expr in 'xyz':assert expr==axis and axis in axes;coords.append(axes[axis])
    else:assert axis not in axes;coords.append(range(int(expr),int(expr)+1))
   vcount=1
   for c in coords:vcount*=len(c)
   reads+=vcount
   if '!="minecraft:water")fail;' in line:water.update(itertools.product(*coords))
  assert len(water)==v['guard']['wet_route_cells'],(id,len(water),v['guard']['wet_route_cells'])
  assert reads>=v['guard']['read_cells'] and reads<2000000
  with (a.output/(id+'.water.tsv')).open('x') as w:
   for row in sorted(water):w.write('\t'.join(map(str,row))+'\n')
  out.write('\t'.join(map(str,[id,v['origin_min'],v['metrics']['explicit_cells'],reads,len(v['actors']),len(water)]))+'\n')
print(f'EXACT_AUTHOR_GEOMETRY_PROOF_INPUTS {len(m["records"])}')
