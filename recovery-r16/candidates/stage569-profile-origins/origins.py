import json,sys,collections,re
from pathlib import Path
events=json.load(open(sys.argv[1]))['recording']['events']
alloc=collections.Counter(); allocclass=collections.Counter(); waits=collections.Counter(); cpu=collections.Counter(); sample=collections.Counter()
classes=collections.Counter()
def cat(name):return 'compute' if name.startswith('ComputeThreadPool') else 'main' if name=='main' else name
def seconds(x):
 if not isinstance(x,str):return 0.0
 m=re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:([0-9.]+)S)?',x)
 return 3600*float(m[1] or 0)+60*float(m[2] or 0)+float(m[3] or 0) if m else 0.0
def frames(v):
 out=[]
 for f in (v.get('stackTrace') or {}).get('frames',[]):
  m=f.get('method') or {};c=m.get('type') or {}
  out.append((c.get('name') or '?').replace('/','.')+'.'+(m.get('name') or '?'))
 return out
for e in events:
 t=e['type'];v=e['values'];th=v.get('sampledThread') or v.get('eventThread') or {};name=cat(th.get('javaName') or th.get('osName') or '?');f=frames(v)
 if t.endswith('ObjectAllocationSample'):
  cl=(v.get('objectClass') or {}).get('name') or '?';weight=int(v.get('weight') or 0);classes[cl]+=weight;allocclass[(name,cl)]+=weight
  # Keep initial frames plus first non-JDK application caller, so collection wrappers do not hide the origin.
  application=next((i for i,x in enumerate(f) if x.startswith(('org.powernukkitx.','com.dfsek.','org.iq80.','org.cloudburst.','com.github.benmanes.'))),None)
  compact=tuple(f[:min(5,len(f))]+([] if application is None or application<5 else f[application:application+4]))
  alloc[(name,cl,compact)]+=weight
 elif t.endswith('ThreadPark') or t.endswith('JavaMonitorEnter'):
  if name in ('compute','main'):waits[(name,t,tuple(f[:12]))]+=seconds(v.get('duration'))
 elif t.endswith('ExecutionSample'):
  sample[name]+=1
  if name in ('compute','main'):
   for x in set(f):cpu[(name,x)]+=1
cold=Path(sys.argv[2]).read_text(errors='replace').splitlines()
ansi=re.compile(r'\x1b\[[0-9;]*m')
idx=[i for i,l in enumerate(cold) if 'Generation diagnostic severity=ERROR' in l or 'Terra population failed for chunk (9, -7)' in l]
lines=sorted({n for i in idx for n in range(max(0,i-4),min(len(cold),i+95))})
print(json.dumps({'mode':sys.argv[3],'samples':sample,'executionInclusive':cpu.most_common(55),'allocationByThreadClass':allocclass.most_common(35),'allocationOriginsWeightedNotRSS':alloc.most_common(55),'topClasses':classes.most_common(25),'waitSeconds':waits.most_common(30),'coldErrors':[(i,ansi.sub('',cold[i])) for i in lines]},indent=2))
assert sample['compute']>0 and alloc and waits
