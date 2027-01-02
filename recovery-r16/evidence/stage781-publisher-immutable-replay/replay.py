#!/usr/bin/env python3
"""Read-only retrospective Stage781 replay; no mutable repair, native run, or strict promotion."""
import ast,ctypes,gzip,hashlib,io,json,math,pathlib,re,subprocess,sys,types,zipfile
H=lambda b:hashlib.sha256(b).hexdigest()
ARC='866bcc9fdfc7fdf496e2d77fbe361aeefebb06221fc855a65cc95d0eb691fac0'
P='recovery-r16/candidates/'
SOURCES={
 'publisher':(P+'stage781-native-publisher-branch-contrast/analyze.py','0485c8a139f38614ba64cf9c78b326a1ff94320e'),
 'physical':(P+'stage743-native-barrier-blockers/analyze.py','869471f9415268c017af978ccaea8cc0047de261'),
 'groups':(P+'stage763-owner-cadence-phase-audit/replay.py','28d258b59c09aeab3fe46ee1645e26b867045562'),
 'trace':(P+'stage776-native-owner-trace-composition/trace.py','f92db4a68f2613f418e25928303a3e0ccc86a36f'),
 'derive':(P+'stage781-native-publisher-branch-contrast/derive.py','576dd53ddef728a2848ccda9f539b4a3f80f23df'),
 'strict':(P+'stage735b-primary-frontier-trail/analyze.py','800e50493b99ebf04c3120cb714f8e14fde3e126')}
REPS=[
  [
    "def groups(log,d):",
    "def groups(log,d,shared):"
  ],
  [
    "  t=int(g['tick']['atMs']);c=g['cad'];s=g['survs']\n  stamps=",
    "  t=int(g['tick']['atMs']);c=g['cad'];s=g['survs']\n  if not any(a<=t<=b for a,b in shared.values()):continue\n  stamps="
  ],
  [
    "gs=groups(log,d);associate(rs,shared,gs)",
    "gs=groups(log,d,shared);associate(rs,shared,gs)"
  ]
]
MODES=('off','off-cold','on','on-cold');PHASES=('survival-walk','survival-sprint');NAMES=('R16FixtureA','R16FixtureB')
def need(x,m):assert x,m
def source(k):
 p,h=SOURCES[k];data=pathlib.Path(p).read_bytes()
 need(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==h,'exact source '+k)
 return data.decode()
def derive(s,reps):
 orig=s
 for a,b in reps:need(s.count(a)==1,'unique source replacement');s=s.replace(a,b,1)
 inv=s
 for a,b in reversed(reps):need(inv.count(b)==1,'unique inverse replacement');inv=inv.replace(b,a,1)
 need(inv==orig,'exact source inverse')
 return s
def module(s,name):
 d={'__name__':name};exec(compile(s,name,'exec'),d);return types.SimpleNamespace(**d)
