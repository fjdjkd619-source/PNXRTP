#!/usr/bin/env python3
"""Stage730 positive native receipt attribution, independent durable gate kept red if failure."""
import pathlib,json,re,sys,collections
base=pathlib.Path(sys.argv[1]);issues=[];arms={}
def exactly(rows,k):
 d={}
 for row in rows:
  key=k(row)
  if key in d:raise AssertionError('duplicate evidence key '+str(key))
  d[key]=row
 return d
def require(x,m): 
 if not x:raise AssertionError(m)
for arm in ('off','on'):
 try:
  p=base/arm;d=json.loads((p/'driver.json').read_text());log=(p/'server.log').read_text(errors='replace');client=(p/'R16FixtureA.log').read_text(errors='replace')
  raw_errors=[x for x in (d['walError'],d['rawError'],d['error']) if x]
  require(d['arm']==arm and d['nativeCgroupAttached'] and d['startupSeconds'] is not None,'native startup/cgroup')
  require(d['state']=='NATIVE_DECODE_COMPLETE' and d['nativeClientTransport'] and d['clientExit']=={'R16FixtureA':0},'actual native client receipt marker')
  if not (d['serverExit']==0 and d['policyBefore']==d['policyAfter']):issues.append(arm+': native clean exit/policy red')
  if raw_errors or d['durableError'] or d['walFrames']<=0 or not d['raw'] or not d['acks']:issues.append(arm+': durable native raw/WAL red '+str(raw_errors))
  events=dict(x.split() for x in (p/'cgroup-memory-events.txt').read_text().splitlines());peak=int((p/'cgroup-memory-peak.txt').read_text())
  if not (int(events['oom'])==int(events['oom_kill'])==0 and 0<peak<=5905580032):issues.append(arm+': hardware memory red')
  require('P121_STAGE730 ERROR' not in log+client,'bounded passive tracer failure')
  ck=r'[a-f0-9]{64}';sid=r'[a-f0-9]{32}'
  decode=re.findall(r'P121_STAGE730 DECODE seq=(\d+) key=('+ck+r') sections=(\d+) bytes=(\d+)',client)
  require(9<=len(decode)<=128,'native decoded full-inline sample count')
  require([int(r[0]) for r in decode]==list(range(1,len(decode)+1)),'client decode sequence')
  dc=collections.Counter((m[1],int(m[2]),int(m[3])) for m in decode)
  require(all(int(m[2])>0 and int(m[3])>0 for m in decode),'invalid actual decoded full-inline packet')
  result={'driver':d,'clientDecodeCount':len(decode),'uniqueClientFingerprints':len(dc),'peakMemoryBytes':peak,'positiveNativeCorrelation':False}
  if arm=='off':
   require('P121_STAGE730 FRAME ' not in log and 'P121_STAGE730 SUBMIT ' not in log and 'P121_STAGE730 MEMBER ' not in log,'default OFF server trace not silent')
   result['offServerTraceSilent']=True
  else:
   frame=re.findall(r'P121_STAGE730 FRAME sid=('+sid+r') frame=(\d+) digest=('+ck+r') bytes=(\d+) uncompressed=(\d+) members=(\d+) at=(\d+) observerCostNanos=(\d+)',log)
   sent=re.findall(r'P121_STAGE730 SUBMIT sid=('+sid+r') frame=(\d+) digest=('+ck+r') bytes=(\d+) queuedBefore=(\d+) writable=(true|false) at=(\d+) frameToSubmitNanos=(\d+)',log)
   mem=re.findall(r'P121_STAGE730 MEMBER sid=('+sid+r') frame=(\d+) key=('+ck+r') sections=(\d+) bytes=(\d+)',log)
   require(1<=len(frame)<=16 and 9<=len(mem)<=32 and len(sent)==len(frame),'missing native frame/submission/member witness')
   ids={m[0] for m in frame+sent+mem};require(len(ids)==1,'one native session only')
   f=exactly(frame,lambda x:(x[0],x[1]));t=exactly(sent,lambda x:(x[0],x[1]))
   require(set(f)==set(t),'frame/submission identity mismatch')
   require(sorted(map(int,(i[1] for i in f)))==list(range(1,len(f)+1)),'frame sequence')
   counts=collections.Counter((m[0],m[1]) for m in mem)
   require(set(counts)==set(f),'membership frame identity')
   require(len({x[2] for x in frame})==len(frame),'ambiguous repeated compressed frame fingerprint')
   for k,r in f.items():
    q=t[k];require(r[2:4]==q[2:4] and int(r[5])==counts[k] and int(q[6])-int(r[6])==int(q[7]) and int(q[7])>=0 and int(r[7])>=0,'exact compressed frame local submission mismatch')
   mc=collections.Counter((m[2],int(m[3]),int(m[4])) for m in mem)
   require(all(v==1 and dc[k]==1 for k,v in mc.items()),'ambiguous/missing exact instrumented client receipt')
   # Packet fingerprint includes exact dimension, coordinates, section count, payload byte length and all payload bytes.
   result.update({'positiveNativeCorrelation':True,'exactFrameCount':len(frame),'exactUniqueClientReceipts':len(mc),'frames':frame,'members':mem,'localSubmissions':sent,'clientDecodeRows':decode,'maxFrameToLocalSubmitNanos':max(int(q[7]) for q in sent),'totalFrameObserverNanos':sum(int(r[7]) for r in frame),'maxFrameObserverNanos':max(int(r[7]) for r in frame),'maxObservedNativeQueuedBytes':max(int(q[4]) for q in sent)})
  arms[arm]=result
 except Exception as exc:issues.append(arm+': '+type(exc).__name__+': '+str(exc))
rawAck={}
if set(arms)=={'off','on'}:
 a,b=(arms[x]['driver'] for x in ('off','on'))
 require(a['seed']==b['seed'] and a['localFixtureCoreSha']==b['localFixtureCoreSha'] and a['adapterSha']==b['adapterSha'] and a['frozenCoreSha']==b['frozenCoreSha'],'same native engine/seed')
 raw=set(a['raw'])&set(b['raw']);ack=set(a['acks'])&set(b['acks']);common=raw&ack
 rawAck={'rawCommon':len(raw),'ackCommon':len(ack),'commonRawAck':len(common),'rawDiff':sorted(k for k in raw if a['raw'][k]!=b['raw'][k]),'ackDiff':sorted(k for k in ack if a['acks'][k]!=b['acks'][k])}
 if len(common)<9 or rawAck['rawDiff'] or rawAck['ackDiff']:issues.append('strict native common raw/ACK red')
 if not arms['on']['positiveNativeCorrelation']:issues.append('positive native transport/client receipt witness absent')
result={'scope':'native loopback stationary compressed-frame local transport submission and exact client decoded packet correlation; no rendered/mobile/motion acceptance','issues':issues,'arms':arms,'rawAck':rawAck,'positiveNativeTransportWitness':bool(arms.get('on',{}).get('positiveNativeCorrelation')),'allDiagnosticAndDurabilityPass':not issues,'productionAcceptance':False}
(base/'stage730-proof.json').write_text(json.dumps(result,indent=2)+'\n')
print('P121_STAGE730_PROOF',json.dumps({k:v for k,v in result.items() if k!='arms'},sort_keys=True))
assert not issues,issues
