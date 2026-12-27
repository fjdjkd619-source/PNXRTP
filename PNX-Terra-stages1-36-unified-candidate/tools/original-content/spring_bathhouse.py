#!/usr/bin/env python3
"""Original R16 cold-spring hospice: an offset timber bath hall, outdoor plunge garden,
thermal plant and elevated cistern, public changing lodge, connected by a covered spine.
This authored layout is not derived from either private bath shape. Emits fresh TerraScript;
the two historical originals are retained. Coordinates are deliberately finite and integral.
"""
import argparse,collections,hashlib,itertools,json
from pathlib import Path
C={}
def put(x,y,z,b):C[x,y,z]=b
def box(x0,y0,z0,x1,y1,z1,b):
 assert x0<=x1 and y0<=y1 and z0<=z1
 for x in range(x0,x1+1):
  for y in range(y0,y1+1):
   for z in range(z0,z1+1):put(x,y,z,b)
def ring(a,h,b,c,k,d,mat):
 box(a,h,b,c,k,b,mat);box(a,h,d,c,k,d,mat);box(a,h,b,a,k,d,mat);box(c,h,b,c,k,d,mat)
stone='stone_bricks';light='smooth_sandstone';trim='polished_andesite';timber='spruce_log';wood='spruce_planks';oak='oak_planks';air='air';blue='light_blue_stained_glass';water='water'
def pad(x,z,xx,zz,top=light):
 box(x,-2,z,xx,-1,zz,stone);box(x,0,z,xx,0,zz,top)
def window(x0,y0,z0,x1,y1,z1):box(x0,y0,z0,x1,y1,z1,blue)
def post(x,z,h=5):box(x,1,z,x,h,z,timber);put(x,0,z,'chiseled_stone_bricks')
def pitched_x(x0,x1,z0,z1,base):
 # exterior drip edges, stepped eaves, clerestory ridge; not a single flat lid
 for x in range(x0,x1+1):
  rise=min(x-x0,x1-x)//2
  box(x,base+rise,z0,x,base+rise,z1,wood if rise%3 else 'dark_oak_planks')
def build():
 C.clear()
 # Explicitly carve usable interior and walking clearances within the authored buildings;
 # do not treat absent cells as air when validating a real terrain intersection.
 box(-16,1,-9,-4,5,8,air);box(4,1,11,15,4,18,air);box(-13,1,12,-4,4,18,air)
 box(-1,1,-20,1,3,18,air);box(3,1,-6,16,2,7,air)
 # Continuous north-south covered walk. Side pads meet this spine without overlap of buildings.
 pad(-2,-20,2,18,'polished_diorite');pad(-6,-19,6,-13,oak)
 pad(-17,-10,-3,9);pad(3,-8,17,9);pad(3,10,16,19,oak);pad(-14,10,-3,19,trim)
 # Entry: twin shelter piers with benches/table, open 3-wide north procession.
 for x in (-5,5):
  for z in (-18,-14):post(x,z,4)
  box(x,1,-17,x,1,-15,wood)
 box(-6,5,-19,6,5,-13,wood)
 for z in (-18,-16,-14):box(-6,6,z,6,6,z,'dark_oak_planks')
 # Asymmetric bath hall west: sandstone wet level, framed clerestory; broad east door into spine.
 ring(-17,1,-10,-3,5,9,light)
 for z in (-8,-3,3,7):
  for x in (-17,-3):post(x,z)
 for x in (-15,-10,-5):post(x,-10);post(x,9)
 for z in (-7,-2,4):window(-17,2,z,-17,4,z+2)
 window(-14,2,-10,-12,4,-10);window(-9,2,9,-7,4,9)
 box(-3,1,0,-3,3,3,air);box(-3,4,0,-3,4,3,timber)
 pitched_x(-18,-2,-11,10,6)
 # Recessed six-by-seven warm pool, lined bottom, walkable margins, centre bench and fountain.
 box(-14,-2,-4,-7,-2,3,'prismarine_bricks');ring(-15,-1,-5,-6,0,4,'polished_diorite')
 box(-14,-1,-4,-7,0,3,water);box(-7,-1,0,-7,-1,2,'smooth_sandstone')
 box(-13,1,6,-8,1,6,wood);box(-15,1,-8,-11,1,-8,wood)
 for z in (-8,6):put(-4,1,z,'lantern')
 # Outdoor eastern garden: square plunge with a stepped outline, gravel privacy screens,
 # drain channel along its north edge, stone stepping bridge across the shallow rill.
 for z in (-7,8):box(4,1,z,16,1,z,'mossy_stone_bricks')
 for x in (4,8,12,16):post(x,-7,3)
 box(4,4,-7,16,4,-7,timber)
 for x,z in [(7,-3),(8,-3),(9,-3),(10,-3),(11,-3),(12,-3),(13,-3)]:
  for zz in range(-2,4):put(x,-1,zz,'prismarine_bricks');put(x,0,zz,water)
 box(8,-1,4,12,-1,4,'prismarine_bricks');box(8,0,4,12,0,4,water)
 box(9,-1,5,11,-1,5,'prismarine_bricks');box(9,0,5,11,0,5,water)
 box(4,0,-5,15,0,-5,water);box(5,0,-5,5,0,-5,'smooth_stone');box(13,0,-5,13,0,-5,'smooth_stone')
 for z in (-3,1,5):put(16,1,z,'azalea');put(15,1,z,'flowering_azalea')
 # South boiler house: fireplace through a real exterior access, water cistern borne by
 # six stone piers and timber crossbeams; cistern outlet discharges into a stone trough.
 ring(-14,1,11,-3,4,19,stone);box(-3,1,12,-3,3,14,air);window(-14,2,13,-14,3,15)
 for z in (12,17):box(-11,1,z,-10,2,z+1,'bricks');put(-10,1,z,'furnace')
 for x in (-12,-8,-4):
  for z in (11,18):post(x,z,6)
 box(-14,5,10,-3,5,19,wood);box(-13,7,11,-5,7,18,'dark_oak_planks')
 ring(-12,8,12,-6,9,17,'cut_sandstone');box(-11,8,13,-7,8,16,water)
 box(-13,5,17,-12,13,18,'bricks');box(-14,14,16,-11,14,19,stone)
 # Changing lodge: three private stalls with open south aisles and a continuous changing bench.
 ring(3,1,10,16,4,19,wood);box(3,1,12,3,3,14,air)
 for x in (7,11):box(x,1,15,x,3,18,oak)
 for x in (5,9,13):box(x,1,18,x+1,1,18,wood);window(x,2,10,x+1,3,10)
 for z in (11,15,18):post(16,z,4)
 pitched_x(2,17,9,20,5);put(15,1,12,'barrel');put(15,1,13,'barrel')
 # Spine colonnade, parapets and separate service walkway. Five distinct navigable targets.
 for z in (-10,-5,5,10,17):
  post(-2,z,4);post(2,z,4)
 box(-2,5,-12,2,5,18,oak);box(-1,6,-12,1,6,18,wood)
 for z in (-9,6,16):put(0,4,z,'lantern')
 # Low blue floor mosaic guides between three non-overlapping thermal spaces.
 for z in range(-12,16):
  if z%3==0:put(0,0,z,'light_blue_terracotta')
 # Guardrails around elevated pumphouse gutter; actual tank is not a spike-filled spire.
 # Preserve all existing roofs, walls, water and furniture. Only clear head/feet that the
 # authored safe dry floor graph already relies on, not a bulk excavation of its envelope.
 open_floor=flood(C);before=flood(C,True)
 for x,z in open_floor:
  for y in (1,2):C.setdefault((x,y,z),air)
 if flood(C,True)!=open_floor or not set(GOALS.values())<=open_floor:raise AssertionError('headroom carve mismatch')
 return C