class ArchivePath:
 def __init__(self,z,n):self.z=z;self.n=n
 def __truediv__(self,q):return ArchivePath(self.z,self.n+'/'+q)
 def read_text(self,errors='strict'):return self.z.read(self.n).decode(errors=errors)
 def is_file(self):return self.n in self.z.namelist()
 def stat(self):return types.SimpleNamespace(st_size=self.z.getinfo(self.n).file_size)
 def open(self,mode):need(mode=='rb','read-only archive');return io.BytesIO(self.z.read(self.n))
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def phase_raw(p,d):
 log=(p/'server.log').read_text(errors='replace');summary={}
 for name in NAMES:
  cl=(p/(name+'.log')).read_text(errors='replace')
  starts=re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+) coords=(\d+) x=([-\d.]+) z=([-\d.]+) startNanos=(\d+) wallMs=(\d+)',cl)
  ends=re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) before=(\d+) after=(\d+) seconds=([\d.]+) x=([-\d.]+) z=([-\d.]+) corrections=\d+ endNanos=(\d+) wallMs=(\d+)',cl)
  need(len(starts)==len(ends)==2,'exact client phase starts/ends')
  summary[name]={}
  for m,b,x,z,startns,t in starts:
   matches=[v for v in ends if v[0]==m and v[1]==b];need(len(matches)==1,'exact client pair')
   _,_,a,seconds,xx,zz,endns,tt=matches[0]
   rows=[r for r in re.findall(r'P121_SURVIVAL_STATE name='+name+r' x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) survival=(true|false) flying=(true|false) grounded=(true|false) sprint=(true|false) nearReady=(\d+) nearUsed=(\d+) atMs=(\d+) health=([-\d.]+)',log) if int(t)<=int(r[9])<=int(tt)]
   recv=sorted(int(n) for n in re.findall(r'LOCAL_RECEIVED_COORD -?\d+ -?\d+ bytes=\d+ atNanos=(\d+)',cl) if int(startns)<=int(n)<=int(endns))
   windows=[sum(1 for n in recv if w<n<=w+6_000_000_000) for w in range(int(startns),int(endns)-6_000_000_000+1,1_000_000_000)]
   gaps=[b-a for a,b in zip([int(startns)]+recv,recv+[int(endns)])]
   r={'mode':m,'wallStartMs':int(t),'wallEndMs':int(tt),'seconds':float(seconds),'received':int(a)-int(b),'receivedLogCount':len(recv),'receivedPerSecond':(int(a)-int(b))/float(seconds),'rolling6sWindows':len(windows),'rollingBelow1':sum(v<6 for v in windows),'rollingZero':sum(v==0 for v in windows),'maxReceiveGapSeconds':max(gaps,default=0)/1e9,'radialBlocks':math.hypot(float(xx)-float(x),float(zz)-float(z)),'startXZ':[float(x),float(z)],'endXZ':[float(xx),float(zz)],'samples':len(rows),'groundedSamples':sum(v[5]=='true' for v in rows),'sprintSamples':sum(v[6]=='true' for v in rows),'nearReadyMin':min((int(v[7]) for v in rows),default=-1),'nearUsedMin':min((int(v[8]) for v in rows),default=-1),'minHealth':min((float(v[10]) for v in rows),default=-1),'allSurvivalNonflight':bool(rows) and all(v[3:5]==('true','false') for v in rows)}
   original=next(v for v in d['phases'][name] if v['mode']==m);need(all(original[k]==v for k,v in r.items()),'exact raw phase metrics '+name+' '+m)
   r['minGlobalTPS']=original['resources']['minGlobalTPS'] if original['resources'] else None;r['minLevelTPS']=original['resources']['minLevelTPS'] if original['resources'] else None
   summary[name][m]=r
 return summary
