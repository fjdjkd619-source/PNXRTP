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
def native(archive,a,phase,rep,seed,all_hash):
  w=archive.read(f'{a}/{phase}-stopped-native.wal');p=archive.read(f'{a}/{phase}-stopped-native.generation-policy')
  log=archive.read(f'{a}/offline-{phase}.log').decode()
  seq,types,ack=wal(w);d=rep['nativeDurability'];m=raw(log)
  assert sha(w)==d['walSha256'] and sha(p)==d['receiptSha256'] and len(ack)==113
  assert seq==d['walFrames'] and types.get(4)==113
  wrld=f'world|{seed}|dimension=0'
  assert all(row[0]==wrld for row in ack.values()) and d['ackWorlds']==[wrld]
  assert {k:v[1] for k,v in ack.items()}==d['acks'] and m==d['raw']
  circle={f'{x},{z}' for x in range(-6,7) for z in range(-6,7) if x*x+z*z<=36}
  assert set(ack)==circle and (set(m)==circle if phase=='fresh' else not m)
  assert all([rep['nativeExit']==0,rep['errors']==0,rep['pending']==0,rep['nativeCursorVerified'],rep['persistedObservations']>=113,rep['requests']==rep['complete']])
  assert rep['wrappers']==rep['requests']+rep['deferredBeforeEntry']
  assert (rep['requests']>0 if phase=='fresh' else rep['requests']==rep['wrappers']==rep['complete']==0)
  assert 'PNXRTP: requested spawn area has verified persisted finalization records.' in log
  prep=[line for line in log.splitlines() if 'IMMUTABLE_BASE_V1_NEW_WORLD_PREPARED ' in line]
  opened=[line for line in log.splitlines() if 'IMMUTABLE_BASE_V1_RUNTIME_OPEN ' in line]
  assert len(prep)==(1 if phase=='fresh' else 0) and len(opened)==1 and all(f'world={wrld} ' in line for line in prep+opened)
  assert prep==rep['seedIdentityProof']['prepared'] and opened==rep['seedIdentityProof']['opened']
  markers=[]
  for line in log.splitlines():
    if 'P121_STAGE738_PIPELINE_READ ' not in line:continue
    s=line.split('P121_STAGE738_PIPELINE_READ ',1)[1].strip()
    values=dict(kv.split('=') for kv in s.split());assert set(values)=={'tick','pending','cap','candidates','memory'}
    mark=[int(values[k]) for k in ('tick','pending','cap','candidates','memory')]
    assert mark[1:3]==[1,2] and 1<=mark[3]<=24 and 0<=mark[4]<65
    markers.append(mark)
  assert markers==rep['pipelineMarkers'] and len({m[0] for m in markers})==len(markers) and bool(markers)==(a=='on' and phase=='fresh')
  assert rep['candidatePluginSha256']=='058eefcd837c17d57c656e9e15e0634566c61f9a4a2348dad625b3dc3eab3e14'
  count_stats={k:rep[k] for k in ('verifiedCursorSeconds','wrappers','requests','deferredBeforeEntry','complete','errors','persistedObservations','runtimeReadySkips','pending','nativeExit','startupSeconds','physicalCpuAffinity','actualCgroupLimits','fixtureConfigSha256')}
  count_stats.update({'walBytes':len(w),'walSha256':sha(w),'policySha256':sha(p),'walFrames':seq,'walTypeCounts':types,'ackCount':len(ack),'ackCanonicalSha256':maphash(ack),'rawCount':len(m),'rawCanonicalSha256':maphash(m),'rawProjectedCells':sum(v[0] for v in m.values()),'nativeRawLogExact':True,'pipelineMarkers':len(markers),'maxSampleMemoryPercent':rep['statusDiagnostic']['maxSampleMemoryPercent'],'minSampleGlobalTps':rep['statusDiagnostic']['minSampleGlobalTps'],'statusReasons':rep['statusDiagnostic']['reasons'],'pendingHistogram':rep['statusDiagnostic']['pendingHistogram']})
  # Captured actual cgroup witness: original protected CI driver observed /proc
  # JVM membership and exact affinity after Done. Independent archive replay
  # checks those archived fields and literal native attach marker, not a new
  # sysfs read of the terminated processes.
  limits={'cpu.max':'300000 100000','memory.max':'6442450944','memory.swap.max':'0'}
  assert log.splitlines().count('P121_STAGE747_CGROUP_ATTACHED')==1
  assert rep['actualCgroupLimits']==limits
  assert rep['actualJavaCgroup']=={'limits':limits,'cpuAffinity':[0,1,2],'actualJavaExecutable':True}
  assert rep['physicalCpuAffinity']==[0,1,2]
  before,after=rep['actualCgroupBefore'],rep['actualCgroupAfter']
  for frame in (before,after):
    assert frame['limits']==limits and frame['events']['populated']==0
    assert frame['memoryEvents']['oom']==frame['memoryEvents']['oom_kill']==frame['memoryEvents'].get('oom_group_kill',0)==0
    assert frame['swapCurrentBytes']==0
  assert 0<after['memoryPeakBytes']<=6442450944 and after['cpuStat']['usage_usec']>before['cpuStat']['usage_usec']
  assert 0<=after['memoryCurrentBytes']<=after['memoryPeakBytes']
  assert after['cpuStat']['nr_throttled']>=before['cpuStat']['nr_throttled']
  count_stats['nativeCgroupAttachMarkerCount']=1
  count_stats['actualJavaCgroupCaptured']=rep['actualJavaCgroup']
  count_stats['actualCgroupBeforeCaptured']=before
  count_stats['actualCgroupAfterCaptured']=after
  return count_stats,ack,m,w,p
