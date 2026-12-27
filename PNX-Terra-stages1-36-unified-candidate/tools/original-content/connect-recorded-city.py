#!/usr/bin/env python3
"""Add a compact system of streetfront walks to one exact existing private city. No previous authored cell may change."""
import argparse,collections,csv,gzip,hashlib,heapq,itertools,json,math
from pathlib import Path
PROGRAM='0ca4046749c3bec5008db06b618a435fce86145333918282e49424fc332391a3';CAPTURE='216292868253d3128a6d55ef23645bbd55bf796d5ca9e064d6b7edccb7ac8281'
GATES=((0,-80),(80,0),(0,80),(-80,0));DIR=((0,-1),(-1,0),(0,1),(1,0));air='air';water='water'
def adj(p):
 for dx,dz in DIR:yield p[0]+dx,p[1]+dz
def flood(allowed,root):
 if root not in allowed:return set()
 visited={root};q=[root]
 while q:
  for n in adj(q.pop()):
   if n in allowed and n not in visited:q.append(n);visited.add(n)
 return visited
def floor(c,explicit):
 return {(x,z) for (x,y,z),s in c.items() if y==0 and s not in (water,air) and all(c.get((x,k,z),None if explicit else air)==air for k in (1,2))}
def parts(a):
 left=set(a);out=[]
 while left:
  q=flood(left,min(left));left-=q;out.append(q)
 return out
def representative(c):
 x=sum(p[0] for p in c)/len(c);z=sum(p[1] for p in c)/len(c);return min(c,key=lambda p:((p[0]-x)**2+(p[1]-z)**2,p))
def build(c):
 explicit=floor(c,True);openfloor=floor(c,False)
 rooms=[a for a in parts(explicit) if len(a)>=100];rooms.sort(key=lambda a:representative(a));goals=[representative(a) for a in rooms]
 if len(goals)!=12:raise AssertionError('unexpected floor geometry')
 oldopen=flood(openfloor,GATES[0]);strict=flood(explicit,GATES[0])
 if not set(GATES)<=oldopen or set(goals)&(oldopen|strict):raise AssertionError('unexpected original connectivity')
 def passable(x,z):
  return -80<=x<=80 and -80<=z<=80 and c.get((x,0,z)) not in (air,water) and all(c.get((x,y,z),air)==air for y in (1,2))
 trunk={GATES[0]};pathways=set();summaries=[]
 for i,goal in enumerate([*GATES[1:],*goals]):
  # Find a short route that strongly prefers the existing authored cobbles/floors, never a wall cut.
  # Start at the destination and connect to the growing common network, not twelve spokes through the market.
  prev={goal:None};cost={goal:0};q=[(0,goal)]
  while q:
   d,p=heapq.heappop(q)
   if d!=cost[p]:continue
   if p in trunk:break
   for x,z in adj(p):
    if not passable(x,z):continue
    nd=d+(1 if (x,0,z) in c else 8)
    if nd<cost.get((x,z),10**20):
     cost[x,z]=nd;prev[x,z]=p;heapq.heappush(q,(nd,(x,z)))
  else:raise ValueError('no traversal through existing openings to '+str(goal))
  path=set()
  while p is not None:path.add(p);p=prev[p]
  trunk.update(path);pathways.update(path);summaries.append({'destination':list(goal),'kind':'gate' if i<3 else 'interior','pathCells':len(path)})
 addition={}
 def put(x,y,z,block):
  if (x,y,z) in c:return
  last=addition.setdefault((x,y,z),block)
  if last!=block:raise AssertionError('conflicting new cell')
 # Include a second tread where there is room outside buildings, but no demolition, no paving through water.
 outside=set()
 padcells={(x,z) for x,z in pathways if (x,0,z) not in c}
 for x,z in sorted(padcells):
  other=[n for n in adj((x,z)) if passable(*n) and (n[0],0,n[1]) not in c and n not in pathways]
  if other:outside.add(min(other,key=lambda n:(sum(abs(n[k]) for k in (0,1)),n)))
 for x,z in sorted(pathways|outside):
  if (x,0,z) not in c:
   put(x,-2,z,'stone_bricks');put(x,-1,z,'stone_bricks');put(x,0,z,'cobblestone')
  put(x,1,z,air);put(x,2,z,air)
 updated={**c,**addition};check=flood(floor(updated,True),GATES[0])
 if not(set(GATES)|set(goals))<=check:raise AssertionError('new hostile-filled route still incomplete')
 if not set(c).isdisjoint(addition):raise AssertionError('original cell overwritten')
 if any(abs(x)>80 or abs(z)>80 or not -2<=y<=2 for x,y,z in addition):raise AssertionError('unexpected exterior or vertical change')
 return addition,{'existingFinalRecordedCells':len(c),'previousConnectedInteriorsEvenAssumingUnspecifiedHeadroomAir':sum(p in oldopen for p in goals),'previousExplicitConnectedGates':sum(q in strict for q in GATES),'newGateConnectedHostileFilled':sum(q in check for q in GATES),'newInteriorConnectedHostileFilled':sum(q in check for q in goals),'newRecordedCells':len(addition),'additionalNonair':sum(b!=air for b in addition.values()),'newExplicitAir':sum(b==air for b in addition.values()),'alteredExistingAuthoredCells':0,'explicitConnectedWalkableCells':len(check),'paths':summaries,'interiors':goals,'scope':'Proxy only, y=0 local, four directions and two block explicit dry clearance on authored support. Actual spawn/distribution, elevations, native physics, art and Bedrock review are separate.'}
def load(path):
 with gzip.open(path,'rt')as f:
  r=csv.DictReader(f,delimiter='\t');assert r.fieldnames==['x','y','z','native_state']
  c={}
  for v in r:
   p=(int(v['x']),int(v['y'])-96,int(v['z']));s=v['native_state'].split('[')[0].split(':')[-1]
   if p in c:raise AssertionError('duplicate cell')
   c[p]=s
 return c
def emit(c):
 rows=collections.defaultdict(list)
 for (x,y,z),b in c.items():rows[y,z].append((x,b))
 result=['// PNXRTP: explicit connected streetfronts and sheltered clearance; no original cell overwritten.']
 for (y,z),v in sorted(rows.items()):
  for key,run in itertools.groupby(enumerate(sorted(v)),lambda s:(s[1][0]-s[0],s[1][1])):
   rv=list(run);x0=rv[0][1][0];x1=rv[-1][1][0];block='minecraft:'+key[1]
   result.append(f'block({x0},{y},{z},"{block}",true);' if x0==x1 else f'for(num x={x0};x<={x1};x=x+1){{block(x,{y},{z},"{block}",true);}}')
 return ('\n'+'\n'.join(result)+'\n').encode()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('program','capture','new_program','new_audit'):p.add_argument(name,type=Path)
 a=p.parse_args()
 if a.new_program.exists() or a.new_audit.exists():p.error('new outputs required')
 if hashlib.sha256(a.program.read_bytes()).hexdigest()!=PROGRAM or hashlib.sha256(a.capture.read_bytes()).hexdigest()!=CAPTURE:p.error('unknown inputs')
 c=load(a.capture);addition,r=build(c);raw=a.program.read_bytes()+emit(addition);a.new_program.write_bytes(raw)
 r['originalProgram']=PROGRAM;r['originalCapturedGeometry']=CAPTURE;r['resultProgramSHA256']=hashlib.sha256(raw).hexdigest();a.new_audit.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
