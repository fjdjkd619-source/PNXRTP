#!/usr/bin/env python3
"""Stage782 actual archive independent raw WAL/ACK/trace predicate audit; no native run."""
import collections,gzip,hashlib,io,json,pathlib,re,struct,sys,zipfile
H=lambda b:hashlib.sha256(b).hexdigest()
#!/usr/bin/env python3
"""Positive actual Stage771 successful prearm trace required in BOTH native owner diagnostic arms."""
import collections,json,re,pathlib,sys
NAMES=('R16FixtureA','R16FixtureB')
MODES=('off','off-cold','on','on-cold')
S=re.compile(r'^P121_STAGE771_SERVER id=([12]) nano=(-?\d+) stage=(HANDLE|ADMISSION|CHAIN|CLIENT|LOGIN|FAIL) detail=([A-Z0-9_]{1,100}) mapping=unknown$')
C=re.compile(r'^P121_STAGE771_CLIENT fixture=(R16Fixture[AB]) nano=(-?\d+) stage=(SETTINGS_REQUEST|NETWORK_SETTINGS|LOGIN|PLAY_STATUS|PIPELINE_EXCEPTION|CHANNEL_INACTIVE|DISCONNECT_CALLBACK|CLIENT_FINALLY|CONNECT) detail=([A-Z0-9_]{1,100}) mapping=unknown$')
ANSI=re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')
EXPECT_S=collections.Counter([('HANDLE','ENTRY'),('ADMISSION','ADMITTED'),('CHAIN','EXECUTOR_ACCEPT'),('CHAIN','WORK_START'),('CHAIN','WORK_DONE'),('CHAIN','CALLBACK_CONNECTED'),('CLIENT','EXECUTOR_ACCEPT'),('CLIENT','WORK_START'),('CLIENT','WORK_DONE'),('CLIENT','CALLBACK_CONNECTED'),('LOGIN','SUCCESS_SEND')])
EXPECT_C=collections.Counter([('CONNECT','FUTURE_SUCCESS'),('SETTINGS_REQUEST','QUEUED_ORIGINAL_CALL_RETURNED'),('NETWORK_SETTINGS','RECEIVED'),('LOGIN','QUEUED_ORIGINAL_CALL_RETURNED'),('PLAY_STATUS','LOGIN_SUCCESS'),('PLAY_STATUS','PLAYER_SPAWN'),('CLIENT_FINALLY','OWN_CLOSE'),('DISCONNECT_CALLBACK','OTHER')])
def records(path,pat,prefix):
 raw=ANSI.sub('',path.read_text(errors='replace'));out=[]
 for i,line in enumerate(raw.splitlines(),1):
  if not line.startswith(prefix):continue
  q=pat.fullmatch(line)
  if not q:raise AssertionError('malformed actual bounded trace '+prefix)
  ident,n,stage,detail=q.groups();out.append({'id':ident,'monoNano':int(n),'stage':stage,'detail':detail,'line':i,'mapping':'unknown'})
 if len(out)>64:raise AssertionError('actual native row cap')
 return raw,out
def counters(rows):return collections.Counter((v['stage'],v['detail']) for v in rows)
def successful_s(rows):
 if counters(rows)!=EXPECT_S:return False
 idx={(r['stage'],r['detail']):r['line'] for r in rows}
 # Executor acceptance/work start may interleave, but both must precede observed login success.
 seq=[('HANDLE','ENTRY'),('ADMISSION','ADMITTED'),('CHAIN','WORK_DONE'),('CHAIN','CALLBACK_CONNECTED'),('CLIENT','WORK_DONE'),('CLIENT','CALLBACK_CONNECTED'),('LOGIN','SUCCESS_SEND')]
 return [idx[k] for k in seq]==sorted(idx[k] for k in seq)
