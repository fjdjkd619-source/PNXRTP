#!/usr/bin/env python3
"""Stage781 exact actual publisher rows and independent native stopped WAL/strict gates."""
import collections,ctypes,importlib.util,json,math,os,pathlib,re,sys
def import_path(name,path):
 spec=importlib.util.spec_from_file_location(name,pathlib.Path(path));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
old=import_path("stage743_exact","recovery-r16/candidates/stage743-native-barrier-blockers/analyze.py")
ret=import_path("stage763_retained","recovery-r16/candidates/stage763-owner-cadence-phase-audit/replay.py")
ARMS=old.ARMS;NAMES=old.NAMES;MODES=old.PHASES;req=old.req
UUID={'R16FixtureA':'88dea874-4338-360c-bfa1-74cc12ed8faa','R16FixtureB':'b4a128f2-f5cf-34d1-95d5-6620ac678ebf'}
METRICS='bff18d3d605c0e0b22ff05f64f5cb9cd1e2b258f09fa22b5411fd539074a8a04'
CORE='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
COUNTS=('dequeue','firstNull','firstValid','nullRequeue','outside','attempts','true','false','same','notSame','changedRequeue','reenqueue','release')
KEYS=('fixture','uuid','atMs','nano','tick','levelTick','ownerThreadId','durationNs','cpuNs','complete','conserved','empty','cache','grant','grantSeen','dequeue','firstNull','firstValid','nullRequeue','outside','attempts','true','false','same','notSame','changedRequeue','reenqueue','unused','release')
REGEX=re.compile(r'^P121_STAGE777_PUBLISHER fixture=(R16Fixture[AB]) uuid=([0-9a-f-]{36}) atMs=(\d+) nano=(-?\d+) tick=(\d+) levelTick=(\d+) ownerThreadId=(\d+) durationNs=(\d+) cpuNs=(-?\d+) complete=(true|false) conserved=(true|false) empty=(-?\d+) cache=(-?\d+) grant=(-?\d+) grantSeen=(\d+) dequeue=(\d+) firstNull=(\d+) firstValid=(\d+) nullRequeue=(\d+) outside=(\d+) attempts=(\d+) true=(\d+) false=(\d+) same=(\d+) notSame=(\d+) changedRequeue=(\d+) reenqueue=(\d+) unused=(-?\d+) release=(\d+)$')
def conserve(r):
 noWork=all(r[k]==0 for k in COUNTS) and r['unused']==-1
 if r['empty']==1:return r['cache']==-1 and r['grantSeen']==0 and r['grant']==-1 and noWork
 if r['cache']==1:return r['empty']==0 and r['grantSeen']==0 and r['grant']==-1 and noWork
 if r['grant']<=0:return r['empty']==0 and r['cache']==0 and r['grantSeen']==1 and noWork
 return r['empty']==0 and r['cache']==0 and r['grantSeen']==1 and r['release']==1 and r['dequeue']==r['firstNull']+r['firstValid'] and r['firstValid']==r['outside']+r['attempts'] and r['attempts']==r['true']+r['false'] and r['false']==r['same']+r['notSame'] and r['reenqueue']==r['outside']+r['same'] and r['nullRequeue']<=r['firstNull'] and r['changedRequeue']<=r['notSame'] and r['grant']>=r['true'] and r['unused']==r['grant']-r['true']
def parse(line):
 m=REGEX.fullmatch(line);req(m,'malformed actual publisher row')
 r=dict(zip(KEYS,m.groups()))
 for k in KEYS[2:]:
  if k in ('complete','conserved'):r[k]=r[k]=='true'
  else:r[k]=int(r[k])
 req(r['uuid']==UUID[r['fixture']] and r['atMs']>0 and r['tick']==r['levelTick'] and r['ownerThreadId']>0,'actual fixture UUID/shared owner tick identity')
 req(r['durationNs']>=0 and (r['cpuNs']==-1 or 0<=r['cpuNs']<=r['durationNs']),'wall/current-thread CPU bounds')
 req(r['empty'] in (-1,0,1) and r['cache'] in (-1,0,1) and r['grantSeen'] in (0,1) and r['release'] in (0,1),'original branch sentinel/range')
 r['independentConservation']=conserve(r) if r['complete'] else False
 req(r['conserved']==(r['complete'] and r['independentConservation']),'actual helper vs independent arithmetic mismatch')
 r['endAtMs']=r['atMs']+math.ceil(r['durationNs']/1e6)
 return r