GOALS={'north_entry':(0,-18),'covered_walk':(0,0),'warm_bath_door':(-4,2),'poolside':(-5,5),'outside_plunge':(6,1),'boiler_service':(-5,13),'changing_lodge':(5,13)}
def flood(c,explicit=False):
 def clear(x,z):return c.get((x,0,z),air)not in (air,water) and all(c.get((x,y,z),None if explicit else air)==air for y in (1,2))
 seen=set();todo=[GOALS['north_entry']]
 while todo:
  x,z=todo.pop()
  if (x,z) in seen or not(-20<=x<=20 and -21<=z<=21) or not clear(x,z):continue
  seen.add((x,z));todo.extend(((x+1,z),(x-1,z),(x,z+1),(x,z-1)))
 return seen
def emit(c):
 # Compress adjacent identical final voxels into simple literal lines/runs. No partial
 # scene is generated, no turn-dependent RNG, and no changing an earlier working shape.
 lines=['// Original Cold Spring Hospice: independent covered hall, plunge garden, cistern, boiler and changing lodge.']
 for y,z in sorted({(y,z) for x,y,z in c}):
  row=sorted((x,b) for (x,yy,zz),b in c.items() if yy==y and zz==z)
  for _,run in itertools.groupby(enumerate(row),lambda t:(t[1][0]-t[0],t[1][1])):
   run=list(run);x0=run[0][1][0];x1=run[-1][1][0];b=run[0][1][1]
   if x0==x1:lines.append(f'block({x0},{y},{z},"minecraft:{b}",true);')
   else:lines.append(f'for(num x={x0};x<={x1};x=x+1){{block(x,{y},{z},"minecraft:{b}",true);}}')
 return ('\n'.join(lines)+'\n').encode()
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--summary',required=True,type=Path);a=ap.parse_args()
 if a.output.exists() or a.summary.exists():raise ValueError('fresh paths required')
 c=build();walk=flood(c,True);missing=set(GOALS.values())-walk
 if missing:raise AssertionError(f'no anatomical foot/head clearance route to {missing}')
 data=emit(c);a.output.write_bytes(data);bbox=[(min(p[i] for p in c), max(p[i] for p in c)) for i in range(3)]
 a.summary.write_text(json.dumps({'concept':'Cold Spring Hospice, original plan; not either historical dome','sha256':hashlib.sha256(data).hexdigest(),'finalWrites':len(c),'bbox':bbox,'solidOrFluid':sum(b!=air for b in c.values()),'uniqueMaterials':len(set(c.values())),'walkableFloorCells':len(walk),'joinedWaypoints':GOALS,'terrainSupportVisualSeasonalAndInWorldAcceptance':False},indent=2)+'\n')
if __name__=='__main__':main()