def successful_c(raw,rows,name):
 if counters(rows)!=EXPECT_C or any(v['id']!=name for v in rows):return False
 idx={(r['stage'],r['detail']):r for r in rows}
 seq=[('NETWORK_SETTINGS','RECEIVED'),('LOGIN','QUEUED_ORIGINAL_CALL_RETURNED'),('PLAY_STATUS','LOGIN_SUCCESS'),('PLAY_STATUS','PLAYER_SPAWN'),('CLIENT_FINALLY','OWN_CLOSE'),('DISCONNECT_CALLBACK','OTHER')]
 if [idx[k]['line'] for k in seq]!=sorted(idx[k]['line'] for k in seq):return False
 ends=[int(q) for q in re.findall(r'^LOCAL_MOTION_PHASE_END mode=\S+.*?endNanos=(\d+) wallMs=\d+$',raw,re.M)]
 return len(ends)==2 and idx[('CLIENT_FINALLY','OWN_CLOSE')]['monoNano']>max(ends) and 'LOCAL_PLAY_STATUS LOGIN_SUCCESS' in raw and 'LOCAL_PLAY_STATUS PLAYER_SPAWN' in raw
def arm(p,mode):
 d=json.loads((p/'result.json').read_text())
 _,server=records(p/'server.log',S,'P121_STAGE771_SERVER ')
 client={};ok=True
 for n in NAMES:
  raw,rs=records(p/(n+'.log'),C,'P121_STAGE771_CLIENT ');client[n]=rs
  ok=ok and successful_c(raw,rs,n)
 ids={x['id'] for x in server}
 ok=ok and len(server)==22 and ids=={'1','2'} and all(successful_s([q for q in server if q['id']==i]) for i in ids)
 ok=ok and d['state']=='CLIENT_MOTION_COMPLETE' and d['armed'] and d['serverExit']==0 and all(d['clientExit'].get(n)==0 for n in NAMES) and d['dualIdentityWitness'] and d['fixtureIdentityRows']==d['expectedFixtureIdentity'] and all(d['fixtureIndexWitness'].get(n) is True for n in NAMES)
 ok=ok and d['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False}
 return {'exactSuccessfulTrace':bool(ok),'nativeState':d['state'],'actualArmed':d['armed'],'serverRows':server,'clientRows':client,'mapping':'unknown'}
def selftest():
 assert S.fullmatch('P121_STAGE771_SERVER id=1 nano=-2 stage=HANDLE detail=ENTRY mapping=unknown')
 assert C.fullmatch('P121_STAGE771_CLIENT fixture=R16FixtureA nano=1 stage=LOGIN detail=QUEUED_ORIGINAL_CALL_RETURNED mapping=unknown')
 assert not S.fullmatch('P121_STAGE771_SERVER id=3 nano=1 stage=HANDLE detail=ENTRY mapping=unknown')
 assert not C.fullmatch('P121_STAGE771_CLIENT fixture=R16FixtureA nano=1 stage=LOGIN detail=QUEUED_ORIGINAL_CALL_RETURNED mapping=matched')
 assert not successful_s([])
 print('P121_STAGE776_TRACE_CONTRACT valid=2 negative=3 noNativeRun=true')
def main():
 if sys.argv[1]=='--self-test':selftest();return
 base=pathlib.Path(sys.argv[1]);arms={}
 for mode in MODES:
  try:arms[mode]=arm(base/mode,mode)
  except Exception as e:arms[mode]={'exactSuccessfulTrace':False,'error':type(e).__name__+': '+str(e)}
 allok=all(v['exactSuccessfulTrace'] for v in arms.values())
 report={'arms':arms,'allActualPrearmSuccess':allok,'mapping':'unknown','priorDisconnectAssumedFixed':False,'nativeOwnerAttributionHere':False}
 (base/'stage776-prearm-trace.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print('P121_STAGE776_PREARM_TRACE',json.dumps({**report,'arms':{m:{k:v for k,v in a.items() if k not in ('serverRows','clientRows')} for m,a in arms.items()}},sort_keys=True))
 assert allok,'actual trace success contrast absent/inconclusive; no retry-to-pass'

# Independently replay the actual stopped WAL by software Castagnoli CRC (same physical schema as Stage743).
table=[]
for i in range(256):
 c=i
 for _ in range(8):c=(c>>1)^0x82f63b78 if c&1 else c>>1
 table.append(c)
def crc32c(b):
 c=0xffffffff
 for x in b:c=table[(c^x)&255]^(c>>8)
 return c^0xffffffff
assert crc32c(b'123456789')==0xe3069283
def physical(z,p,d):
 m=d['stage743WalArchive'];assert not d['stage743WalArchiveError']
 gz=z.read(p+'stage743-stopped-wal.gz');assert len(gz)==m['gzipSize'] and H(gz)==m['gzipSha256']
 b=gzip.decompress(gz);assert len(b)==m['rawSize'] and len(b)<=134217728 and H(b)==m['rawSha256']
 pos=seq=0;acks={};worlds=set();kinds=collections.Counter()
 while pos<len(b):
  magic,size=struct.unpack_from('!II',b,pos);assert magic==0x50584a31 and 14<=size<=134217720
  pos+=8;data=b[pos:pos+size];pos+=size;tail=b[pos:pos+4];pos+=4
  assert len(data)==size and len(tail)==4 and crc32c(data)==int.from_bytes(tail,'big')
  seq+=1;assert data[0]==4 and int.from_bytes(data[2:10],'big',signed=True)==seq
  kind=data[1];kinds[kind]+=1
  if kind!=4:continue
  wlen=int.from_bytes(data[10:14],'big',signed=True);assert 0<=wlen<=len(data)-26
  worlds.add(data[14:14+wlen].decode('utf-8'));x,zz,ln=struct.unpack_from('!iii',data,14+wlen);digest=data[26+wlen:].decode('ascii')
  assert ln==len(digest)==64 and re.fullmatch('[a-f0-9]{64}',digest)
  k=f'{x},{zz}';assert k not in acks or acks[k]==digest;acks[k]=digest
 assert pos==len(b) and seq==d['walFrames'] and acks==d['acks'] and acks and len(worlds)==1
 return {'rawBytes':len(b),'rawSHA':H(b),'gzipSHA':H(gz),'frames':seq,'types':dict(kinds),'ackCount':len(acks),'ackMapSHA':H(json.dumps(acks,sort_keys=True,separators=(',',':')).encode()),'singleWorld':True,'softwareCRC32CExact':True}
def rec(raw,pat,prefix):
 raw=ANSI.sub('',raw);out=[]
 for i,line in enumerate(raw.splitlines(),1):
  if not line.startswith(prefix):continue
  q=pat.fullmatch(line);assert q,line
  ident,n,stage,detail=q.groups();out.append({'id':ident,'monoNano':int(n),'stage':stage,'detail':detail,'line':i,'mapping':'unknown'})
 assert len(out)<=64
 return raw,out
def audit(raw):
 assert len(raw)==18523142 and H(raw)=='1966831506480bfd26d28b9e060d271b24244a1e6b8cf2e51de8cabf8d2285e1'
 z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==169
 pins={n:{'sha256':H(z.read(n)),'bytes':z.getinfo(n).file_size} for n in z.namelist()}
 strict=json.loads(z.read('pair-evidence/paired-stage782-strict.json'));trace=json.loads(z.read('pair-evidence/stage776-prearm-trace.json'));owner=json.loads(z.read('pair-evidence/stage782-owner-phase-witness.json'));heartbeat=json.loads(z.read('pair-evidence/stage782-heartbeat-witness.json'))
 result={'archiveSHA':H(raw),'archiveEntries':169,'arms':{},'strictIssues':strict['issues'],'strictMotionIssues':strict['motionIssues'],'originalStrictPass':False,'originalTraceAllPositive':trace['allActualPrearmSuccess'],'originalOwnerIssues':owner['issues'],'originalHeartbeatIssues':heartbeat['issues'],'selected':False,'nativeRunInAudit':False}
 dmap={}
 for mode in MODES:
  p='pair-evidence/'+mode+'/'
  if p+'result.json' not in z.namelist():
   result['arms'][mode]={'resultAbsent':True,'driverExit':int(z.read(p+'driver-exit.txt')),'noNativeEvidence':True};continue
  d=json.loads(z.read(p+'result.json'));dmap[mode]=d
  serverRaw,server=rec(z.read(p+'server.log').decode(errors='replace'),S,'P121_STAGE771_SERVER ')
  preds={}
  for n in NAMES:
   clientRaw,rs=rec(z.read(p+n+'.log').decode(errors='replace'),C,'P121_STAGE771_CLIENT ');preds['positive_'+n]=successful_c(clientRaw,rs,n)
  ids={x['id'] for x in server};preds['server22Both']=len(server)==22 and ids=={'1','2'} and all(successful_s([q for q in server if q['id']==i]) for i in ids)
  preds['motionCleanIdentity']=d['state']=='CLIENT_MOTION_COMPLETE' and d['armed'] and d['serverExit']==0 and all(d['clientExit'].get(n)==0 for n in NAMES) and d['dualIdentityWitness'] and d['fixtureIdentityRows']==d['expectedFixtureIdentity'] and all(d['fixtureIndexWitness'].get(n) is True for n in NAMES)
  preds['oldStage776FlagPredicate']=d['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False}
  preds['intendedStage782FlagPredicate']=d['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'verifyMirror':True,'behaviorChanged':False} and d['stage782ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'heartbeatProbe':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False}
  # Offline predicate replay only; unchanged raw trace events and strict native outcomes.
  preds['offlineCorrectedTraceOpinion']=all(v for k,v in preds.items() if k!='oldStage776FlagPredicate')
  prof=[l for l in serverRaw.splitlines() if l.startswith('P121_STAGE763_PROFILE_')];win=[l for l in prof if l.startswith('P121_STAGE763_PROFILE_WINDOW ')]
  heart=[l for l in serverRaw.splitlines() if l.startswith('P121_STAGE778_HEARTBEAT_')]
  metrics={}
  # Strict phase metrics from actual raw result; failed motion remains partial and uncomparable.
  for n,phases in d['phases'].items():
   metrics[n]=[{k:v.get(k) for k in ('mode','seconds','receivedPerSecond','rollingBelow1','rollingZero','maxReceiveGapSeconds','radialBlocks','nearReadyMin','nearUsedMin','minHealth')}|{'minGlobalTPS':v.get('resources',{}).get('minGlobalTPS'),'minLevelTPS':v.get('resources',{}).get('minLevelTPS')} for v in phases]
  result['arms'][mode]={'state':d['state'],'driverExit':int(z.read(p+'driver-exit.txt')),'serverExit':d['serverExit'],'clientExit':d['clientExit'],'spawnSeconds':d['spawnSeconds'],'durableError':d['durableError'],'rawError':d['rawError'],'walError':d['walError'],'rleError':d.get('rleError'),'rawCount':len(d['raw']),'ackCount':len(d['acks']),'independentPhysicalWAL':physical(z,p,d),'tracePredicates':preds,'profileWindows':len(win),'profileOwnerSamples':sum(int(re.search(r'ownerSamples=(\d+)',l)[1]) for l in win),'profileHeartbeatMaxNs':max((int(re.search(r'maxNs=(\d+),',l)[1]) for l in win),default=None),'profileRefuse':[l for l in prof if 'PROFILE_REFUSE' in l],'heartbeatRows':len(heart),'actualPhaseMetrics':metrics,'resource':d['allResources']}
 for a,b,label in [('off','on','freshCrossArm'),('off','off-cold','offFreshCold')]:
  x,y=dmap[a],dmap[b];rr=set(x['raw'])&set(y['raw']);aa=set(x['acks'])&set(y['acks']);co=rr&aa
  result[label]={'rawCommon':len(rr),'ackCommon':len(aa),'rawAckCommon':len(co),'rawDiff':sorted(k for k in rr if x['raw'][k]!=y['raw'][k]),'ackDiff':sorted(k for k in aa if x['acks'][k]!=y['acks'][k])}
 result['coldCrossArmAvailable']=False
 result['strictRawAckCommon']=strict['rawAckCommon'];result['strictRawDiff']=strict['rawDifferences'];result['strictAckDiff']=strict['ackDifferences']
 return result,pins
if __name__=='__main__':
 result,pins=audit(pathlib.Path(sys.argv[1]).read_bytes());print(json.dumps({'audit':result,'memberPins':pins},indent=2,sort_keys=True))