def records(log,ready,enabled):
 out=[];got=[]
 for no,line in enumerate(log.splitlines(),1):
  if line.startswith('P121_STAGE777B_PREPARE_READY '):req(line==ready,'actual prearm core/adapter/metrics pins');got.append(no)
  elif line.startswith('P121_STAGE777_PUBLISHER '):
   r=parse(line);r['line']=no;out.append(r)
  elif line.startswith(('P121_STAGE777B_','P121_STAGE777_')):raise AssertionError('unexpected exact publisher marker')
  elif line.startswith('P121_STAGE763_PROFILE_'):raise AssertionError('owner profiler must be OFF both arms')
 req(len(out)<=64 and all(len([r for r in out if r['fixture']==n])<=32 for n in NAMES),'bounded actual sample cap')
 if not enabled:req(not got and not out,'defaultOFF unexpectedly observed publisher markers')
 else:
  req(len(got)==1 and all(r['line']>got[0] for r in out),'actual prearm READY must precede rows')
  req(len({r['ownerThreadId'] for r in out})<=1,'shared owner thread drift')
  for n in NAMES:
   rs=[r for r in out if r['fixture']==n]
   req(all(y['nano']>x['nano'] and y['tick']>=x['tick'] for x,y in zip(rs,rs[1:])),'observable post-guard start/owner tick ordering')
 return got,out
def shared_windows(p,d):
 windows={}
 for n in NAMES:
  raw=(p/(n+'.log')).read_text(errors='replace')
  for phaseTag in ('START','END'):
   observed=re.findall(r'^LOCAL_MOTION_PHASE_'+phaseTag+r' mode=(\S+)',raw,re.M);req(len(observed)==2 and set(observed)==set(MODES),'exact actual client phase boundary count')
  windows[n]=old.phase_windows(raw)
 shared={}
 for mode in MODES:
  if not all(mode in w for w in windows.values()):continue
  start=max(w[mode][0] for w in windows.values())+100;end=min(w[mode][1] for w in windows.values())-100
  req(end>start,'actual nonempty shared phase')
  for n in NAMES:
   found=[v for v in d['phases'][n] if v['mode']==mode];req(len(found)==1,'exact native client phase result')
   v=found[0];req((v['wallStartMs'],v['wallEndMs'])==windows[n][mode] and v['allSurvivalNonflight'] and v['groundedSamples']>0,'actual native survival/ground phase witness')
  shared[mode]=(start,end)
 return shared
def groups(log,d):
 out=[]
 for g in ret.sample_groups(log):
  if 'cad' not in g or set(g['survs'])!=NAMES or set(g['near'])!=NAMES:continue
  t=int(g['tick']['atMs']);c=g['cad'];s=g['survs']
  stamps=[t,int(c['atMs'])]+[int(x['atMs']) for x in s.values()]
  if max(stamps)-min(stamps)>200:continue
  mode=ret.shared_phase(d,t,s)
  if mode is None:continue
  req(c['threaded']=='false' and c['auto']=='true' and c['base']=='1' and c['limit']=='20' and g['tick']['compute']=='2','exact existing shared owner callback/profile')
  if not all(x['grounded']=='true' for x in s.values()):continue
  for n in NAMES:ret.near(g['near'][n],s[n])
  out.append({'mode':mode,'atMs':t,'stamps':stamps,'serverTick':int(c['serverTick']),'levelTPS':float(c['levelTps']),'globalTPS':float(g['tick']['tps']),'near':{n:{'ready':int(s[n]['nearReady']),'used':int(s[n]['nearUsed'])} for n in sorted(NAMES)}})
 return out
