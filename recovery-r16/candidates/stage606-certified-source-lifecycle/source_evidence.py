"""Exact bounded missing-source/native lifecycle evidence; never infer a live state from stale diagnostics."""
import re,base64
from collections import Counter,defaultdict
from state5_evidence import EVENT as BARRIER_EVENT,SAMPLE,PAIR,TRANSITIONS,quant
EVENT=re.compile(r'P121_SOURCE_EVENT n=(\d+) kind=([A-Z_]+) x=(-?\d+) z=(-?\d+) at=(\d+) detail=(\S+)')
SOLE=re.compile(r'count=1/active=0/inflight=1/retry=0/coords=(-?\d+),(-?\d+)')
DIAG=re.compile(r'GenerationDiagnostic\[chunkState=(\w+), demandTarget=(\w+), requestState=(\w+), queued=(true|false), pendingCount=(\d+), inFlightCount=(\d+), drivenChunkCount=(\d+), driveScheduled=(true|false), drivenCeiling=(-?\d+), view=(true|false), suspended=(\d+), ageMillis=(\d+), deferrals=(\d+), dependency=(.*?)\]$')
def classify(d):
 if d['chunkState']=='null':return 'UNLOADED'
 if d['chunkState'] in ('NEEDS_POPULATION','POPULATING','NEEDS_CFRD','CFRD','NEEDS_LIGHTING','LIGHTING','NEEDS_COMPLETION','COMPLETING','COMPLETE'):return 'POST_ANCHOR_OR_RACE'
 if d['chunkState'] in ('GENERATING','STRUCTURE_PP'):return 'ACTIVE_'+d['chunkState']
 if d['queued']=='true':return 'QUEUED_'+d['requestState']
 if d['demandTarget']!='null':return 'DEMAND_'+('DEPENDENCY' if '@' in d['dependency'] else d['chunkState'])
 return 'OTHER_OR_RACE'
def summarize(log,clients=None):
 rows=[(int(n),k,(int(x),int(z)),int(t),detail) for n,k,x,z,t,detail in EVENT.findall(log)]
 bad=0
 if sorted(r[0] for r in rows)!=list(range(1,len(rows)+1)) or log.count('P121_SOURCE_EVENT ')!=len(rows):bad+=1
 dropped=sum(log.count(x) for x in ('P121_SOURCE_DROPPED','P121_SOURCE_WATCH_CAPPED','P121_SOURCE_PLAN_CAPPED'))
 grouped=defaultdict(list);observed=Counter();snapCounts=Counter();laneCounts=Counter();entryLanes=Counter();timings=defaultdict(list);errors=0
 for n,k,pos,t,detail in sorted(rows,key=lambda a:(a[3],a[0])):
  if k=='SNAPSHOT':
   try:
    begin,end,encoded=detail.split('/');b,e=int(begin),int(end)
    string=base64.urlsafe_b64decode(encoded+'='*((-len(encoded))%4)).decode()
    m=DIAG.fullmatch(string)
    if not m or not(b<=e<=t):raise ValueError(string)
    d=dict(zip(('chunkState','demandTarget','requestState','queued','pendingCount','inFlightCount','drivenChunkCount','driveScheduled','drivenCeiling','view','suspended','ageMillis','deferrals','dependency'),m.groups()))
    d['classification']=classify(d);d['begin']=b;d['end']=e;snapCounts[d['classification']]+=1
    grouped[pos].append((k,t,d))
   except Exception:bad+=1
  elif k=='SUBMIT':
   m=re.fullmatch(r'(0|2)/(1|3)/(ordinary|preferred|oldest|overflow)/(-?\d+)/(-?\d+)/(none|-?\d+)',detail)
   if not m:bad+=1;continue
   st,active,lane,slot,ordinary,debt=m.groups()
   if int(active)!=int(st)+1 or (lane in ('ordinary','overflow'))!=(slot=='-1'):bad+=1
   laneCounts[st+'_'+lane]+=1
   grouped[pos].append((k,t,{'stable':int(st),'lane':lane,'slot':int(slot),'ordinaryScore':int(ordinary),'certifiedScore':None if debt=='none' else int(debt)}))
  elif k in ('ENTRY','STATE','FUTURE'):
   regex={'ENTRY':r'(0|2)/(1|3)','STATE':r'(1|3)/(\d+)','FUTURE':r'(0|2)/(true|false)'}[k]
   if not re.fullmatch(regex,detail):bad+=1
   grouped[pos].append((k,t,detail))
  elif k=='SNAPSHOT_ERROR':errors+=1
  else:bad+=1
 for pos,events in grouped.items():
  starts={};entries={};submittedLanes={}
  for k,t,d in events:
   if k=='SUBMIT':starts[d['stable']]=t;submittedLanes[d['stable']]=d['lane'];entries.pop(d['stable'],None)
   elif k=='ENTRY':
    st=int(d.split('/')[0]);entries[st]=t
    if st in starts:
     timings['submitToEntry_'+str(st)].append((t-starts[st])/1e6);entryLanes[str(st)+'_'+submittedLanes[st]]+=1
   elif k=='STATE':
    a,b=map(int,d.split('/'))
    if b==a+1 and a-1 in entries:timings['entryToStable_'+str(b)].append((t-entries[a-1])/1e6)
    if a==3 and b==4:observed['actualAnchorStable4']+=1
    starts.pop(a-1,None);entries.pop(a-1,None);submittedLanes.pop(a-1,None)
 barrier=defaultdict(list)
 for n,k,x,z,t,detail in BARRIER_EVENT.findall(log):barrier[(int(x),int(z))].append((k,int(t),detail))
 for r in barrier.values():r.sort(key=lambda x:x[1])
 bounds={}
 for name,l in (clients or {}).items():
  starts={m:int(t) for m,t in re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+) [^\n]* startNanos=(\d+)',l)}
  ends={m:int(t) for m,t in re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) [^\n]* endNanos=(\d+)',l)}
  bounds[name]=[(starts[m],ends[m]) for m in starts if m in ends]
 examples=[];linkedcoords=set()
 for name,beg,end,pairs in SAMPLE.findall(log):
  beg=int(beg);end=int(end)
  if not any(a<=beg and end<=b for a,b in bounds.get(name,[])):continue
  for wx,wz,x,z in PAIR.findall(pairs):
   dep=(int(x),int(z));prior=[r for r in barrier[dep] if r[1]<=beg]
   if not prior:continue
   start=max((t for k,t,d in prior if k=='TASK_SUBMIT'),default=-1)
   history=[r for r in prior if r[1]>=start]
   if start<0 or any(k in ('BARRIER_READY','STATE5_EXIT','NATIVE_READY','PROJECT_FAILURE') for k,t,d in history):continue
   if any(beg<t<=end and k in TRANSITIONS|{'MISSING'} for k,t,d in barrier[dep]):observed['ambiguousBarrier']+=1;continue
   m=[(t,d) for k,t,d in history if k=='MISSING']
   if not m:continue
   mt,detail=m[-1];sole=SOLE.fullmatch(detail)
   if not sole:continue
   pos=tuple(map(int,sole.groups()));observed['motionSoleMissing']+=1
   if beg-mt>1_500_000_000:observed['staleBarrierSnapshot']+=1;continue
   diary=grouped[pos];snaps=[d for k,t,d in diary if k=='SNAPSHOT' and d['end']<=beg]
   if not snaps:observed['sourceUnlinked']+=1;continue
   d=snaps[-1];age=(beg-d['end'])/1e6
   if age>1000:observed['staleSourceSnapshot']+=1;continue
   if any(d['end']<t<=end and k in ('SUBMIT','ENTRY','STATE') for k,t,a in diary):observed['ambiguousSourceTransition']+=1;continue
   if d['classification']=='POST_ANCHOR_OR_RACE':observed['sourceAlreadyAdvancedOrRace']+=1;continue
   observed['motionSourceLinked']+=1;observed['motion_'+d['classification']]+=1;linkedcoords.add(pos)
   prev=[a for k,t,a in diary if k=='SUBMIT' and t<=beg]
   if len(examples)<24:examples.append({'player':name,'wait':[int(wx),int(wz)],'dependency':dep,'soleSource':pos,'barrierSnapshotAgeMs':round((beg-mt)/1e6,3),'sourceSnapshotAgeMs':round(age,3),'diagnostic':d,'lastObservedNativeSubmit':prev[-1] if prev else None})
 return {'events':len(rows),'malformed':bad,'dropped':dropped,'snapshotErrors':errors,'snapshotClasses':dict(snapCounts),'nativeSubmitAttemptClasses':dict(laneCounts),'entryConfirmedClasses':dict(entryLanes),'observed':dict(observed),'distinctLinkedSourceCoords':len(linkedcoords),'timingMs':{k:quant(v) for k,v in timings.items()},'examples':examples,'motionStatus':'positive' if observed['motionSourceLinked'] else ('observed-unlinked' if observed['motionSoleMissing'] else 'no-sole-source-witness')}
