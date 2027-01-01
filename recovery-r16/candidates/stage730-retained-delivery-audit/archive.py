#!/usr/bin/env python3
"""Independent Stage730 retained archive check. Does not launch a server.
The archived stopped-WAL parser outputs are independently compared, not WAL-byte replay:
the original workflow did not upload the WAL stream. Preserve this distinction."""
import zipfile,hashlib,json,re,math,sys,collections,pathlib
PINS={
 20261228:(18430626564,122382,'fae282dfa540cd89767a7e00a6f8ad0ed75c3054f0e0ac16980ce573532cd2e6','acad8f79083c6bf54954278ebb189a60cec52ead1917bd4f66a52e3fc4a9eb5a',True,49,164781219155),
 999:(18429902825,128165,'dbc91a1c133ed87232315a6b8c60ccb2afbdc022e00f608cc1033780c6d2fb20','91503fa6e9b13d01fe73fad56dba8da3704fc5b75de1908eef04e03db59c616e',False,46,164781219497),
}
SH='[a-f0-9]{64}';SID='[a-f0-9]{32}'
def digest(b):return hashlib.sha256(b).hexdigest()
def plain(s):return re.sub(r'\x1b\[[0-9;]*m','',s)
def exact(rows,key):
 d={}
 for r in rows:
  k=key(r);assert k not in d,k;d[k]=r
 return d