def associate(rows,shared,gs):
 for r in rows:
  r['sharedPhase']=None;r['adjacentCallback']=None
  if not r['complete'] or not r['independentConservation']:r['decline']='partial-or-conservation';continue
  found=[m for m,(a,b) in shared.items() if a<=r['atMs']<=r['endAtMs']<=b]
  if len(found)!=1:r['decline']='outside-conservative-shared-client-phase';continue
  mode=found[0];a,b=shared[mode]
  # Nearby actual *existing* primary owner callback, never atomic attribution.
  matches=[g for g in gs if g['mode']==mode and a<=min(g['stamps']) and max(g['stamps'])<=b and abs(g['atMs']-r['atMs'])<=1000 and abs(g['serverTick']-r['tick'])<=40]
  if not matches:r['decline']='no-coherent-nearby-grounded-shared-callback';continue
  g=min(matches,key=lambda g:(abs(g['atMs']-r['atMs']),g['atMs']))
  r['sharedPhase']=mode;r['adjacentCallback']=g;r['adjacentDeltaMs']=g['atMs']-r['atMs']
 return rows
def aggregate(rs):
 cpu=[r['cpuNs'] for r in rs if r['cpuNs']>=0]
 return {'rows':len(rs),'budgetBearing':sum(r['grantSeen']==1 and r['grant']>0 for r in rs),'scanBearing':sum(r['grantSeen']==1 and r['grant']>0 and r['dequeue']>0 for r in rs),'zeroOrNegativeGrant':sum(r['grantSeen']==1 and r['grant']<=0 for r in rs),'empty':sum(r['empty']==1 for r in rs),'cacheBlocked':sum(r['cache']==1 for r in rs),'wallNs':sum(r['durationNs'] for r in rs),'maxWallNs':max([r['durationNs'] for r in rs],default=0),'cpuSamples':len(cpu),'cpuNs':sum(cpu) if cpu else None,'maxCpuNs':max(cpu) if cpu else None,'adjacentNearHoles':sum(any(v['ready']<9 or v['used']<9 for v in r['adjacentCallback']['near'].values()) for r in rs if r.get('adjacentCallback')),'branches':{k:sum(r[k] for r in rs) for k in COUNTS},'grantSum':sum(r['grant'] for r in rs if r['grantSeen']==1 and r['grant']>0),'unusedSum':sum(r['unused'] for r in rs if r['release']==1)}
