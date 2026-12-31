from pathlib import Path
from collections import defaultdict
import subprocess,json,datetime
p=Path(__file__).resolve().parent
b=json.loads((p/'profile-bounds.json').read_text())
assert all(x in b for x in ('join','motion','motionEnd')),b
assert (p/'motion.jfr').stat().st_size>0,'recording absent'
def utc(x):return datetime.datetime.fromisoformat(x).astimezone(datetime.timezone.utc).isoformat().replace('+00:00','Z')
cmd=[str(p.parent/'jdk25/bin/java'),'-Xmx256m',str(p/'StreamMotionProfile.java'),str(p/'motion.jfr'),*(utc(b[k]) for k in ('join','motion','motionEnd'))]
groups=defaultdict(lambda:defaultdict(list));total=accepted=0
with subprocess.Popen(cmd,stdout=subprocess.PIPE,text=True) as proc:
 for line in proc.stdout:
  fields=line.rstrip('\n').split('\t')
  if fields[0]=='TOTAL':total,accepted=map(int,fields[1:])
  elif fields[0]=='ROW':
   _,group,kind,name,weight=fields;groups[group][kind].append([name,int(weight)])
  else:raise RuntimeError('unexpected profiler row '+line[:120])
 if proc.wait()!=0:raise RuntimeError('streaming JFR profile failed')
out={'scope':'observational actual native dual fresh motion; no Nexuz; JFR diagnostics only','bounds':b,'totalEvents':total,'acceptedEvents':accepted,'units':'CPU sample count; allocation byte estimate; monitor/park/file/GC nanoseconds','groups':groups}
assert any(k.startswith('motion|') and k.endswith('ExecutionSample') for k in groups),'no motion samples'
(p/'profile.json').write_text(json.dumps(out,indent=2))
for k,v in groups.items():
 if k.startswith('motion|') and ('ExecutionSample' in k or 'JavaMonitorEnter' in k or 'ObjectAllocationSample' in k):print(k,v.get('count'),v.get('application',[])[:10],flush=True)