def main():
 b=pathlib.Path(sys.argv[1]).read_bytes();need(len(b)==26234552 and H(b)==ARC,'exact immutable archive');z=zipfile.ZipFile(io.BytesIO(b));need(len(z.namelist())==len(set(z.namelist()))==70 and z.testzip() is None,'all actual archive CRC')
 raw=source('publisher');patched=derive(raw,REPS);need(H(patched.encode())=='0d41c8c0ed1fe3e0be4911dd68a31360b6004dc512a57b0e4120be508631b219','exact retrospective parser-only image')
 # Sources used by the original publisher parser are pinned before its exact module import.
 source('physical');source('groups');pub=module(patched,'stage781_readonly_publisher_replay')
 # Regression: only a malformed callback provably outside all shared windows may be prefiltered.
 prior=pub.ret.sample_groups
 fake={'tick':{'atMs':'100'},'cad':{},'survs':{n:{} for n in NAMES},'near':{n:'' for n in NAMES}}
 pub.ret.sample_groups=lambda _:iter([fake])
 try:
  need(pub.groups('',{}, {'survival-walk':(200,300)})==[],'outside malformed callback prefilter')
  try:pub.groups('',{}, {'survival-walk':(50,150)})
  except KeyError:pass
  else:raise AssertionError('malformed in-phase callback must remain a hard failure')
 finally:pub.ret.sample_groups=prior
 pub.old.physical_wal.__globals__['gzip']=types.SimpleNamespace(open=lambda p,mode:gzip.GzipFile(fileobj=p.open(mode),mode=mode))
 # Adapter only converts immutable in-ZIP members to read-only stream interface; CRC algorithm independent.
 if len(sys.argv)>2:
  crc=ctypes.CDLL(sys.argv[2]).crc32c
 else:
  crc=ctypes.CDLL('/lib/x86_64-linux-gnu/libabsl_crc32c.so.20240722')._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE
 crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32;need(crc(b'123456789',9)==0xe3069283,'independent CRC32C vector')
 d=ast.parse(source('derive'));rs=next(ast.literal_eval(n.value) for n in d.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='T')
 ts=derive(source('trace'),rs);need(H(ts.encode())=='4fc22b85174c932b39dd6ef1e494e7bc3271219b6b640411408bf66a2f1be63b','exact original trace parser')
 trmod=module(ts,'stage781_original_trace_replay')
 orig=json.loads(z.read('pair-evidence/stage781-publisher-witness.json'));strict=json.loads(z.read('pair-evidence/paired-stage781-strict.json'));trace=json.loads(z.read('pair-evidence/stage781-prearm-trace.json'))
 need(z.read('pair-evidence/strict-stage781-exit.txt').strip()==b'1' and z.read('pair-evidence/publisher-stage781-exit.txt').strip()==b'1' and z.read('pair-evidence/trace-stage781-exit.txt').strip()==b'0','original gate outcomes remain unchanged')
 sn=ast.parse(source('strict'));fn=[n for n in sn.body if isinstance(n,ast.FunctionDef) and n.name in ('phasePass','pairPass')]
 need(len(fn)==2,'original strict predicates');ns={'PHASES':PHASES,'math':math};exec(compile(ast.Module(body=fn,type_ignores=[]),'strict_predicates','exec'),ns)
 engine=orig['arms']['on']['actualFixtureCoreSHA'];adapter=orig['arms']['on']['actualAdapterSHA'];arms={};motion={};declines=[]
 for mode in MODES:
  p=ArchivePath(z,'pair-evidence/'+mode);state=json.loads((p/'result.json').read_text())
  actual_trace=trmod.arm(p,mode);need(canonical(actual_trace)==canonical(trace['arms'][mode]) and actual_trace['exactSuccessfulTrace'],'exact actual successful prearm trace')
  a=pub.arm(p,mode,crc,engine,adapter,trace);need(canonical(a['physicalWAL'])==canonical(orig['arms'][mode]['physicalWAL']) and not a['physicalIssues'],'independent exact stopped WAL CRC/frame/ACK replay');need(not a['diagnosticIssues'],'retrospective diagnostic evidence');arms[mode]=a
  motion[mode]=phase_raw(p,state)
  origmotion=strict['coldMotion' if mode.endswith('-cold') else 'motion'][mode.split('-')[0]]
  need(all(ns['phasePass'](v) for n in NAMES for v in state['phases'][n])==origmotion['strictNearMotion'] is False,'original strict phase remains red')
  need(ns['pairPass'](state)==origmotion['coTravelPass'],'original strict co-travel predicate')
  shared=pub.shared_windows(p,state)
  log=pub.old.ANSI.sub('',(p/'server.log').read_text(errors='replace'))
  for idx,g in enumerate(pub.ret.sample_groups(log)):
   if 'cad' not in g or set(g['survs'])!=set(NAMES) or set(g['near'])!=set(NAMES):continue
   if 'atMs' not in g['cad']:
    tick=int(g['tick']['atMs']);need(not any(l<=tick<=h for l,h in shared.values()),'never waive malformed in-phase callback')
    declines.append({'mode':mode,'groupIndex':idx,'intactTickAtMs':tick,'serverTick':int(g['cad']['serverTick']),'earliestSharedStartMs':min(x[0] for x in shared.values()),'reason':'necessary shared tick predicate false before cadence access'})
 need(declines==[{'mode':'on','groupIndex':11,'intactTickAtMs':1798887885920,'serverTick':241,'earliestSharedStartMs':1798887965445,'reason':'necessary shared tick predicate false before cadence access'}],'exact sole out-of-phase malformed group')
 need(H(canonical(arms).encode())=='0ba99abde3d0ddd5941ed70be9bab61f1652dba25c852e745e6587edf5afbe31','exact retrospective full replay hash')
 parity={}
 for label,aa,bb in [('fresh','off','on'),('cold','off-cold','on-cold')]:
  a,b=[json.loads(z.read('pair-evidence/'+m+'/result.json')) for m in (aa,bb)];ca=set(a['acks'])&set(b['acks']);cr=set(a['raw'])&set(b['raw']);co=ca&cr
  parity[label]={'rawCommon':len(cr),'ackCommon':len(ca),'rawAckCommon':len(co),'rawDiff':sorted(k for k in cr if a['raw'][k]!=b['raw'][k]),'ackDiff':sorted(k for k in ca if a['acks'][k]!=b['acks'][k])}
 need(parity==orig['exactRawAckParity'],'exact independent common raw/ACK parity')
 result={'archiveSHA':ARC,'archiveMembers':70,'originalStrictExit':1,'originalPublisherExit':1,'originalTraceExit':0,'strictPass':False,'originalStrictIssues':strict['issues'],'originalMotionIssues':strict['motionIssues'],'physicalPass':True,'retrospectiveDiagnosticPositive':True,'productionAcceptance':False,'selected':False,'replayCanonicalSHA':H(canonical(arms).encode()),'malformedOutOfPhaseGroup':declines,'exactRawAckParity':parity,'motion':motion,'arms':{m:{k:v for k,v in a.items() if k!='publisherRows'} for m,a in arms.items()},'causalClaim':False,'retainedIdentityClaim':False,'nativeRunHere':False}
 print(json.dumps(result,sort_keys=True,separators=(',',':')))
if __name__=='__main__':main()