def arm(p,mode,crc,engine,adapter,trace):
 d=json.loads((p/'result.json').read_text());on=mode.startswith('on')
 expected={'stage771PrearmTrace':True,'ownerPhaseProfile':False,'verifyMirror':True,'verifyTrace':True,'publisherBranches':on,'behaviorChanged':False}
 req(d['stage781ConfiguredFlags']==expected and d['stage767ConfiguredFlags']=={'ownerPhaseProfile':False,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False},'exact observer-only flag contrast')
 req(d['stage767MetricsSHA']==METRICS and d['localFixtureCoreSha']==engine and d['adapterSha']==adapter and d['frozenCoreSha']==CORE,'exact stopped candidate image pins')
 req(d['cold']==mode.endswith('-cold') and d['arm']==mode.split('-')[0] and set(d['names'])==NAMES and d['seed']==20261228,'exact native representative')
 physical=None;physicalIssues=[]
 try:physical=old.physical_wal(p,d,crc)
 except Exception as e:physicalIssues.append(type(e).__name__+': '+str(e))
 if d['state']!='CLIENT_MOTION_COMPLETE' or d['serverExit']!=0 or d['durableError'] or d['rawError'] or d['walError'] or (p/'driver-exit.txt').read_text().strip()!='0':physicalIssues.append('actual route/stop/durable red')
 result={'physicalWAL':physical,'physicalIssues':physicalIssues,'diagnosticIssues':[],'actualFixtureCoreSHA':engine,'actualAdapterSHA':adapter,'metricsSHA':METRICS,'nativeState':d['state'],'publisherRows':[]}
 issues=result['diagnosticIssues']
 if not trace.get('arms',{}).get(mode,{}).get('exactSuccessfulTrace'):issues.append('actual positive shared prearm trace absent')
 if d['state']!='CLIENT_MOTION_COMPLETE' or not d['armed'] or d['serverExit']!=0 or any(d['clientExit'].get(n)!=0 for n in NAMES):issues.append('actual complete client motion absent')
 log=old.ANSI.sub('',(p/'server.log').read_text(errors='replace'))
 req(not any('P121_STAGE760_EVENT' in l for l in log.splitlines()),'earlier overlay absent')
 ready='P121_STAGE777B_PREPARE_READY actualCore='+engine+' actualAdapter='+adapter+' metrics='+METRICS+' noNativeWork=true'
 try:got,rs=records(log,ready,on);result['readyCount']=len(got);result['publisherRows']=rs
 except Exception as e:issues.append(type(e).__name__+': '+str(e));return result
 if not on:return result
 result['observedPostGuardStartSpacing']={}
 for n in sorted(NAMES):
  x=[r['nano'] for r in rs if r['fixture']==n];gaps=[b-a for a,b in zip(x,x[1:])]
  result['observedPostGuardStartSpacing'][n]={'minNs':min(gaps,default=None),'belowTwoSeconds':sum(v<2_000_000_000 for v in gaps),'selectionTimestampNotLogged':True}
 if any(not r['complete'] or not r['independentConservation'] for r in rs):issues.append('actual partial/nonconserved row, not complete evidence')
 try:
  shared=shared_windows(p,d);req(set(shared)==set(MODES),'actual shared phases absent')
  gs=groups(log,d);associate(rs,shared,gs);result['sharedWindows']=shared;result['nearbyGroundedCallbacks']=len(gs)
 except Exception as e:issues.append(type(e).__name__+': '+str(e));return result
 qualified=[r for r in rs if r['sharedPhase'] is not None];result['allRows']=aggregate(rs);result['qualified']=aggregate(qualified)
 result['declines']=dict(collections.Counter(r.get('decline') for r in rs if r.get('decline')))
 result['byFixturePhase']={n:{m:aggregate([r for r in qualified if r['fixture']==n and r['sharedPhase']==m]) for m in MODES} for n in sorted(NAMES)}
 for n,phases in result['byFixturePhase'].items():
  if sum(v['rows'] for v in phases.values())<8 or any(v['rows']<4 for v in phases.values()):issues.append('insufficient bounded conservatively bound actual rows '+n)
  if sum(v['scanBearing'] for v in phases.values())<1:issues.append('no actual grant-bearing dequeue pass '+n)
 return result
def selftest():
 p='P121_STAGE777_PUBLISHER fixture=R16FixtureA uuid='+UUID['R16FixtureA']+' atMs=1000 nano=1 tick=20 levelTick=20 ownerThreadId=1 durationNs=1000000 cpuNs=900000 complete=true conserved=true empty=0 cache=0 grant=3 grantSeen=1 dequeue=5 firstNull=1 firstValid=4 nullRequeue=1 outside=1 attempts=3 true=1 false=2 same=1 notSame=1 changedRequeue=1 reenqueue=2 unused=2 release=1'
 r=parse(p);req(r['independentConservation'],'valid complete row')
 for bad in (p.replace('dequeue=5','dequeue=6'),p.replace('unused=2','unused=1'),p.replace('reenqueue=2','reenqueue=1'),p.replace('firstValid=4','firstValid=3'),p.replace('levelTick=20','levelTick=21'),p.replace('cpuNs=900000','cpuNs=1100000'),p.replace(UUID['R16FixtureA'],UUID['R16FixtureB']),p.replace('grantSeen=1','grantSeen=0')):
  try:parse(bad)
  except AssertionError:pass
  else:raise AssertionError('invalid synthetic row accepted')
 early=r.copy()
 for k in COUNTS:early[k]=0
 early.update({'empty':1,'cache':-1,'grant':-1,'grantSeen':0,'unused':-1});req(conserve(early),'empty')
 early.update({'empty':0,'cache':1});req(conserve(early),'cache')
 early.update({'cache':0,'grant':0,'grantSeen':1});req(conserve(early),'zero grant')
 early['grant']=-1;req(conserve(early),'negative grant')
 req(not records('','ready',False)[1],'default OFF no rows')
 try:records(p,'ready',False)
 except AssertionError:pass
 else:raise AssertionError('OFF accepted actual row')
 try:records(p,'ready',True)
 except AssertionError:pass
 else:raise AssertionError('ON accepted row without READY')
 print('P121_STAGE781_PUBLISHER_CONTRACT rowPositive=5 rowNegative=8 markerNegative=2 noNative=true')
