#!/usr/bin/env python3
"""Compare only the full explicitly named 30-view/56-lighting/306-source closure; never substitute for native CRC+DB validation."""
import argparse, importlib.util, json, os, sys
from pathlib import Path
r=Path(__file__).resolve().with_name('compare-stopped-wal-projections.py');s=importlib.util.spec_from_file_location('wal_projection',r);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def scopes():
 visible={(x,z) for x in range(-2,4) for z in range(-2,3)};lighting={(x+i,z+j) for x,z in visible for i in (-1,0,1) for j in (-1,0,1)};required=set().union(*(m.closure(q,80) for q in lighting));assert (len(visible),len(lighting),len(required))==(30,56,306);return visible,lighting,required
def summary(aw,bw,visible,lighting,req):
 _,_,ah,aa,au=aw;_,_,bh,ba,bu=bw;both=ah.keys()&bh.keys();missA=req-ah.keys();missB=req-bh.keys();changed={q for q in both if ah[q]!=bh[q]};ackMissing=visible-(aa.keys()&ba.keys());ackChanged={q for q in visible&aa.keys()&ba.keys() if aa[q]!=ba[q]};return {'requiredSourceClosure':len(req),'lightingProjectionTargets':len(lighting),'visibleTargets':len(visible),'missingSourceLeft':len(missA),'missingSourceRight':len(missB),'differingRequiredSourceHistories':len(changed&req),'leftOnlyCompletedOutsideThisClosure':len((ah.keys()-bh.keys())-req),'rightOnlyCompletedOutsideThisClosure':len((bh.keys()-ah.keys())-req),'commonNonRequiredSourceHistoriesDiffer':len(changed-req),'missingVisibleReceipts':len(ackMissing),'differentVisibleReceipts':len(ackChanged),'unfinishedAllLeftAndRight':[au,bu]}
def run(a,b):
 for p in (a,b):
  if not p.is_file() or not 1<=p.stat().st_size<=512*1024*1024:raise ValueError('only stopped v4 test WALs up to 512MiB')
 v,l,r=scopes();A=m.scan(a,80);B=m.scan(b,80)
 if A[0]!=B[0] or A[0]!=b'world|20261227|dimension=0':raise ValueError('requires the same known disposable world identity')
 j=summary(A,B,v,l,r);complete={q for q in l if m.closure(q,80)<=A[2].keys() and m.closure(q,80)<=B[2].keys()};_,_,aw=m.physical(a,set(),complete);_,_,bw=m.physical(b,set(),complete);diffs=m.diff(aw,bw);pieces={}
 for cells,name in zip(diffs,('leftOnly','rightOnly','stateDifferent')):
  for x,y,z,layer in cells:
   bucket=pieces.setdefault(f'{x>>4},{z>>4}',{});bucket[name]=bucket.get(name,0)+1
 j.update(verifiedProjectionClosures=len(complete),physicalWinnerCellsLeft=len(aw),physicalWinnerCellsRight=len(bw),layer1WinnerCellsLeft=sum(c[3]==1 for c in aw),layer1WinnerCellsRight=sum(c[3]==1 for c in bw),projectionWinnerCellDifferences=sum(map(len,diffs)),perProjectionDeltas=pieces,scope='pre-network fixed 2-view test; CRC, native finalization and DB physical payload must be verified separately in each closed world')
 j['equalInCompleteOrdinaryViewScope']=not any(j[x] for x in ('missingSourceLeft','missingSourceRight','differingRequiredSourceHistories','missingVisibleReceipts','differentVisibleReceipts','projectionWinnerCellDifferences')) and len(complete)==56
 return j
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('left',type=Path);p.add_argument('right',type=Path);p.add_argument('--require-equal',action='store_true');a=p.parse_args();j=run(a.left,a.right);print(json.dumps(j,indent=2));sys.exit(int(a.require_equal and not j['equalInCompleteOrdinaryViewScope']))
