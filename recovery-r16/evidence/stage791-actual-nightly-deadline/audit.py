import zipfile,io,json,hashlib,struct,ctypes,collections,re,math
from pathlib import Path
C=ctypes.CDLL('libabsl_crc32c.so.20240722')._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE
C.argtypes=[ctypes.c_char_p,ctypes.c_size_t];C.restype=ctypes.c_uint32
assert C(b'123456789',9)==0xe3069283 and C(b'',0)==0
sha=lambda b:hashlib.sha256(b).hexdigest()
maphash=lambda m:sha(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def wal(w):
  offs=0;seq=0;types=collections.Counter();ack={}
  while offs<len(w):
    magic,size=struct.unpack_from('>II',w,offs)
    assert magic==0x50584a31 and size>=14 and offs+12+size<=len(w)
    data=w[offs+8:offs+8+size]
    expected=struct.unpack_from('>I',w,offs+8+size)[0]
    assert C(data,len(data))==expected,(seq,offs)
    ver,typ,actual=struct.unpack_from('>BBQ',data,0);seq+=1
    assert ver==4 and actual==seq
    types[typ]+=1
    if typ==4:
      f=io.BytesIO(data[10:])
      def getn():
        n=int.from_bytes(f.read(4),'big',signed=True)
        assert n>0
        b=f.read(n);assert len(b)==n
        return b.decode()
      world=getn()
      x,z=struct.unpack('>ii',f.read(8))
      digest=getn()
      assert len(digest)==64 and all(t in '0123456789abcdef' for t in digest) and not f.read(1)
      k=f'{x},{z}';row=(world,digest)
      assert k not in ack or ack[k]==row
      ack[k]=row
    offs+=12+size
  assert offs==len(w)
  return seq,dict(types),ack
def raw(log):
  m={}
  for line in log.splitlines():
    if 'DURABLE_PREPHYSICS_PROJECTION_PASS' not in line:continue
    tokens=line.split('DURABLE_PREPHYSICS_PROJECTION_PASS ',1)[1]
    match=re.fullmatch(r'ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})', tokens.strip())
    assert match, tokens
    x,z,n,digest=match.groups(); k=f'{x},{z}';row=[int(n),digest]
    assert k not in m or m[k]==row; m[k]=row
  return m
def verify_prior(b):
  assert sha(b)=='9794d5354ed86f6800ea7f73b09fbd560586d39069b9cd3b8df51ac85fe25df5' and len(b)==11755034
  with zipfile.ZipFile(io.BytesIO(b)) as archive:
    assert archive.testzip() is None and len(archive.namelist())==len(set(archive.namelist()))==19
    raw_report=archive.read('paired-stage747.json')
    assert sha(raw_report)=='228377b40e8d042ba70a88c5bc180500e47cf3818332bd4902bd6e5d0d0cea1d'
    j=json.loads(raw_report);assert j['seed']==999 and j['exactFreshRawAckCommon']==113 and not j['productionAcceptance']
    ret=[]
    for arm in ('off','on'):
      w=archive.read(f'{arm}/fresh-stopped-native.wal');p=archive.read(f'{arm}/fresh-stopped-native.generation-policy')
      seq,types,ack=wal(w);m=raw(archive.read(f'{arm}/offline-fresh.log').decode())
      rep=j['arms'][arm]['fresh']['nativeDurability']
      assert seq==rep['walFrames']==75668 and types.get(4)==113
      assert set(ack)==set(m)=={f'{x},{z}' for x in range(-6,7) for z in range(-6,7) if x*x+z*z<=36}
      assert sha(w)==rep['walSha256'] and sha(p)==rep['receiptSha256']
      assert {k:v[1] for k,v in ack.items()}==rep['acks'] and m==rep['raw'] and all(row[0]=='world|999|dimension=0' for row in ack.values())
      ret.append({'raw':m,'ack':ack,'policySha256':sha(p),'walFrames':seq})
    assert ret[0]==ret[1]
    return ret[0]


COUNTS=re.compile(r'Обёртки запросов: (\d+); входов в ядро: (\d+); отложено до входа: (\d+); COMPLETE\+lighting без hold: (\d+); ошибок/отмен: (\d+)')
PENDING=re.compile(r'Незавершённые собственные запросы: (\d+)/(\d+); память (\d+)%; TPS ([\d.]+)')
LIMITS={'cpu.max':'300000 100000','memory.max':'6442450944','memory.swap.max':'0'}
CIRCLE={f'{x},{z}' for x in range(-6,7) for z in range(-6,7) if x*x+z*z<=36}
assert len(CIRCLE)==113
def validate_deadline(evidence,log,phase):
  lines=log.splitlines();samples=evidence['samples'];attempts=evidence['attempts']
  assert evidence['budgetSeconds']==45 and samples and 1<=len(attempts)<=16
  assert [a['attempt'] for a in attempts]==list(range(1,len(attempts)+1))
  assert all(a['line']<b['line'] and a['monotonic']<=b['monotonic'] for a,b in zip(samples,samples[1:]))
  for i,s in enumerate(samples):
    begin=s['line']-1;end=samples[i+1]['line']-1 if i+1<len(samples) else len(lines)
    end=next(k+1 for k in range(begin,end) if 'Ночной срок:' in lines[k])
    block='\n'.join(lines[begin:end])
    c=COUNTS.findall(block);p=PENDING.findall(block)
    detail=re.findall(r'Статус: (.*)',block);disk=re.findall(r'Ночной диск: (.*)',block);deadline=re.findall(r'Ночной срок: (.*)',block)
    assert len(c)==len(p)==len(detail)==len(disk)==len(deadline)==1
    assert list(map(int,c[0]))==[s[k] for k in ('wrappers','entries','deferred','complete','errors')]
    assert int(p[0][0])==s['pending'] and int(p[0][1])==2 and detail==[s['detail']] and disk==[s['disk']] and deadline==[s['deadline']]
    m=re.fullmatch(r'active remainingSec=(\d+)',s['deadline'])
    assert s['remainingSec']==(int(m[1]) if m else None)
  def command(c,expected):
    assert expected in c['nativeLine'] and c['nativeLine'] in lines[c['line']-1:]
    assert c['sent']<=c['confirmed']
    return lines.index(c['nativeLine'],c['line']-1)
  def seconds(line):
    h,m,s=map(int,line[:8].split(':'));return h*3600+m*60+s
  observed=[];rearmed=False;noRearm=False;expiredRefusal=False;stoppedRefusal=False;summary=[]
  prev=0
  for i,row in enumerate(attempts):
    st=row['start'];stline=command(st,'Режим SPAWN; максимум 2 собственных незавершённых запросов. Радиус спавна: 96 блоков.')
    assert row['priorEntries']==prev
    endtime=attempts[i+1]['start']['sent'] if i+1<len(attempts) else float('inf')
    span=[s for s in samples if st['sent']<=s['monotonic']<endtime]
    if i>0 and any(s['remainingSec'] is not None and s['entries']>prev for s in span):rearmed=True
    if row['activeCommands']:
      assert i==0 and phase=='fresh' and len(row['activeCommands'])==2
      before=row['activeBefore'];after=row['activeAfter'];assert before in samples and after in samples
      assert 15<=before['remainingSec']<=30 and 1<=after['remainingSec']<=before['remainingSec']
      c1,c2=row['activeCommands'];command(c1,'Генератор работает.');command(c2,'Генерация продолжена.')
      assert before['monotonic']<=c1['sent']<=c1['confirmed']<=c2['sent']<=c2['confirmed']<=after['monotonic']
      noRearm=True
    if row.get('finishedArea'):
      assert i==len(attempts)-1
      summary.append({'attempt':row['attempt'],'finishedArea':True,'priorEntries':prev})
      continue
    f,l=row['cutoff'],row['lastHeld'];assert f in samples and l in samples
    ai=samples.index(f);bi=samples.index(l);assert ai<=bi
    e=row['entryCountHeld'];assert f['entries']==e and l['entries']==e==l['complete'] and l['pending']==0
    assert row['observedElapsedFromStartCommand']>=44
    assert math.isclose(row['observedElapsedFromStartCommand'],f['monotonic']-st['sent'],abs_tol=.002)
    assert f['deadline']=='nightly-deadline-reached remainingSec=0' and 'nightly-deadline-reached' in f['detail']
    assert row['stableHoldSeconds']>=5 and l['monotonic']-f['monotonic']>=4.5
    statusline=next(v for v in lines[f['line']-1:] if 'Статус:' in v)
    rough=(seconds(statusline)-seconds(lines[stline]))%86400
    assert rough>=43,rough
    for s in samples[ai:bi+1]:
      assert 'nightly-deadline-reached' in s['detail'] and s['deadline']=='nightly-deadline-reached remainingSec=0'
      assert s['entries']==e and s['errors']==0
    drained=f['entries']>f['complete'] and f['pending']>0
    assert drained==row['acceptedDrainObserved'];observed.append(drained)
    command(row['stop'],'Новые запросы остановлены; уже выданные ядру завершаются штатно.')
    stopped=row['stopped'];assert stopped in samples and stopped['entries']==e==stopped['complete'] and stopped['pending']==0
    assert stopped['deadline']=='nightly-deadline-not-started remainingSec=0'
    if 'expiredCommands' in row:
      assert i==0 and phase=='fresh'
      for c in row['expiredCommands']:command(c,'nightly-deadline-reached; /rtpgen stop, затем явный start для новой попытки.')
      expiredRefusal=True
    if 'stoppedResume' in row:
      assert i==0 and phase=='fresh';command(row['stoppedResume'],'Ночная новая попытка: /rtpgen start, не resume.')
      again=row['stoppedAfterResume'];assert again in samples and again['entries']==e and again['deadline']=='nightly-deadline-not-started remainingSec=0'
      stoppedRefusal=True
    summary.append({'attempt':row['attempt'],'entriesHeld':e,'firstPending':f['pending'],'firstComplete':f['complete'],
      'lastComplete':l['complete'],'elapsedFromCommand':row['observedElapsedFromStartCommand'],'nativeWallSecondsRough':rough,
      'stableHoldSeconds':row['stableHoldSeconds'],'actualDrainObserved':drained})
    prev=e
  assert attempts[-1]['finishedArea']
  assert any(observed)==evidence['acceptedDrainObserved']
  assert (noRearm,expiredRefusal,stoppedRefusal,rearmed)==(evidence['activeNoRearmObserved'],evidence['expiredStartResumeRefused'],evidence['stoppedResumeRefused'],evidence['explicitNewAttemptEntries'])
  if phase=='fresh':assert noRearm and expiredRefusal and stoppedRefusal and rearmed and len(attempts)>1
  return {'directStatusSamples':len(samples),'attempts':summary,'actualDrainObserved':any(observed),
    'activeNoRearmObserved':noRearm,'expiredStartResumeRefused':expiredRefusal,'stoppedResumeRefused':stoppedRefusal,
    'explicitNewAttemptEntries':rearmed}
def validate_phase(z,arm,phase,rep):
  w=z.read(f'{arm}/{phase}-stopped-native.wal');p=z.read(f'{arm}/{phase}-stopped-native.generation-policy')
  log=z.read(f'{arm}/offline-{phase}.log').decode()
  seq,types,ack=wal(w);m=raw(log);d=rep['nativeDurability']
  assert seq==d['walFrames'] and types.get(4)==113 and set(ack)==CIRCLE
  assert sha(w)==d['walSha256'] and sha(p)==d['receiptSha256']
  assert {k:v[1] for k,v in ack.items()}==d['acks'] and m==d['raw'] and all(row[0]=='world|999|dimension=0' for row in ack.values())
  assert set(m)==CIRCLE if phase=='fresh' else not m
  assert rep['nightlyGuard'] is True and rep['deadlineEnabled']==(arm=='on') and rep['overlapPipeline'] is True
  assert rep['candidatePluginSha256']=='4a721156fbb33b182a4ce8ae5757ade17695b38135f151e35e98084ed3719182'
  assert rep['nativeExit']==0 and rep['errors']==0 and rep['pending']==0 and rep['nativeCursorVerified']
  assert rep['requests']==rep['complete'] and rep['wrappers']==rep['requests']+rep['deferredBeforeEntry']
  assert rep['persistedObservations']>=113
  assert rep['requests']>0 if phase=='fresh' else rep['requests']==rep['wrappers']==rep['complete']==0
  assert 'PNXRTP: requested spawn area has verified persisted finalization records.' in log
  prep=[line for line in log.splitlines() if 'IMMUTABLE_BASE_V1_NEW_WORLD_PREPARED ' in line]
  opened=[line for line in log.splitlines() if 'IMMUTABLE_BASE_V1_RUNTIME_OPEN ' in line]
  assert len(prep)==(1 if phase=='fresh' else 0) and len(opened)==1 and all('world=world|999|dimension=0 ' in line for line in prep+opened)
  assert prep==rep['seedIdentityProof']['prepared'] and opened==rep['seedIdentityProof']['opened']
  assert log.splitlines().count('P121_STAGE791_CGROUP_ATTACHED')==1
  assert rep['actualCgroupLimits']==LIMITS and rep['actualJavaCgroup']=={'limits':LIMITS,'cpuAffinity':[0,1,2],'actualJavaExecutable':True}
  for frame in (rep['actualCgroupBefore'],rep['actualCgroupAfter']):
    assert frame['limits']==LIMITS and frame['events']['populated']==0
    assert frame['memoryEvents']['oom']==frame['memoryEvents']['oom_kill']==frame['memoryEvents'].get('oom_group_kill',0)==0
    assert frame['swapCurrentBytes']==0
  after=rep['actualCgroupAfter'];before=rep['actualCgroupBefore']
  assert 0<after['memoryPeakBytes']<=6442450944 and after['cpuStat']['usage_usec']>before['cpuStat']['usage_usec']
  counts=list(map(int,COUNTS.findall(log)[-1]))
  assert counts==[rep[k] for k in ('wrappers','requests','deferredBeforeEntry','complete','errors')]
  pend=PENDING.findall(log)[-1];assert list(map(int,pend[:2]))==[0,2]
  assert 'Ночной диск:' in log and 'Ночной срок:' in log
  assert rep['deadlineFinalStatus']==('nightly-deadline-not-started remainingSec=0' if arm=='on' else 'off')
  markers=[];attemptMarkers=[];attempt=0
  for line in log.splitlines():
    if 'Режим SPAWN; максимум 2 собственных незавершённых запросов. Радиус спавна: 96 блоков.' in line:attempt+=1
    if 'P121_STAGE738_PIPELINE_READ ' not in line:continue
    values=dict(kv.split('=') for kv in line.split('P121_STAGE738_PIPELINE_READ ',1)[1].strip().split())
    mark=[int(values[k]) for k in ('tick','pending','cap','candidates','memory')]
    assert mark[1:3]==[1,2] and 1<=mark[3]<=24 and 0<=mark[4]<65
    markers.append(mark);assert attempt>0;attemptMarkers.append([attempt,*mark])
  assert markers==rep['pipelineMarkers'] and attemptMarkers==rep['pipelineAttemptMarkers']
  assert len({tuple(m[:2]) for m in attemptMarkers})==len(markers) and bool(markers)==(phase=='fresh')
  result={k:rep[k] for k in ('verifiedCursorSeconds','wrappers','requests','deferredBeforeEntry','complete','errors','persistedObservations','runtimeReadySkips','pending','nativeExit','startupSeconds','worldDbBytes','worldTreeBytes','runtimeTotalBytes')}
  result.update(walFrames=seq,walTypes=types,walBytes=len(w),walSHA=sha(w),policySHA=sha(p),ackSHA=maphash(ack),rawSHA=maphash(m),rawProjectedCells=sum(v[0] for v in m.values()),memoryPeakBytes=after['memoryPeakBytes'],pipelineMarkers=len(markers),actualCgroupLimits=LIMITS)
  if arm=='on':result['deadlineSafety']=validate_deadline(rep['deadlineSafety'],log,phase)
  return result,ack,m,w,p
def assess(raw_archive,prior_raw):
  prior=verify_prior(prior_raw)
  with zipfile.ZipFile(io.BytesIO(raw_archive)) as z:
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    h={n:{'sha256':sha(z.read(n)),'bytes':z.getinfo(n).file_size} for n in z.namelist()}
    j=json.loads(z.read('paired-stage791.json'))
    assert j['seed']==999 and j['order']==['on','off'] and j['radiusBlocks']==96 and j['exactFreshRawAckCommon']==113
    assert not j['productionAcceptance'] and not j['actualJoinTested'] and not j['performanceComparisonValid']
    res={};fresh={}
    for arm in ('off','on'):
      paired=j['arms'][arm];assert paired==json.loads(z.read(f'{arm}/offline-native-result.json'))
      res[arm]={};phases={}
      for phase in ('fresh','resume'):
        rep=paired[phase];assert rep==json.loads(z.read(f'{arm}/offline-{phase}-partial.json'))
        stats,ack,m,w,p=validate_phase(z,arm,phase,rep)
        res[arm][phase]=stats;phases[phase]=(ack,m,w,p)
      a,b=phases['fresh'],phases['resume']
      assert a[0]==b[0]==prior['ack'] and a[1]==prior['raw'] and a[2:]==b[2:] and sha(a[3])==prior['policySha256']
      assert paired['priorAckRetained']==113 and paired['coldRawCommonObserved']==paired['newColdAckCount']==0
      fresh[arm]=a
    assert fresh['off'][:2]==fresh['on'][:2] and fresh['off'][3]==fresh['on'][3]
    d=res['on']['fresh']['deadlineSafety']
    assert j['nativeOfflineDeadlineGate']==(d['activeNoRearmObserved'] and d['expiredStartResumeRefused'] and d['stoppedResumeRefused'] and d['explicitNewAttemptEntries'])
    assert j['acceptedDrainAtBoundaryObserved']==d['actualDrainObserved']
    return {'archiveBytes':len(raw_archive),'archiveSHA':sha(raw_archive),'members':h,'arms':res,
      'totalPhysicalWalFrames':sum(v['walFrames'] for arm in res.values() for v in arm.values()),
      'totalPhysicalWalBytes':sum(v['walBytes'] for arm in res.values() for v in arm.values()),
      'commonPriorRawAck':113,'nativeOfflineDeadlineGate':j['nativeOfflineDeadlineGate'],'acceptedDrainAtBoundaryObserved':j['acceptedDrainAtBoundaryObserved'],
      'actualJoinTested':False,'productionAcceptance':False}


if __name__=='__main__':
 import sys
 assert len(sys.argv)==3,'pass Stage791 ZIP followed by exact Stage747 prior ZIP'
 b=Path(sys.argv[1]).read_bytes();prior=Path(sys.argv[2]).read_bytes()
 assert len(b)==11817591 and sha(b)=='f03fcc674df81b85b7ed312facb1fd2c1d7f75769032cb4236765d131d894f71'
 print(json.dumps(assess(b,prior),indent=2,sort_keys=True))