def main():
 if sys.argv[1]=='--self-test':selftest();return
 p=pathlib.Path(sys.argv[1]);lib=ctypes.CDLL(str(pathlib.Path(sys.argv[2]).resolve()));crc=lib.crc32c;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
 req(crc(b'123456789',9)==0xe3069283,'hardware CRC vector')
 engine=os.environ['PNX_STAGE767_FIXTURE_CORE_SHA'];adapter=os.environ['PNX_STAGE712_ADAPTER_SHA'];req(os.environ['PNX_STAGE767_METRICS_SHA']==METRICS,'exact actual metrics')
 strict=int((p/'strict-stage781-exit.txt').read_text().strip())
 try:trace=json.loads((p/'stage781-prearm-trace.json').read_text())
 except Exception:trace={}
 arms={};phys=[];diag=[]
 for mode in ARMS:
  try:arms[mode]=arm(p/mode,mode,crc,engine,adapter,trace)
  except Exception as e:arms[mode]={'physicalIssues':[type(e).__name__+': '+str(e)],'diagnosticIssues':[type(e).__name__+': '+str(e)],'publisherRows':[]}
  phys.extend(mode+': '+x for x in arms[mode]['physicalIssues']);diag.extend(mode+': '+x for x in arms[mode]['diagnosticIssues'])
 parity={}
 for label,aa,bb in [('fresh','off','on'),('cold','off-cold','on-cold')]:
  try:
   a,b=[json.loads((p/m/'result.json').read_text()) for m in (aa,bb)];ca=set(a['acks'])&set(b['acks']);cr=set(a['raw'])&set(b['raw']);co=ca&cr
   parity[label]={'rawCommon':len(cr),'ackCommon':len(ca),'rawAckCommon':len(co),'rawDiff':sorted(k for k in cr if a['raw'][k]!=b['raw'][k]),'ackDiff':sorted(k for k in ca if a['acks'][k]!=b['acks'][k])}
   req(len(co)>=9 and not parity[label]['rawDiff'] and not parity[label]['ackDiff'] and any(a['raw'][k][0]>0 for k in co),'exact paired raw/ACK mismatch or absence')
  except Exception as e:phys.append(label+' cross-arm raw/ACK: '+type(e).__name__+': '+str(e))
 report={'scope':'native hosted loopback ordinary survival publisher branch attribution; bounded time adjacency, no retained identity recurrence, no causal or safe-skip claim','arms':arms,'exactRawAckParity':parity,'strictStage735bAdaptedExit':strict,'strictPass':strict==0,'physicalPass':not phys,'specificDiagnosticPositive':not diag,'physicalIssues':phys,'diagnosticIssues':diag,'productionAcceptance':False,'selected':False}
 (p/'stage781-publisher-witness.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print('P121_STAGE781_PUBLISHER_RESULT',json.dumps({**report,'arms':{m:{k:v for k,v in a.items() if k!='publisherRows'} for m,a in arms.items()}},sort_keys=True))
 req(not phys,'actual independent stopped WAL/raw ACK parity red')
 req(not diag,'actual bounded publisher attribution red/inconclusive')
 req(strict==0,'original strict native grounded gameplay red; not selected')
if __name__=='__main__':main()
