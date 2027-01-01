"""Fixture-only state5 lifecycle, signed native dependency observations."""
import re
from collections import defaultdict, Counter
EVENT=re.compile(r'P121_STATE5_EVENT n=(\d+) kind=([A-Z_0-9]+) x=(-?\d+) z=(-?\d+) at=(\d+) detail=(\S+)')
SAMPLE=re.compile(r'P121_NEAR_STATE5 name=(\S+) begin=(\d+) end=(\d+) pairs=\[(.*?)\]')
PAIR=re.compile(r'(-?\d+),(-?\d+):(-?\d+),(-?\d+)')
REQUIRED=('TASK_SUBMIT','WORKER_ENTRY','REGISTER','BARRIER_READY','PROJECT_REGISTER','PROJECT_SUBMIT','PROJECT_START','PROJECT_END','NATIVE_READY')
TRANSITIONS=set(REQUIRED)|{'ASYNC_DONE','ASYNC_SUSPEND','PROJECT_FAILURE','STATE5_EXIT'}
MISSING=re.compile(r'count=(\d+)/active=(\d+)/inflight=(\d+)/retry=(\d+)/coords=(none|-?\d+,-?\d+(?:;-?\d+,-?\d+){0,3})')
def quant(vals):
 vals=sorted(vals)
 return {'n':len(vals),'p50':round(vals[len(vals)//2],3),'p95':round(vals[min(len(vals)-1,int(.95*len(vals)))],3),'max':round(vals[-1],3)} if vals else {'n':0}
def summarize(log,clients=None):
 rows=[(int(n),k,(int(x),int(z)),int(t),detail) for n,k,x,z,t,detail in EVENT.findall(log)]
 bad=0
 if sorted(r[0] for r in rows)!=list(range(1,len(rows)+1)) or log.count('P121_STATE5_EVENT ')!=len(rows):bad+=1
 dropped=log.count('P121_STATE5_DROPPED')
 for _,k,_,_,detail in rows:
  if k not in TRANSITIONS|{'MISSING'}:bad+=1
  if k=='MISSING':
   m=MISSING.fullmatch(detail)
   if not m:bad+=1;continue
   count,active,inflight,retry,coords=m.groups();coords=[] if coords=='none' else coords.split(';')
   if len(coords)!=min(4,int(count)) or len(set(coords))!=len(coords) or int(active)+int(inflight)+int(retry)>int(count):bad+=1
  if k=='REGISTER' or k=='BARRIER_READY':
   if not detail.isdecimal() or int(detail)<1:bad+=1
  if k=='NATIVE_READY' and detail!='8':bad+=1
 grouped=defaultdict(list)
 for n,k,pos,t,detail in sorted(rows,key=lambda r:(r[3],r[0])):grouped[pos].append((k,t,detail))
 chains=defaultdict(list);counts=Counter();durations=defaultdict(list);orphans=Counter()
 for pos,events in grouped.items():
  current=None
  for e in events:
   kind=e[0]
   if kind=='TASK_SUBMIT':
    if current is not None:counts['partial']+=1
    current=[e];chains[pos].append(current);continue
   if current is None:
    orphans[kind]+=1;continue
   current.append(e)
   if kind in ('NATIVE_READY','STATE5_EXIT'):
    if kind=='STATE5_EXIT':counts['otherExit']+=1;current=None;continue
    core=[v[0] for v in current if v[0] not in ('MISSING','ASYNC_DONE','ASYNC_SUSPEND')]
    asyncs=[v for v in current if v[0] in ('ASYNC_DONE','ASYNC_SUSPEND')]
    tt={k:t for k,t,_ in current}
    dd={k:d for k,_,d in current}
    if tuple(core)!=REQUIRED or len(asyncs)!=1 or dd.get('REGISTER')!=dd.get('BARRIER_READY'):
     counts['invalidComplete']+=1
    else:
     counts['complete']+=1;counts['complete_'+asyncs[0][0]]+=1
     for label,a,b in [('submitToWorker','TASK_SUBMIT','WORKER_ENTRY'),('workerToRegister','WORKER_ENTRY','REGISTER'),('barrierWait','REGISTER','BARRIER_READY'),('closureToProject','BARRIER_READY','PROJECT_REGISTER'),('projectRegistration','PROJECT_REGISTER','PROJECT_SUBMIT'),('projectQueue','PROJECT_SUBMIT','PROJECT_START'),('projectWork','PROJECT_START','PROJECT_END'),('projectEndToNative','PROJECT_END','NATIVE_READY'),('wholeState5','WORKER_ENTRY','NATIVE_READY')]:
      durations[label].append((tt[b]-tt[a])/1e6)
    current=None
  if current is not None:counts['partial']+=1
 bounds={}
 if clients:
  for name,logtxt in clients.items():
   starts={m:int(t) for m,t in re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+) [^\n]* startNanos=(\d+)',logtxt)}
   ends={m:int(t) for m,t in re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) [^\n]* endNanos=(\d+)',logtxt)}
   bounds[name]=[(starts[m],ends[m]) for m in starts if m in ends]
 samples=Counter();observed=Counter();examples=[];motion_coords=set()
 sr=SAMPLE.findall(log)
 if log.count('P121_NEAR_STATE5 ')!=len(sr):bad+=1
 for name,beg,end,pairs in sr:
  beg=int(beg);end=int(end);parsed=PAIR.findall(pairs)
  if end<beg or len(set(parsed))!=len(parsed) or (pairs and ', '.join(','.join(a)+':'+','.join(b) for a,b in [(p[:2],p[2:]) for p in parsed])!=pairs):
   bad+=1;continue
  samples['all']+=1
  motion=any(a<=beg and end<=b for a,b in bounds.get(name,[]))
  if motion:samples['motion']+=1
  category='motion' if motion else 'other'
  for wx,wz,x,z in parsed:
   wait=(int(wx),int(wz));dep=(int(x),int(z))
   if max(abs(wait[0]-dep[0]),abs(wait[1]-dep[1]))!=1:bad+=1;continue
   observed[category+'Observed']+=1
   if motion:motion_coords.add(dep)
   candidates=[chain for chain in chains[dep] if chain[0][1]<=end]
   if not candidates:observed[category+'Unlinked']+=1;continue
   chain=candidates[-1];past=[e for e in chain if e[1]<=beg]
   if not past or any(beg<e[1]<=end and e[0] in TRANSITIONS for e in chain):
    observed[category+'Ambiguous']+=1;continue
   kinds={k for k,_,_ in past}
   if 'NATIVE_READY' in kinds or 'STATE5_EXIT' in kinds or 'PROJECT_FAILURE' in kinds:
    observed[category+'Ambiguous']+=1;continue
   phase=('WAIT_WORKER' if 'WORKER_ENTRY' not in kinds else 'PROJECT_DONE' if 'PROJECT_END' in kinds else 'PROJECT_RUNNING' if 'PROJECT_START' in kinds else 'PROJECT_QUEUED' if 'PROJECT_SUBMIT' in kinds else 'ACTIVATION' if 'PROJECT_REGISTER' in kinds else 'CLOSURE_READY' if 'BARRIER_READY' in kinds else 'BARRIER_WAIT' if 'REGISTER' in kinds else 'BEFORE_REGISTER')
   observed[category+'Linked']+=1;observed[category+'At_'+phase]+=1
   if 'ASYNC_SUSPEND' in kinds:observed[category+'SuspendedWitness']+=1
   missing=[(t,d) for k,t,d in past if k=='MISSING']
   if motion and len(examples)<16:
    examples.append({'player':name,'wait':wait,'dep':dep,'stage':phase,'suspendedMarker':'ASYNC_SUSPEND' in kinds,'ageMs':round((beg-chain[0][1])/1e6,3),'lastMissingSnapshot':missing[-1][1] if missing and phase=='BARRIER_WAIT' else None,'lastMissingAgeMs':round((beg-missing[-1][0])/1e6,3) if missing and phase=='BARRIER_WAIT' else None})
 return {'events':len(rows),'kinds':dict(Counter(r[1] for r in rows)),'malformed':bad,'dropped':dropped,'chains':dict(counts),'orphanEvents':dict(orphans),'timingMs':{k:quant(v) for k,v in durations.items()},'samples':dict(samples),'observed':dict(observed),'distinctMotionDependencies':len(motion_coords),'examples':examples,'motionStatus':'positive' if observed['motionLinked'] else ('observed-unlinked' if observed['motionObserved'] else 'no-state5-witness')}
def contracts():
 kinds=['TASK_SUBMIT','WORKER_ENTRY','REGISTER','ASYNC_SUSPEND','MISSING','BARRIER_READY','PROJECT_REGISTER','PROJECT_SUBMIT','PROJECT_START','PROJECT_END','NATIVE_READY']
 detail={'REGISTER':'9','BARRIER_READY':'9','NATIVE_READY':'8','ASYNC_SUSPEND':'5','MISSING':'count=2/active=1/inflight=0/retry=1/coords=-1,2;0,2'}
 rows=[f'P121_STATE5_EVENT n={n} kind={k} x=-1 z=3 at={100*n} detail={detail.get(k,"0")}' for n,k in enumerate(kinds,1)]
 sample='P121_NEAR_STATE5 name=R16FixtureA begin=510 end=520 pairs=[-2,3:-1,3]'
 client={'R16FixtureA':'LOCAL_MOTION_PHASE_START mode=slow-flight sample startNanos=200\nLOCAL_MOTION_PHASE_END mode=slow-flight sample endNanos=900'}
 r=summarize('\n'.join(rows+[sample]),client)
 assert r['chains']['complete']==1 and r['observed']['motionAt_BARRIER_WAIT']==1 and r['observed']['motionSuspendedWitness']==1 and not r['malformed']
 assert r['examples'][0]['lastMissingSnapshot']==detail['MISSING']
 amb=summarize('\n'.join(rows+[sample.replace('510 end=520','590 end=620')]),client)
 assert amb['observed']['motionAmbiguous']==1
 assert summarize('\n'.join(rows),client)['motionStatus']=='no-state5-witness'
 assert summarize('\n'.join(rows[1:]),client)['malformed']
 assert summarize('\n'.join(rows+['P121_STATE5_DROPPED']),client)['dropped']==1
 print('P121_STATE5_PARSER_CONTRACT_PASS')
if __name__=='__main__':contracts()
