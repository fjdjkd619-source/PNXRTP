from pathlib import Path
from collections import defaultdict,Counter
import subprocess,json,datetime,re
p=Path(__file__).resolve().parent
b=json.loads((p/'profile-bounds.json').read_text())
assert all(x in b for x in ('join','motion','motionEnd')),b
dt=lambda x:datetime.datetime.fromisoformat(x.replace('Z','+00:00'))
bounds={k:dt(v) for k,v in b.items()}
events='jdk.ExecutionSample,jdk.NativeMethodSample,jdk.ThreadPark,jdk.JavaMonitorEnter,jdk.FileRead,jdk.FileWrite,jdk.ObjectAllocationSample,jdk.GarbageCollection'
raw=json.loads(subprocess.check_output([str(p.parent/'jdk25/bin/jfr'),'print','--json','--stack-depth','48','--events',events,str(p/'motion.jfr')]))
groups=defaultdict(lambda:defaultdict(Counter))
def duration_ms(x):
 m=re.fullmatch(r'PT([0-9.]+)S',x or '')
 return float(m[1])*1000 if m else 0
def name(f):
 m=f.get('method') or {};t=m.get('type') or {}
 return (t.get('name','?')+'.'+m.get('name','?')).replace('/','.')
def thread_category(t):
 if t=='main':return 'main'
 if 'ComputeThreadPool' in t:return 'compute'
 if 'ForkJoin' in t:return 'forkjoin'
 if 'completion' in t.lower():return 'completion'
 if 'Netty' in t:return 'netty'
 if 'journal' in t.lower() or 'wal' in t.lower():return 'journal'
 if 'Level' in t:return 'level'
 return re.sub(r'[- #]\\d+$','',t)
for event in raw['recording']['events']:
 v=event['values'];typ=event['type'];now=dt(v['startTime'])
 phase='motion' if bounds['motion']<=now<=bounds['motionEnd'] else 'join' if bounds['join']<=now<bounds['motion'] else 'other'
 if phase=='other':continue
 thread=v.get('sampledThread') or v.get('eventThread') or {}
 t=thread_category(thread.get('javaName') or thread.get('osName') or 'unknown')
 frames=[name(f) for f in (v.get('stackTrace') or {}).get('frames',[])]
 g=groups[phase+'|'+t+'|'+typ]
 amount=v.get('weight',0) if typ.endswith('ObjectAllocationSample') else duration_ms(v.get('duration')) if typ in ('jdk.ThreadPark','jdk.JavaMonitorEnter','jdk.FileRead','jdk.FileWrite','jdk.GarbageCollection') else 1
 g['count']['events']+=1
 g['weight']['total']+=amount
 if frames:
  g['leaf'][frames[0]]+=amount
  for x in set(frames):g['inclusive'][x]+=amount
  app=next((x for x in frames if x.startswith(('org.powernukkitx.','com.dfsek.terra.'))),None)
  if app:g['application'][app]+=amount
  if typ in ('jdk.ExecutionSample','jdk.NativeMethodSample','jdk.JavaMonitorEnter'):
   g['path'][' > '.join(frames[:10])]+=amount
out={'scope':'observational fresh actual two Bedrock clients, JVM samples only, no Nexuz; sampling and I/O may affect timing','bounds':b,'groups':{k:{a:c.most_common(20 if a not in ('path','inclusive') else 12) for a,c in v.items()} for k,v in groups.items()}}
assert any(k.startswith('motion|') and k.endswith('ExecutionSample') for k in groups),'no motion CPU samples'
(p/'profile.json').write_text(json.dumps(out,indent=2))
for k,v in out['groups'].items():
 if k.startswith('motion|') and ('ExecutionSample' in k or 'JavaMonitorEnter' in k or 'ObjectAllocationSample' in k):print(k,v.get('count'),v.get('application',[])[:8],flush=True)
