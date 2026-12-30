#!/usr/bin/env python3
"""Exercise ordinary pre-network PNX view/lighting prerequisites in a fresh loopback-only process.
No account, socket client, auth change or packet send; five headless target requests are forbidden.
Only an exact private pair on an empty test world, not a production/server launcher.
"""
import argparse,hashlib,json,os,re,shutil,subprocess,sys,time
from pathlib import Path
H=Path(__file__).resolve().parents[3]
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def verify_closed_log(raw,port):
 """Check the complete closed record, including delayed plugin-disable failures after stop."""
 raw=re.sub(r'\x1b\[[0-9;]*m','',raw)
 if 'Chunk generation scheduler failed for level' in raw:return 'scheduler failure contaminates ordinary diagnostic'
 if 'Runtime smoke requesting target neighborhood' in raw:return 'headless smoke contaminated ordinary view'
 binds=re.findall(r'Opening server on ([^\s]+)',raw)
 if not binds or any(b!=f'127.0.0.1:{port}' for b in binds):return 'wrong or unverified listener '+repr(binds)
 if re.search(r'ORDINARY_VIEW_(?:FAILED|RELEASE_FAILED)\b',raw):return 'fixture or lease release failed'
 starts=re.findall(r'ORDINARY_VIEW_START [^\r\n]+',raw)
 if len(starts)!=1:return 'missing or repeated ordinary view start'
 expected={'owners':'2','physicalUnion':'462','visibleUnion':'30','physicalRadius':'10','testedViewDistance':'2','noRealPlayers':'true','noForcedComplete':'true'}
 startFields=dict(re.findall(r'(\w+)=([^\s]+)',starts[0]))
 if any(startFields.get(k)!=v for k,v in expected.items()):return 'incorrect ordinary test profile'
 endings=re.findall(r'ORDINARY_VIEW_(PASS|LATE|TIMEOUT) ([^\r\n]+)',raw)
 if len(endings)!=1:return 'missing or repeated ordinary view verdict'
 kind,line=endings[0]
 if not re.search(r'(?:^|\s)actualNetworkPackets=0(?:\s|$)',line) or not re.search(r'(?:^|\s)returnedLeases=true(?:\s|$)',line):return 'failed lease/accounting controls'
 tm=re.search(r'(?:^|\s)elapsed=(\d+)(?:\s|$)',line)
 if not tm:return 'missing elapsed time'
 if kind=='TIMEOUT':return 'ORDINARY_VIEW_TIMEOUT'
 if kind=='LATE':
  if int(tm[1])<=420 or raw.count('ORDINARY_VIEW_DEADLINE_MISSED ')!=1:return 'invalid late observation'
  return 'DIAGNOSTIC_ONLY_LATE_READY' if re.search(r'getChunkAsyncCallbacks=30 visible=30 ready=30 readyOriginCross=5/5(?:\s|$)',line) else 'incomplete late observation'
 if int(tm[1])>420:return 'ready only after 420s; strict ordinary gate failed'
 m=re.search(r'getChunkAsyncCallbacks=(\d+) visible=(\d+) ready=(\d+) readyOriginCross=(\d+)/5',line)
 if not m or not(int(m[1])==int(m[2])==int(m[3])==30 and int(m[4])==5):return 'invalid complete state or callback census'
 return 'ORDINARY_VIEW_PASS'
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in ('core','adapter','pack','out'):ap.add_argument('--'+name,required=True,type=Path)
 ap.add_argument('--port',required=True,type=int);ap.add_argument('--test-only-heap-admission',action='store_true')
 ap.add_argument("--diagnostic-native-priority-centers",action="store_true",help="exact fixture-only Core; pass two read-only ViewSource score centers, not player objects or packets")
 ap.add_argument("--author117-rebuildable",action="store_true",help="exact current normal unmarked full-reach117 candidate; no synthetic centers, native backend or immutable flags")
 ap.add_argument("--author117-immutable-bound",action="store_true",help="exact new-world immutable-base-v1 ordinary grouped backend, no synthetic centers or headless requests")
 ap.add_argument("--author151-immutable-bound",action="store_true",help="exact frozen151 clean expanded catalog with new-world immutable ordinary grouped backend")
 ap.add_argument("--diagnostic-closure-order",action="store_true",help="isolated score-only source/lighting closure preference with oldest-first fairness")
 ap.add_argument('--request-priority-mode',choices=['off','control','active'],default='off',help='exact candidate artifacts; control/active both use immutable fresh reads and neither fabricates priority centers')
 ap.add_argument('--reverse-visible-order',action='store_true',help='reverse ordinary request order, keeping the native two view sets unchanged')
 ap.add_argument("--observe-after-deadline",type=int,default=0,help="diagnostic extra seconds; late readiness always fails the strict 420s verdict")
 a=ap.parse_args();
 if sum((a.author117_rebuildable,a.author117_immutable_bound,a.author151_immutable_bound))>1:raise ValueError('select one full reach policy')
 bound_immutable=a.author117_immutable_bound or a.author151_immutable_bound
 full_author=a.author117_rebuildable or bound_immutable
 if full_author and (a.request_priority_mode!='off' or a.diagnostic_native_priority_centers or a.diagnostic_closure_order or a.reverse_visible_order or not a.test_only_heap_admission):raise ValueError("full reach ordinary117 test requires only explicit cloud heap admission and no other diagnostic modes")
 if a.request_priority_mode!='off' and (a.diagnostic_closure_order or a.diagnostic_native_priority_centers) or a.reverse_visible_order and a.request_priority_mode=='off':raise ValueError('real request mode excludes synthetic centers')
 if not 0<=a.observe_after_deadline<=600 or (a.diagnostic_closure_order and not a.diagnostic_native_priority_centers):raise ValueError("invalid bounded observation/scoring")
 a.core=a.core.resolve();a.adapter=a.adapter.resolve();a.pack=a.pack.resolve();d=a.out.resolve();d.mkdir(exist_ok=False,parents=True)
 if not 1024<=a.port<=65534:raise ValueError('bad loopback port')
 wanted_core='9d7690d13776e14cfaff7539fa870f72ca58b4f2ed2205ddac860dc52c200826' if a.diagnostic_closure_order else ('bac43bbc213f25670d1a7013df73c946791d3f4ca450e7e6611bec1c73d7216a' if a.diagnostic_native_priority_centers else '85b7aaaae54c35804ec39d04bd978e0f1eb95d8fefbfb6c61743aa2962bcf496')
 wanted_adapter='fd9b5ecacf97a376e776ce0fb199d5c35fb40c9bb98c379201186919fc72c7bf'
 if a.request_priority_mode!='off':wanted_core='bd415aab4eb68e1dba250155236fa0a9d1be429a8257a175de520e894319496d';wanted_adapter='273a266df31d0b1af628b015ce5eb0f982e41289154617c8f4e9bfbc2813ee7f'
 if a.author117_rebuildable:wanted_core='0e190366832290b73efdd8c4c16c4fcdda6c062e19ef30106a30788d4d2eeebd';wanted_adapter='f1092a016e877184aab9644f6d3716267f0e6e4253373f9fc7b28343043898e5'
 if a.author117_immutable_bound:wanted_core='d1825fcd43caec68da618cbff020eb790287b89b3bfb9af339aacc42ae610256';wanted_adapter='de42ab2c40ac7c801a88786c74d3a57c2a22697f02b2ffdf987bd34152cfa216'
 if a.author151_immutable_bound:wanted_core='edbed75c448874b09939c5aebeffa36e65f98f0c161fd86e613861bd6b11c5c4';wanted_adapter='a978bca30f4ec83c5828f6d8364acebe378b8c7ed50d190e014fd21215226524'
 if sha(a.core)!=wanted_core or sha(a.adapter)!=wanted_adapter:raise ValueError('unsupported engine/adapter fingerprints')
 if any(os.environ.get(k,'') for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS')):raise ValueError('refuse inherited JVM flags for this witness')
 subprocess.run([sys.executable,H/'validate-exact-r16-input.py',a.pack,'--adapter',a.adapter]+(['--routed-art'] if full_author else []),check=True)
 subprocess.run([sys.executable,H/'verify-pinned-addon-bundle.py',a.adapter],check=True)
 w=d/'world-fixture';w.mkdir();(w/'.pnxterra-ordinary-view-fixture').write_text('private-ordinary-view-v1\n'+str(w.resolve())+'\n')
 plugin=w/'plugins';plugin.mkdir();shutil.copyfile(a.adapter,plugin/'PNX-Terra-1.0.0.jar');shutil.copytree(a.pack,plugin/'PNX-Terra/packs/OVERWORLD')
 subprocess.run(['bash',H.parent/'deployment/configure-terra-world.sh','--server-root',w,'--world','world','--seed','20261227'],check=True)
 (w/'server.properties').write_text(f'server-ip=127.0.0.1\nserver-port={a.port}\nserver-portv6={a.port+1}\nmotd=PNXRTP isolated local functional fixture\nmax-players=2\nwhite-list=true\nlevel-name=world\nview-distance=6\n')
 (w/'pnx.yml').write_text(f'settings:\n  ip: 127.0.0.1\n  port: {a.port}\n  maxPlayers: 2\n  allowList: true\n  defaultLevelName: world\n  language: eng\nplayer-settings:\n  spawnRadius: 2\ngameplay-settings:\n  viewDistance: 6\n  spawnProtection: 0\nlevel-settings:\n  levelThread: false\nchunk-settings:\n  tickRadius: 4\n')
 cl=d/'probe-classes';cl.mkdir()
 subprocess.run(['javac','-proc:none','-d',cl,'-cp',a.core,H/'OrdinaryRetainedViewProbe.java'],check=True)
 (cl/'plugin.yml').write_text('name: OrdinaryRetainedViewProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.OrdinaryRetainedViewProbe\napi: 3.0.0\nload: POSTWORLD\ndepend: [PNX-Terra]\n')
 subprocess.run(['jar','cf',plugin/'OrdinaryRetainedViewProbe.jar','-C',cl,'.'],check=True)
 args=['java','-Xms512m','-Xmx2560m','-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true']
 if not full_author:args+=['-Dpnxterra.testOnly.exactR16WriteReach=true']
 if a.request_priority_mode!='off':
  # This is created on a new directory only. Never enable the separate headless neighbor trigger.
  (w/'.pnxterra-fresh-world-diagnostic').write_text('pnxterra-fresh-test-v1\n'+str(w.resolve())+'\n');args+=['-Dpnxterra.testOnly.stableAnchorTerrain=true','-Dpnxterra.testOnly.ordinaryStableView=true']
 if a.request_priority_mode=='active':args+=['-Dpnxterra.testOnly.realViewRequests=true']
 if a.reverse_visible_order:args+=['-Dpnxterra.testOnly.reverseActualViewRequests=true']
 if a.observe_after_deadline:args+=['-Dpnxterra.testOnly.observeOrdinaryAfter420='+str(a.observe_after_deadline)]
 if a.diagnostic_closure_order:args+=['-Dpnxterra.testOnly.ordinaryViewClosureOrder=true']
 if a.diagnostic_native_priority_centers:args+=['-Dpnxterra.testOnly.ordinaryViewPriority=true']
 if a.test_only_heap_admission:args+=['-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true']
 realcore=a.core
 if bound_immutable:
  (w/'engine').mkdir();realcore=w/'engine/powernukkitx.jar';shutil.copyfile(a.core,realcore)
  (plugin/'OrdinaryRetainedViewProbe').mkdir()
  config=w/'worlds/world/config.json';j=json.loads(config.read_text());j['generators']['0']['preset']['generation-policy']='immutable-base-v1';config.write_text(json.dumps(j,indent=2)+'\n')
  subprocess.run([sys.executable,H/'prepare-bound-fixture-addons.py',plugin/'PNX-Terra-1.0.0.jar',plugin/'PNX-Terra'],check=True)
  with (d/'new-world-provision.txt').open('w') as f:subprocess.run(['java','-cp',str(realcore)+os.pathsep+str(plugin/'PNX-Terra-1.0.0.jar'),'org.powernukkitx.terra.crosschunk.identity.PrepareNewImmutableWorld','new-world-immutable-base-v1',w,'20261227'],stdout=f,check=True)
  args+=['-Dpnx.terra.captureGenerationIdentity=true','-Dpnxterra.testOnly.verifyImmutableBaseNative=true']
 args+=['-jar',str(realcore)]
 start=time.monotonic();log=d/'server.log';seen=[];status='server exited without verdict';explicit=False;pos=0;peak=0;last=0;stop='none'
 with log.open('wb') as f:
  proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT,cwd=w)
  try:
   with log.open('rb') as live:
    while proc.poll() is None and time.monotonic()-start<550+a.observe_after_deadline:
     time.sleep(1)
     try:
      lines=Path(f'/proc/{proc.pid}/status').read_text();peak=max(peak,int(re.search(r'^VmHWM:\s+(\d+)',lines,re.M).group(1)))
     except (FileNotFoundError,AttributeError):pass
     while True:
      at=live.tell();line=live.readline()
      if not line.endswith(b'\n'):live.seek(at);break
      t=line.decode(errors='replace');t=re.sub(r'\x1b\[[0-9;]*m','',t)
      if 'Runtime smoke requesting target neighborhood' in t:raise AssertionError('headless smoke contaminated ordinary view test')
      for token in ('ORDINARY_VIEW_START ','ORDINARY_VIEW_PROGRESS ','ORDINARY_VIEW_PASS ','ORDINARY_VIEW_LATE ','ORDINARY_VIEW_TIMEOUT ','ORDINARY_VIEW_FAILED ','ORDINARY_VIEW_RELEASE_FAILED'):
       if token in t:
        row=token+t.split(token,1)[1].strip();seen.append(row)
        if token not in ('ORDINARY_VIEW_START ','ORDINARY_VIEW_PROGRESS '):status=token.strip();explicit=True
     if explicit:break
   if proc.poll() is None and not explicit:status='wall watchdog before view verdict'
  finally:
   if proc.poll() is None:
    try:proc.stdin.write(b'stop\n');proc.stdin.flush();stop='console stop';proc.wait(timeout=45)
    except (BrokenPipeError,subprocess.TimeoutExpired):
     proc.terminate();stop='fixture SIGTERM after stop timeout'
     try:proc.wait(timeout=15)
     except subprocess.TimeoutExpired:proc.kill();stop='fixture SIGKILL after stop/TERM timeout';proc.wait()
 raw=log.read_text(errors='replace');closedVerdict=verify_closed_log(raw,a.port)
 if explicit or closedVerdict not in ('missing or repeated ordinary view verdict','missing or repeated ordinary view start'):status=closedVerdict
 reach={int(v) for v in re.findall(r'ConfigPack ready: id=overworld generationStages=13 dependencyReach=(\d+)',raw)}
 if reach!=({256} if full_author else {80}):status='wrong exact physical-source radius '+str(reach)
 if raw.count('TEST-ONLY NORMAL VIEW PRIORITY two synthetic scoring centers')!=int(a.diagnostic_native_priority_centers):status='synthetic view-priority source activation mismatch'
 if raw.count('TEST-ONLY NORMAL VIEW CLOSURE ORDER known radius')!=int(a.diagnostic_closure_order):status='synthetic closure order activation mismatch'
 if a.request_priority_mode!='off':
  markers=re.findall(r'TEST-ONLY REAL VIEW REQUEST PRIORITY dynamic sourceReachBlocks=(\d+) sourceRadiusChunks=(\d+) noSyntheticCenters=true',raw)
  if markers!=([('80','5')] if a.request_priority_mode=='active' else []):status='wrong real request mode/actual reach'
  if raw.count('ORDINARY_HINT_LIFECYCLE_PASS physicalOnlyNoHint=true twoHolders=true movedOldRetired=true newRetained=true finalReleased=true noForcedComplete=true')!=int(a.request_priority_mode=='active'):status='ordinary movement/release not verified'
  detached={(int(x),int(z),int(n)) for x,z,n in re.findall(r'Fresh detached base matches native chunk=\((-?\d+), (-?\d+)\) cellsAndLayers=(\d+)',raw)}
  if detached!={(0,0,196608),(0,-1,196608),(-1,0,196608)}:status='missing actual stable terrain equality witnesses'
 if bound_immutable:
  if raw.count('IMMUTABLE_BASE_V1_RUNTIME_OPEN world=world|20261227|dimension=0')!=1:status='missing actual version-bound ordinary runtime open'
  if not all(f'Fresh detached base matches native chunk=({x}, {z}) cellsAndLayers=196608' in raw for x,z in [(0,0),(-1,0),(0,-1)]):status='missing actual version-bound native terrain equality witnesses'
 samples=[l for l in seen if l.startswith('ORDINARY_VIEW_PROGRESS ')]
 out={'scope':'real Level physical view hooks and normal async/lighting methods; no actual Bedrock sessions, network packets, client auth, client visuals or Player.isInitialSpawnReady result','verdict':status,'worldSeed':20261227,'startedFresh':True,'headlessTargetsTriggered':'Runtime smoke requesting target neighborhood' in raw,'closedLogVerdict':closedVerdict,'closureOrderingTestOnly':a.diagnostic_closure_order,'ordinaryNativeRequestPriorityMode':a.request_priority_mode,'immutableReadsEnabled':a.request_priority_mode!='off' or bound_immutable,'reversedOrdinaryRequestOrder':a.reverse_visible_order,'extraObservationSeconds':a.observe_after_deadline,'strictDeadlineSeconds':420,'targetVerified':False,'prioritySource':('native requestView coordinate hints only; no synthetic centers' if a.request_priority_mode=='active' else ('two synthetic native ViewSource scoring inputs; not Player/session' if a.diagnostic_native_priority_centers else 'no player ViewSource; neutral FIFO among equal scores')),'allowHeapOnlyDiagnostic':a.test_only_heap_admission,'sourceReach':sorted(reach),'ordinary117Rebuildable':a.author117_rebuildable,'ordinary117ImmutableBound':a.author117_immutable_bound,'ordinary151ImmutableBound':a.author151_immutable_bound,'childExit':proc.returncode,'stop':stop,'processVmHWMKiB':peak,'elapsedSeconds':round(time.monotonic()-start,1),'start':[l for l in seen if l.startswith('ORDINARY_VIEW_START ')],'firstAndLastProgress':samples[:1]+samples[-1:],'terminal':[l for l in seen if not l.startswith(('ORDINARY_VIEW_START ','ORDINARY_VIEW_PROGRESS '))],'coreSHA256':sha(a.core),'adapterSHA256':sha(a.adapter),'probeSHA256':sha(plugin/'OrdinaryRetainedViewProbe.jar')}
 (d/'ordinary-view.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));sys.exit(0 if status=='ORDINARY_VIEW_PASS' and proc.returncode==0 and stop=='console stop' else 1)
if __name__=='__main__':main()
