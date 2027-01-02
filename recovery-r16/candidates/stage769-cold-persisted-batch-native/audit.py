import zipfile,io,json,hashlib,struct,ctypes,collections,re,math,sys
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
PHASES=('fresh','resume','mixed','mixed-resume')
WORLD='world|20261228|dimension=0'
LIMITS={'cpu.max':'300000 100000','memory.max':'6442450944','memory.swap.max':'0'}
JAR='2a909b52574b8e081b274a26e3bd602a2f74ea71d455c4d1a7cbd65280851941'
def circle(r):return {f'{x},{z}' for x in range(-r,r+1) for z in range(-r,r+1) if x*x+z*z<=r*r}
OLD=circle(6);EXPANDED=circle(7);NEW=EXPANDED-OLD
assert len(OLD)==113 and len(EXPANDED)==149 and len(NEW)==36
def archive(source,wanted_sha,wanted_len):
  b=Path(source).read_bytes()
  assert sha(b)==wanted_sha and len(b)==wanted_len
  z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  return z
def direct(z,arm,phase,rep):
  w=z.read(f'{arm}/{phase}-stopped-native.wal');p=z.read(f'{arm}/{phase}-stopped-native.generation-policy')
  log=z.read(f'{arm}/offline-{phase}.log').decode();seq,types,ack=wal(w);m=raw(log)
  d=rep['nativeDurability']
  assert sha(w)==d['walSha256'] and sha(p)==d['receiptSha256'] and seq==d['walFrames']
  assert all(row[0]==WORLD for row in ack.values()) and d['ackWorlds']==[WORLD]
  assert {k:v[1] for k,v in ack.items()}==d['acks'] and m==d['raw']
  return w,p,seq,types,ack,m,log
def prior(source):
  with archive(source,'b96e63f50f3f38038855a10eed835915733838d96d7b6db866b95338eb5b46e5',13303205) as z:
    body=z.read('paired-stage747.json')
    assert sha(body)=='7e591c2099c314bf010bf88afe93846245b84da7ba969a12b87758fff394073b'
    report=json.loads(body);assert report['seed']==20261228 and report['exactFreshRawAckCommon']==113 and not report['productionAcceptance']
    ret=[]
    for arm in ('off','on'):
      w,p,seq,types,ack,m,_=direct(z,arm,'fresh',report['arms'][arm]['fresh'])
      cw,cp,cseq,ctypes,cack,cm,_=direct(z,arm,'resume',report['arms'][arm]['resume'])
      assert set(ack)==set(m)==OLD and types[4]==113
      assert w==cw and p==cp and seq==cseq and types==ctypes and ack==cack and not cm
      assert report['arms'][arm]['resume']['requests']==report['arms'][arm]['resume']['wrappers']==report['arms'][arm]['resume']['complete']==0
      ret.append((ack,m,p,seq+cseq,len(w)+len(cw)))
    assert ret[0][:3]==ret[1][:3]
    ack,m,p,_,_=ret[0]
    assert sha(p)=='268e1c46d2f1355de56b3f9f00ce29e494b0cbeee01543f821a08e9c34888d58'
    assert maphash(ack)=='ff3621f1dd51cd8b1e0465175b80524c7c32c56289ff166253ccc7b35350154f'
    assert maphash(m)=='9009d7997a29d3975dcd10c6ef99cc268eb2da419410f1af4afc0123ecd2a85f' and sum(v[0] for v in m.values())==133406
    assert sum(v[3] for v in ret)==306936 and sum(v[4] for v in ret)==137633052
    return ack,m,p,sum(v[3] for v in ret),sum(v[4] for v in ret)
def markers(log):
  # Independent parser: field names, value conversion and ordering from literal native lines.
  stage738=[];reads=[];results=[];abandoned=[];pending=None
  for line in log.splitlines():
    for label in ('P121_STAGE738_PIPELINE_READ','P121_STAGE762_BATCH_READ','P121_STAGE762_BATCH_RESULT'):
      if label+' ' not in line:continue
      fields=dict(part.split('=') for part in line.split(label+' ',1)[1].split())
      if label.startswith('P121_STAGE738'):
        assert set(fields)=={'tick','pending','cap','candidates','memory'}
        row=[int(fields[k]) for k in ('tick','pending','cap','candidates','memory')]
        assert row[1:3]==[1,2] and 1<=row[3]<=24 and 0<=row[4]<65
        stage738.append(row)
      elif label.endswith('READ'):
        assert set(fields)=={'tick','coords','pending','cap'}
        row={k:int(fields[k]) for k in ('tick','coords')}
        assert fields['pending']=='0' and fields['cap']=='2' and 1<=row['coords']<=24
        if pending is not None:abandoned.append(pending)
        reads.append(row);pending=row
      else:
        assert set(fields)=={'tick','accepted'} and fields['accepted'] in ('true','false') and pending is not None
        row={'tick':int(fields['tick']),'readTick':pending['tick'],'coords':pending['coords'],'accepted':fields['accepted']=='true'}
        assert row['tick']>row['readTick'];results.append(row);pending=None
  if pending is not None:abandoned.append(pending)
  assert len({m[0] for m in stage738})==len(stage738)
  assert len({m['tick'] for m in reads})==len(reads) and len({m['tick'] for m in results})==len(results)
  return stage738,{'reads':reads,'results':results,'abandoned':abandoned}
