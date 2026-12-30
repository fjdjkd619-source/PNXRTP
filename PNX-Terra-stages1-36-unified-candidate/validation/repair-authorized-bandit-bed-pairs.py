#!/usr/bin/env python3
"""Repair the owner's exact authorized historic bandit-den source; never print/distribute it.
Keeps original furnishings except relocating ten bars/chains above the bed headroom. New file only."""
from pathlib import Path
import argparse,hashlib,re,json
OLD='1bd4bbe6f6fb6b660699ebc3d1fdf0f814ab169cf43b1c16b42d5c0251b73af6'
BENCH='bf8ac8fb9fe03277ed38922b19a8db69a0832b237f071bd57b9a40a8dd20d6a0'
VARIANTS={OLD:('minecraft:red_bed','minecraft:iron_bars'),BENCH:('minecraft:bed','minecraft:iron_chain')}
def create(original):
 identity=hashlib.sha256(original).hexdigest()
 if identity not in VARIANTS:raise ValueError('not an audited source input')
 old_bed,overhead=VARIANTS[identity]
 s=original.decode();rows=s.splitlines();expr=re.compile(r'block\((-?\d+),\s*(-?\d+),\s*(-?\d+),\s*"([^"]+)"\);')
 base={};beds=[];bars=[];out=[]
 for raw in rows:
  line=raw.split('//')[0].strip()
  if not line:out.append(raw);continue
  m=expr.fullmatch(line)
  if not m:raise ValueError('nonliteral original operation')
  x,y,z=map(int,m.groups()[:3]);material=m[4];base[x,y,z]=material
  if material==old_bed:
   if y!=1:raise ValueError('unexpected bed height')
   beds.append((x,z));continue
  out.append(raw)
 desired={(x,z) for x in (-8,-4,0,4,8) for z in (-5,5)}
 if len(beds)!=10 or set(beds)!=desired:raise ValueError('unexpected bed positions')
 tail=[]
 for x,z in beds:
  inward=1 if z<0 else -1
  for dx,dz in ((0,0),(1,0),(0,inward)):
   if base.get((x+dx,0,z+dz))!='minecraft:stone_bricks':raise ValueError('no full brick support')
  if base.get((x,2,z))!=overhead or (x,4,z) in base:raise ValueError('cannot relocate existing bar')
  spaces=[(x,2,z),(x,3,z),(x+1,2,z),(x+1,3,z),(x,1,z+inward),(x,2,z+inward)]
  for p in spaces:
   if p!=(x,2,z) and p in base:raise ValueError('overlapping authored furniture')
   tail.append('block(%d, %d, %d, "minecraft:air", true);'%p)
  if (x+1,1,z) in base:raise ValueError('head would remove an original authored cell')
  tail.append('block(%d, 4, %d, "%s", true);'%(x,z,overhead))
 # Coordinate rotation and state rotation are distinct in pinned Terra. NONE east;
 # Terra CW_90 maps local +X to -Z (north). Bedrock horizontal index = S,W,N,E.
 for rot,direction in (('NONE',3),('CW_90',2),('CW_180',1),('CCW_90',0)):
  tail.append('if (rotation() == "%s") {'%rot)
  for x,z in beds:
   for dx,head in ((0,'false'),(1,'true')):
    tail.append('    block(%d, 1, %d, "minecraft:bed[direction=%d,head_piece_bit=%s,occupied_bit=false]{color:14b}", true);'%(x+dx,z,direction,head))
  tail.append('}')
 return ('\n'.join(out+['','// Keep both matched halves and explicit sleep/approach clearance.']+tail)+'\n').encode()
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('historic',type=Path);ap.add_argument('new_output',type=Path);a=ap.parse_args()
 original=a.historic.read_bytes();data=create(original)
 with a.new_output.open('xb') as f:f.write(data)
 print(json.dumps({'old':hashlib.sha256(original).hexdigest(),'new':hashlib.sha256(data).hexdigest(),'pairs':10,'rotations':4,'rawHeadFootAlternatives':80,('relocatedBars' if hashlib.sha256(original).hexdigest()==OLD else 'relocatedOverheadBlocks'):10,'explicitClearancePerBunk':6,'preservedFullSupports':30,'scope':'authored candidate, not native registry/placement/WAL/client acceptance'}))
if __name__=='__main__':main()