def contracts():
 detail='GenerationDiagnostic[chunkState=NEEDS_STRUCTURE_PP, demandTarget=NEEDS_POPULATION, requestState=NEEDS_STRUCTURE_PP, queued=true, pendingCount=4, inFlightCount=2, drivenChunkCount=8, driveScheduled=false, drivenCeiling=4, view=false, suspended=1, ageMillis=2000, deferrals=1, dependency=independent]'
 b64=base64.urlsafe_b64encode(detail.encode()).decode().rstrip('=')
 sample='P121_NEAR_STATE5 name=A begin=510 end=520 pairs=[-1,2:0,2]'
 c={'A':'LOCAL_MOTION_PHASE_START mode=slow-flight sample startNanos=200\nLOCAL_MOTION_PHASE_END mode=slow-flight sample endNanos=900'}
 rows=['P121_STATE5_EVENT n=1 kind=TASK_SUBMIT x=0 z=2 at=100 detail=5','P121_STATE5_EVENT n=2 kind=REGISTER x=0 z=2 at=200 detail=9','P121_STATE5_EVENT n=3 kind=MISSING x=0 z=2 at=300 detail=count=1/active=0/inflight=1/retry=0/coords=4,-2','P121_SOURCE_EVENT n=1 kind=SNAPSHOT x=4 z=-2 at=350 detail=310/340/'+b64]
 r=summarize('\n'.join(rows+[sample]),c);assert r['observed']['motionSourceLinked']==1 and r['observed']['motion_QUEUED_NEEDS_STRUCTURE_PP']==1 and not r['malformed']
 r=summarize('\n'.join(rows+[sample,'P121_SOURCE_EVENT n=2 kind=SUBMIT x=4 z=-2 at=515 detail=2/3/oldest/1/10/4']),c);assert r['observed']['ambiguousSourceTransition']==1 and not r['malformed']
 assert summarize('\n'.join(rows[3:]),c)['motionStatus']=='no-sole-source-witness'
 assert summarize('\n'.join(rows+['P121_SOURCE_DROPPED']),c)['dropped']==1
 print('P121_SOURCE_PARSER_CONTRACT_PASS')
if __name__=='__main__':contracts()