def verify_phase(z,arm,phase,rep,prior_ack,prior_raw,prior_policy):
  w,p,seq,types,ack,m,log=direct(z,arm,phase,rep)
  wanted=OLD if phase in ('fresh','resume') else EXPANDED
  wanted_raw=OLD if phase=='fresh' else NEW if phase=='mixed' else set()
  radius=96 if phase in ('fresh','resume') else 112
  req={'fresh':112,'resume':0,'mixed':36,'mixed-resume':0}[phase]
  assert set(ack)==wanted and types[4]==len(wanted) and set(m)==wanted_raw
  assert p==prior_policy and {k:ack[k] for k in wanted&OLD}=={k:prior_ack[k] for k in wanted&OLD} and {k:m[k] for k in wanted_raw&OLD}=={k:prior_raw[k] for k in wanted_raw&OLD}
  assert rep['priorStage747AckExact']==len(wanted&OLD) and rep['priorStage747NewRawExact']==len(wanted_raw&OLD)
  assert rep['candidatePluginSha256']==JAR and rep['stage738Pipeline'] is True and rep['stage762Pipeline']==(arm=='on')
  assert rep['requests']==rep['complete']==req and rep['wrappers']==req+rep['deferredBeforeEntry']
  assert rep['errors']==rep['pending']==rep['nativeExit']==0 and rep['nativeCursorVerified']
  assert rep['persistedObservations']>=len(wanted) and rep['radiusBlocks']==radius and rep['expectedUniqueCursorTargets']==len(wanted)
  if not req:assert rep['wrappers']==rep['deferredBeforeEntry']==0 and not m
  lines=log.splitlines()
  starts=[l for l in lines if f'Режим SPAWN; максимум 2 собственных незавершённых запросов. Радиус спавна: {radius} блоков.' in l]
  complete=[l for l in lines if 'PNXRTP: requested spawn area has verified persisted finalization records.' in l]
  assert len(starts)==len(complete)==1
  seconds=lambda line:sum(int(v)*m for v,m in zip(line[:8].split(':'),(3600,60,1)))
  elapsed=(seconds(complete[0])-seconds(starts[0]))%86400
  assert abs(elapsed-rep['verifiedCursorSeconds'])<=2.0
  final=re.findall(r'Обёртки запросов: (\d+); входов в ядро: (\d+); отложено до входа: (\d+); COMPLETE\+lighting без hold: (\d+); ошибок/отмен: (\d+)',log)[-1]
  assert list(map(int,final))==[rep[k] for k in ('wrappers','requests','deferredBeforeEntry','complete','errors')]
  persisted=re.findall(r'Подтверждённые записи DONE в LevelDB \(наблюдения, не уникальный итог мира\): (\d+); готовые в памяти: (\d+)',log)[-1]
  assert list(map(int,persisted))==[rep['persistedObservations'],rep['runtimeReadySkips']]
  prep=[l for l in lines if 'IMMUTABLE_BASE_V1_NEW_WORLD_PREPARED ' in l]
  opened=[l for l in lines if 'IMMUTABLE_BASE_V1_RUNTIME_OPEN ' in l]
  assert len(prep)==(1 if phase=='fresh' else 0) and len(opened)==1 and all(f'world={WORLD} ' in l for l in prep+opened)
  assert prep==rep['seedIdentityProof']['prepared'] and opened==rep['seedIdentityProof']['opened']
  assert rep['actualCgroupLimits']==LIMITS and rep['actualJavaCgroup']=={'limits':LIMITS,'cpuAffinity':[0,1,2],'actualJavaExecutable':True}
  assert rep['physicalCpuAffinity']==[0,1,2] and lines.count('P121_STAGE769_CGROUP_ATTACHED')==1
  before,after=rep['actualCgroupBefore'],rep['actualCgroupAfter']
  for frame in (before,after):
    assert frame['limits']==LIMITS and frame['events']['populated']==frame['swapCurrentBytes']==0
    assert frame['memoryEvents']['oom']==frame['memoryEvents']['oom_kill']==frame['memoryEvents'].get('oom_group_kill',0)==0
  assert 0<after['memoryPeakBytes']<=6442450944 and after['cpuStat']['usage_usec']>before['cpuStat']['usage_usec']
  base,extra=markers(log)
  assert base==rep['pipelineMarkers'] and extra==rep['stage762Diagnostic']
  stats={k:rep[k] for k in ('verifiedCursorSeconds','wrappers','requests','deferredBeforeEntry','complete','errors','persistedObservations','runtimeReadySkips','pending','nativeExit','startupSeconds','actualCgroupLimits','actualJavaCgroup','actualCgroupBefore','actualCgroupAfter','stage762Issues')}
  stats.update({'actualDirectWallSecondsRough':elapsed,'actualRawCells':sum(v[0] for v in m.values()),'ackCount':len(ack),'rawCount':len(m),'walFrames':seq,'walBytes':len(w),'walSha256':sha(w),'policySha256':sha(p),'walTypes':types,'rawCanonicalSha256':maphash(m),'ackCanonicalSha256':maphash(ack),'stage738Markers':len(base),'stage762Diagnostic':extra})
  return stats,(w,p,ack,m)
