#!/usr/bin/env python3
"""Independent synthetic contract output and shape replay. No native claim."""
import pathlib,re,sys
ROOT=pathlib.Path(sys.argv[1])
R=re.compile(r'^P121_STAGE783_JOURNAL id=(\d+) outerReturn=(\d+) returns=(\d+(?:,\d+){2}) counts=(\d+(?:,\d+){35}) wallNs=(\d+(?:,\d+){35}) cpuNs=(\d+(?:,\d+){35}) valid=(true|false)$')
S=re.compile(r'^P121_STAGE783_CONTRACT mode=(off|unarmed|on) rows=(\d+) outerRows=17 syntheticElapsedNs=(\d+) clockPairs=100000 clockLoopWallNs=(\d+) clockLoopCpuNs=(\d+) native=false$')
vec=lambda x:list(map(int,x.split(',')))
for mode in ('off','unarmed','on'):
 lines=(ROOT/(mode+'.log')).read_text().splitlines();rows=[];summary=[]
 for l in lines:
  if l.startswith('P121_STAGE783_JOURNAL '):
   m=R.fullmatch(l);assert m,l
   rows.append((int(m[1]),int(m[2]),vec(m[3]),vec(m[4]),vec(m[5]),vec(m[6]),m[7]=='true'))
  elif l.startswith('P121_STAGE783_CONTRACT '):
   m=S.fullmatch(l);assert m and m[1]==mode,l;summary.append(m)
  else:raise AssertionError(l)
 assert len(summary)==1 and int(summary[0][2])==len(rows)
 assert int(summary[0][3])>0 and int(summary[0][4])>0 and 0<=int(summary[0][5])<=int(summary[0][4])
 if mode!='on':assert not rows;continue
 assert [(i,r,ret,v) for i,r,ret,c,w,cpu,v in rows]==[
   (1,2,[1,1,2],True),(5,1,[1,1,0],True),(9,2,[1,1,1],True),
   (13,2,[1,1,2],False),(17,0,[0,0,0],False)]
 def slots(xs):return [int(i in xs) for i in range(12)]
 pre=slots([0,1,2,3,4,5,6]);read=slots([0,1,2,7]);ack=slots(range(12));existing=slots(range(8))
 assert rows[0][3]==pre+read+ack and rows[1][3]==pre+read+[0]*12 and rows[2][3]==pre+read+existing
 for _,_,_,counts,w,cpu,valid in rows:
  assert all(0<=c<=v for c,v in zip(cpu,w))
  assert all(x in (0,1) for x in counts)
  assert all(c==1 or (v==0 and a==0) for c,v,a in zip(counts,w,cpu))
  if not valid:continue
  for x in (w,cpu):
   for j in (0,12,24):
    a=x[j:j+12]
    assert a[4]+a[5]<=a[3] and a[6]<=a[5] and sum(a[k] for k in (3,7,8,9,10,11))<=a[1]
print('P121_STAGE783_CONTRACT_REPLAY offZero=true unarmedZero=true fixedIds=1,5,9,13,17 positive=3 negative=2 exactNestedSums=true noNative=true')
