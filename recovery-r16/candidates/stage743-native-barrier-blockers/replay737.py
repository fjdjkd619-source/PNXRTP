import zipfile,io,sys,json,collections,hashlib,re,datetime
b=sys.stdin.buffer.read();digest=hashlib.sha256(b).hexdigest();assert (digest,len(b)) in {('c821a2ae8602d14c512bcafc26fbdb7aa4b813e6758d2f3712fb865bcd9e1aa8',31031123),('9c48a29edff96933ab885e28ae6c0f314278b4e47f9df2820eb56745093b3306',23343655)},'exact original artifact';z=zipfile.ZipFile(io.BytesIO(b));q=json.loads(z.read('pair-evidence/stage737-moving-receipt.json'));assert z.testzip() is None and len(z.namelist())==57 and len(set(z.namelist()))==57
ANSI=re.compile(r'\x1b\[[0-9;]*m')
WAIT=re.compile(r'^([0-9:]+).*?Cross-chunk apply (waiting|ready) chunk=ChunkPos\[x=(-?\d+), z=(-?\d+)\]$')
BAR=re.compile(r'^INFO: \[PNX-Terra\] Cross-chunk barrier pending target=ChunkPos\[x=(-?\d+), z=(-?\d+)\] expected=(\d+) completed=(\d+) acceptedInFlight=(\d+) retryableMissing=(\d+) activeSessions=(\d+) firstMissing=(\[.*\]) inFlightSamples=(\[.*\])$')
NEAR=re.compile(r'^P121_STAGE737 NEAR name=(\S+) center=(-?\d+),(-?\d+) readyMask=(\d+) usedMask=(\d+) demandMask=(\d+) alive=(\w+) survival=(\w+) flying=(\w+) atMs=(\d+) holes=(.*)$')
HOLE=re.compile(r'(-?\d+),(-?\d+):(\w+)/r(-?\d+)/d(\d+)/s(\d+)/q(\w+)/queued(true|false)/drive(-?\d+)/wait((?:-?\d+,-?\d+@-?\d+/\d+)|[a-z]+)/age(\d+)')
deps=collections.Counter();arms={};total=0
for arm,a in q['arms'].items():
 log=ANSI.sub('',z.read(f'pair-evidence/{arm}/server.log').decode()).splitlines()
 near={};waits=collections.defaultdict(list);barriers=collections.defaultdict(list);pop=collections.defaultdict(list);state_counts=collections.Counter();root_counts=collections.Counter();blocker_counts=collections.Counter();span=collections.defaultdict(list);sample_count=0;associate=collections.Counter();age=[];bad=[]
 for i,ln in enumerate(log):
  if m:=NEAR.fullmatch(ln):
   name,cx,cz,ready,used,demand,alive,survival,flying,at,holes=m.groups();k=(name,int(at),f'{cx},{cz}');assert k not in near;near[k]=(i,holes,int(ready),int(used),int(demand))
  if m:=WAIT.fullmatch(ln):
   clock,evt,x,zz=m.groups();waits[(int(x),int(zz))].append((i,evt,clock))
  if m:=BAR.fullmatch(ln):
   x,zz,*stats,missing,inflight=m.groups(); vals=list(map(int,stats)); assert vals[0]==sum(vals[1:]);barriers[(int(x),int(zz))].append((i,vals,missing,inflight))
 for player,p in a['phase'].items():
  for phase,m in p.items():
   for gap in m.get('gapsOverOrEqual3s',[]):
    for o in gap['ownerSamples']:
     for cell in o['cells'].get('native_not_ready',[]):
      total+=1;sample_count+=1;s=cell['nativeSchedulerSnapshot']; dep=s['dependency'];cx,cz=map(int,o['center'].split(','));tx,tz=cell['x'],cell['z'];dx,dz=tx-cx,tz-cz;at=o['atMs'];l,holes,ready,used,demand=near[(player,at,o['center'])];assert holes==o['nativeHoleDiagnostic']
      h=[m.groups() for m in HOLE.finditer(holes) if tuple(map(int,m.groups()[:2]))==(dx,dz)];assert len(h)==1;h=h[0]
      expected=(s['nativeState'],s['viewCeiling'],s['registeredRequestState'],str(s['currentlyQueued']).lower(),s['drivenCeiling'],dep,s['schedulerRequestAgeMillis'])
      got=(h[2],int(h[3]),h[6],h[7],int(h[8]),h[9],int(h[10]));assert got==expected
      assert not ((ready|used|demand)&(1<<((dx+1)*3+dz+1))) and not cell['explicitCompleteDemandObserved'];assert h[4:6]==('0','0')
      cat='|'.join(map(str,expected[:-1]));state_counts[(s['nativeState'],s['registeredRequestState'],s['currentlyQueued'], dep.split('@')[-1])]+=1;root_counts[(tx,tz)]+=1;age.append(s['schedulerRequestAgeMillis'])
      if s['nativeState']!='NEEDS_LIGHTING' or not dep.endswith('@5/8'):continue
      bx,bz=map(int,dep.split('@')[0].split(','));k=(bx,bz);blocker_counts[k]+=1;span[(player,phase,tx,tz,bx,bz)].append(at)
      ws=waits[k]; prior=[x for x in ws if x[0]<l]; nxt=[x for x in ws if x[0]>l]
      last=prior[-1] if prior else None;after=nxt[0] if nxt else None
      if last is None:associate['noPriorWaiting']+=1
      elif last[1]!='waiting':associate['lastEventReady']+=1
      elif after and after[1]=='ready':associate['waitingBeforeReadyAfter']+=1
      else:associate['waitingBeforeNoNextReady']+=1
      priorB=[x for x in barriers[k] if x[0]<l]
      if not priorB:associate['noPriorBarrier']+=1
      else:
       row=priorB[-1]; e,c,a0,r0,active=row[1];associate['priorBarrierEver']+=1
       if r0==0:associate['priorBarrierRetryable0']+=1
       if c+a0+active==e and r0==0:associate['priorBarrierNoRetryableAllKnown']+=1
       if active==0 and a0>0 and r0==0:associate['priorBarrierAcceptedOnly']+=1
       if row[2]=='[]' and row[3]=='[]':associate['noAnchorIdentitiesInPriorBarrier']+=1
      deps[(arm,k)]+=1
 def dct(counter):return {str(k):v for k,v in sorted(counter.items(),key=lambda x:str(x[0]))}
 def sec(a,b):return (int(b[:2])*3600+int(b[3:5])*60+int(b[6:]))-(int(a[:2])*3600+int(a[3:5])*60+int(a[6:]))
 blocks=[]
 for k,n in blocker_counts.items():
  w=waits[k];pairs=[(x,y) for x,y in zip(w,w[1:]) if x[1]=='waiting' and y[1]=='ready']
  ww=[{'line':i+1,'event':e,'time':t} for i,e,t in w]
  p=[{'line':i+1,'expected':v[0],'completed':v[1],'acceptedInFlight':v[2],'retryableMissing':v[3],'activeSessions':v[4],'firstMissing':m,'inFlightSamples':f} for i,v,m,f in barriers[k]]
  blocks.append({'coord':list(k),'observations':n,'waitEvents':ww,'barrierRows':p,'durationsSecondsCoarse':[sec(x[2],y[2]) for x,y in pairs]})
 arms[arm]={'observations':sample_count,'counts':dct(state_counts),'targets':len(root_counts),'distinctBlockers':len(blocker_counts),'associationCounts':dict(associate),'maxRegisteredRequestAgeMillis':max(age,default=0),'longestRepeatedTargetBlockerSampleSpans':[{'key':list(k),'samples':len(v),'spanMs':max(v)-min(v)} for k,v in sorted(span.items(),key=lambda q:max(q[1])-min(q[1]),reverse=True)[:5]],'blockerDetails':sorted(blocks,key=lambda x:x['coord'])}
print(json.dumps({'sha256':hashlib.sha256(b).hexdigest(),'observations':total,'arms':arms},sort_keys=True))