def assess(path,seed,arid,wanted_sha,wanted_len):
  b=Path(path).read_bytes()
  assert sha(b)==wanted_sha and len(b)==wanted_len
  with zipfile.ZipFile(io.BytesIO(b)) as archive:
    assert archive.testzip() is None and len(archive.namelist())==len(set(archive.namelist()))==19
    hashes={n:{'sha256':sha(archive.read(n)),'bytes':archive.getinfo(n).file_size} for n in archive.namelist()}
    j=json.loads(archive.read('paired-stage747.json'));assert j['seed']==seed and not j['productionAcceptance']
    order=['off','on'] if seed==999 else ['on','off']; assert j['order']==order
    results={};aps={};allframes=0;allbytes=0
    for a in ('off','on'):
      paired=j['arms'][a];assert paired==json.loads(archive.read(f'{a}/offline-native-result.json'))
      native_phase={};scratch={}
      for phase in ('fresh','resume'):
        rep=paired[phase];assert rep==json.loads(archive.read(f'{a}/offline-{phase}-partial.json'))
        stats,ack,m,w,p=native(archive,a,phase,rep,seed,hashes)
        native_phase[phase]=stats;scratch[phase]=(ack,m,w,p)
        allframes+=stats['walFrames'];allbytes+=stats['walBytes']
      assert scratch['fresh'][0]==scratch['resume'][0] and scratch['fresh'][2:]==scratch['resume'][2:]
      assert paired['priorAckRetained']==113 and paired['coldRawCommonObserved']==paired['newColdAckCount']==0
      results[a]=native_phase;aps[a]=scratch['fresh']
      native_phase['coldPhysicalWalAndPolicyByteExact']=True
    assert aps['off'][:2]==aps['on'][:2] and aps['off'][3]==aps['on'][3]
    assert results['off']['fresh']['actualCgroupLimits']==results['on']['fresh']['actualCgroupLimits'] and results['off']['fresh']['physicalCpuAffinity']==results['on']['fresh']['physicalCpuAffinity']
    rate={a:results[a]['fresh']['requests']/results[a]['fresh']['verifiedCursorSeconds'] for a in ('off','on')}
    ratio=results['off']['fresh']['verifiedCursorSeconds']/results['on']['fresh']['verifiedCursorSeconds']
    assert math.isclose(ratio,j['wallSpeedRatio'],rel_tol=1e-12) and math.isclose(rate['off'],j['offEntriesPerSecond'],rel_tol=1e-12) and math.isclose(rate['on'],j['onEntriesPerSecond'],rel_tol=1e-12)
    return dict(seed=seed,archiveId=arid,archiveBytes=len(b),archiveSha256=sha(b),zipCRCAll=True,entryHashes=hashes,order=order,arms=results,rates=rate,ratio=ratio,commonFreshRawAck=len(aps['off'][0]),commonProjectedCells=sum(v[0] for v in aps['off'][1].values()),allPhysicalWalFrames=allframes,allPhysicalWalBytes=allbytes)

if __name__=='__main__':
  import sys
  assert len(sys.argv)==3, 'pass Stage747 seed20261228 and seed999 artifact ZIPs in that order'
  print(json.dumps([assess(sys.argv[1],20261228,18440487976,'b96e63f50f3f38038855a10eed835915733838d96d7b6db866b95338eb5b46e5',13303205),assess(sys.argv[2],999,18441236806,'9794d5354ed86f6800ea7f73b09fbd560586d39069b9cd3b8df51ac85fe25df5',11755034)],indent=2,ensure_ascii=False))