def assess(source,wanted_sha,wanted_len,prior_source):
  prior_ack,prior_raw,prior_policy,prior_frames,prior_bytes=prior(prior_source)
  with archive(source,wanted_sha,wanted_len) as z:
    report=json.loads(z.read('paired-stage769.json'));assert report['seed']==20261228 and not report['productionAcceptance'] and report['order']==['on','off']
    assert report['exactFreshRawAckCommon']==113 and report['exactMixedCombinedRawAckCommon']==149 and report['mixedNewRawAckCommon']==36 and report['priorStage747RawAckExact']==113 and report['priorMixedNewReferenceCount']==0
    results={};sets={};frames=0;bytes_=0
    for a in ('off','on'):
      arm=report['arms'][a];assert arm==json.loads(z.read(f'{a}/offline-native-result.json'))
      phase_results={};physical={}
      for phase in PHASES:
        rep=arm[phase];assert rep==json.loads(z.read(f'{a}/offline-{phase}-partial.json'))
        stats,rec=verify_phase(z,a,phase,rep,prior_ack,prior_raw,prior_policy)
        phase_results[phase]=stats;physical[phase]=rec;frames+=stats['walFrames'];bytes_+=stats['walBytes']
      assert physical['fresh'][:3]==physical['resume'][:3] and physical['mixed'][:3]==physical['mixed-resume'][:3]
      assert physical['resume'][3]==physical['mixed-resume'][3]=={}
      assert {k:physical['mixed'][2][k] for k in OLD}==physical['fresh'][2]
      assert set(physical['mixed'][2])-set(physical['fresh'][2])==NEW
      combined={**physical['fresh'][3],**physical['mixed'][3]}
      assert combined==arm['mixedCombinedRaw'] and set(combined)==EXPANDED and {k:combined[k] for k in OLD}==prior_raw
      sets[a]=(physical['fresh'][2:],physical['mixed'][2:],combined)
      results[a]=phase_results
    assert sets['off']==sets['on']
    ratios={p:results['off'][p]['verifiedCursorSeconds']/results['on'][p]['verifiedCursorSeconds'] for p in ('resume','mixed-resume')}
    for p,r in ratios.items():assert math.isclose(r,report['coldComparisons'][p]['ratio'],rel_tol=1e-12)
    issues={f'{a}/{p}':results[a][p]['stage762Issues'] for a in ('off','on') for p in PHASES if results[a][p]['stage762Issues']}
    assert issues==report['markerIssues']
    positive=not issues and all(r>=1.05 and results['off'][p]['verifiedCursorSeconds']-results['on'][p]['verifiedCursorSeconds']>=1 for p,r in ratios.items())
    assert positive==report['positiveBothColdRadii']
    return {'scope':'Independent exact Stage769 physical archive replay; Stage747 prior113 only; mixed-new36 exact cross-arm only; no real Nexuz, copied DB, client or production acceptance',
            'archiveSha256':wanted_sha,'archiveBytes':wanted_len,'allZipCRC':True,'allPhysicalWalFrames':frames,'allPhysicalWalBytes':bytes_,
            'priorStage747AdditionalReplayedFrames':prior_frames,'priorStage747AdditionalReplayedBytes':prior_bytes,
            'exactFreshRawAckCommon':113,'exactMixedCombinedRawAckCommon':149,'mixedNewRawAckCommon':36,'priorStage747RawAckExact':113,'priorMixedNewReferenceCount':0,
            'sameWorldColdWalPolicyByteExact':True,'results':results,'coldRatios':ratios,'markerIssues':issues,'positiveBothColdRadii':positive,'productionAcceptance':False}
if __name__=='__main__':
  assert len(sys.argv)==5,"usage: audit.py current.zip expectedSHA expectedBytes priorStage747.zip"
  print(json.dumps(assess(sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]),indent=2,sort_keys=True))