def audit(path,seed):
 aid,size,sha,proofsha,passed,common,job=PINS[seed]
 path=pathlib.Path(path);d=path.read_bytes();assert len(d)==size and digest(d)==sha
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  read=lambda n:z.read(n)
  txt=lambda n:read(n).decode(errors='replace')
  base='pair-evidence/'
  pr=read(base+'stage730-proof.json');assert digest(pr)==proofsha;p=json.loads(pr)
  assert p['allDiagnosticAndDurabilityPass']==passed and p['positiveNativeTransportWitness'] and not p['productionAcceptance']
  assert p['rawAck']['commonRawAck']==common and not p['rawAck']['rawDiff'] and not p['rawAck']['ackDiff']
  out={'seed':seed,'artifactId':aid,'artifactBytes':size,'artifactSha256':sha,'jobId':job,'originalProofSha256':proofsha,'originalProofBytes':len(pr),'originalIssues':p['issues'],'originalRawAckGate':p['rawAck'],'originalAllDiagnosticAndDurabilityPass':passed,'productionAcceptance':False,'nativeTransportWitness':True,'arms':{},'hookLogSha256':digest(read('build730/exact-delivery-hook.log')),'hookLog':txt('build730/exact-delivery-hook.log'),'walByteArchivePresent':any(n.endswith(('.wal','.wal.gz')) for n in z.namelist())}
  assert not out['walByteArchivePresent']
  for arm in ('off','on'):
   prefix=base+arm+'/';driver=json.loads(read(prefix+'driver.json'));log=txt(prefix+'server.log');cl=txt(prefix+'R16FixtureA.log');q=p['arms'][arm];assert q['driver']==driver
   assert driver['seed']==seed and driver['arm']==arm and driver['nativeClientTransport'] and driver['state']=='NATIVE_DECODE_COMPLETE'
   assert driver['clientExit']=={'R16FixtureA':0} and driver['serverExit']==0 and driver['policyBefore']==driver['policyAfter']
   assert driver['rawError'] is None and driver['walError'] is None and driver['walFrames']>0 and driver['raw'] and driver['acks']
   assert all(x in cl for x in ('NETHERNET_HTTP_ADVERTISEMENT','NETHERNET_NETWORK_SETTINGS_PASS','LOCAL_START_GAME','LOCAL_PLAY_STATUS PLAYER_SPAWN','LOCAL_STAGE730_NATIVE_RECEIPT_PASS'))
   assert not any(x in cl for x in ('LOCAL_MOTION_PHASE_START','LOCAL_MOTION_PHASE_END','LOCAL_SERVER_POSITION'))
   raw={}
   for x,y,n,h in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=('+SH+r')',log):
    k=x+','+y;v=[int(n),h];assert k not in raw or raw[k]==v;raw[k]=v
   assert raw==driver['raw'] and set(raw)==set(driver['acks']) and all(v[0]>0 for v in raw.values())
   ev=dict(x.split() for x in txt(prefix+'cgroup-memory-events.txt').splitlines());peak=int(txt(prefix+'cgroup-memory-peak.txt').strip())
   assert int(ev['oom'])==int(ev['oom_kill'])==0 and 0<peak<=5905580032
   pos=re.search(r'LOCAL_START_GAME pos=\(([^,]+), ([^,]+), ([^)]+)\)',cl);x,y,z0=map(float,pos.groups());cx,cz=math.floor(x/16),math.floor(z0/16);near={(a,b) for a in range(cx-1,cx+2) for b in range(cz-1,cz+2)}
   assert y==32769.62
   coordinates=[];keys={};previous=None;before_spawn=[];decodes=[]
   for line in cl.splitlines():
    m=re.search(r'P121_STAGE730 DECODE seq=(\d+) key=('+SH+r') sections=(\d+) bytes=(\d+)',line)
    if m:
     assert previous is None
     previous=(m[2],int(m[3]),int(m[4]));decodes.append(list(m.groups()));assert int(m[1])==len(decodes);continue
    m=re.search(r'LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=(\d+) atNanos=(\d+)',line)
    if m:
     assert previous and previous[2]==int(m[3]);q0=(int(m[1]),int(m[2]));coordinates.append(q0);assert previous[0] not in keys;keys[previous[0]]=q0;previous=None
    if 'LOCAL_PLAY_STATUS PLAYER_SPAWN' in line:before_spawn=list(coordinates)
   assert previous is None and len(coordinates)==len(decodes)==len(set(coordinates))==q['clientDecodeCount'] and near<=set(before_spawn) and near<=set(coordinates)
   assert not any(x in log for x in ('P121_STAGE677_READY','P121_STAGE677_COMMIT','P121_STAGE677_FIRST'))
   login=re.search(r'logged in with entity uniqueId .*? at \(world, ([-\d.]+), ([-\d.]+), ([-\d.]+)\)',plain(log));assert login
   loginpos=list(map(float,login.groups()));assert loginpos[1]==70.0
   rows={'driver':{k:v for k,v in driver.items() if k not in ('cgroupSamples',)},'rawIndependentlyReconstructedFromStdout':True,'ackParsedByOriginalRunnerStoppedWalNotArchived':True,'serverLogSha256':digest(read(prefix+'server.log')),'clientLogSha256':digest(read(prefix+'R16FixtureA.log')),'nativeClientDecodeRows':decodes,'clientKeyCoordinates':keys,'nearOriginDecodedBySpawn':len(near&set(before_spawn)),'nearOriginDecodedAtEnd':len(near&set(coordinates)),'startGameStagingPosition':[x,y,z0],'nativeLoginProvisionalPosition':loginpos,'originChunk':[cx,cz],'groundedPostSpawnOriginProven':False,'peakMemoryBytes':peak,'oom':int(ev['oom']),'oomKill':int(ev['oom_kill']),'knownNativeDurabilityFailure':None}
   assert 'P121_STAGE730 ERROR' not in log+cl
   if arm=='off':
    assert all(t not in log for t in ('P121_STAGE730 FRAME','P121_STAGE730 SUBMIT','P121_STAGE730 MEMBER'))
    rows['offServerTraceSilent']=True
   else:
    frame=re.findall(r'P121_STAGE730 FRAME sid=('+SID+r') frame=(\d+) digest=('+SH+r') bytes=(\d+) uncompressed=(\d+) members=(\d+) at=(\d+) observerCostNanos=(\d+)',log)
    sent=re.findall(r'P121_STAGE730 SUBMIT sid=('+SID+r') frame=(\d+) digest=('+SH+r') bytes=(\d+) queuedBefore=(\d+) writable=(true|false) at=(\d+) frameToSubmitNanos=(\d+)',log)
    mem=re.findall(r'P121_STAGE730 MEMBER sid=('+SID+r') frame=(\d+) key=('+SH+r') sections=(\d+) bytes=(\d+)',log)
    assert len(frame)==len(sent)==len(mem)==16 and len({m[0] for m in frame+sent+mem})==1
    assert [list(x) for x in frame]==q['frames'] and [list(x) for x in sent]==q['localSubmissions'] and [list(x) for x in mem]==q['members']
    f=exact(frame,lambda x:(x[0],x[1]));t=exact(sent,lambda x:(x[0],x[1]));mm=exact(mem,lambda x:(x[0],x[1]));assert set(f)==set(t)==set(mm)
    dc=collections.Counter(tuple(m[1:]) for m in decodes)
    assert all(dc[tuple(m[2:])]==1 for m in mem) and len({m[2] for m in mem})==16
    for k,r in f.items():
     h=t[k];assert r[2:4]==h[2:4] and int(h[6])-int(r[6])==int(h[7]) and int(h[4])==0 and int(r[5])==1
    matched=[keys[m[2]] for m in mem];assert near<=set(matched)
    rows.update({'frameRows':frame,'localSubmissionRows':sent,'memberRows':mem,'matchedClientCoordinates':matched,'nearOriginSampledReceiptCount':len(near&set(matched)),'sampleUniqueExactReceiptCount':16,'maxObservedNativeQueuedBytes':max(int(r[4]) for r in sent),'maxFrameToLocalSubmitNanos':max(int(r[7]) for r in sent),'totalFrameObserverNanos':sum(int(r[7]) for r in frame),'maxFrameObserverNanos':max(int(r[7]) for r in frame)})
   errors=[l for l in plain(log).splitlines() if any(t in l for t in ('Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Durable target persistence failed','Exception while unloading/saving level'))]
   if seed==999 and arm=='on':
    assert len(errors)==1 and 'Durable target persistence failed chunk=ChunkPos[x=-4, z=3]' in errors[0] and driver['durableError']
    clean=plain(log);lines=clean.splitlines();ix=next(i for i,l in enumerate(lines) if 'Durable target persistence failed chunk=ChunkPos[x=-4, z=3]' in l)
    earlier=[(i,l) for i,l in enumerate(lines[:ix]) if (('DURABLE_PREPHYSICS_PROJECTION_PASS' in l or 'Prepared target durably persisted during shutdown' in l) and 'ChunkPos[x=-4, z=3]' in l)]
    assert len(earlier)==2 and 'Missing prepared cross-chunk finalization for ChunkPos[x=-4, z=3]' in lines[ix+1]
    assert '-4,3' in driver['acks']
    rows['knownNativeDurabilityFailure']={'target':'-4,3','priorRaw':raw['-4,3'],'retainedDriverAck':driver['acks']['-4,3'],'priorLogLines':earlier,'failureLogLines':list(enumerate(lines[ix:ix+16],ix))}
   else:assert not errors and not driver['durableError']
   out['arms'][arm]=rows
  a,b=(out['arms'][i]['driver'] for i in ('off','on'))
  for k in ('seed','localFixtureCoreSha','adapterSha','frozenCoreSha'):assert a[k]==b[k]
  raw=set(a['raw'])&set(b['raw']);ack=set(a['acks'])&set(b['acks']);assert len(raw&ack)==common and len(raw)==len(ack)==common
  assert all(a['raw'][k]==b['raw'][k] for k in raw) and all(a['acks'][k]==b['acks'][k] for k in ack)
  out['sharedRawAckExactKeys']=sorted(raw&ack)
  return out
if __name__=='__main__':
 assert len(sys.argv)==3,'usage: archive.py seed20261228.zip seed999.zip'
 print(json.dumps({str(seed):audit(path,seed) for seed,path in zip((20261228,999),sys.argv[1:])},indent=2))
