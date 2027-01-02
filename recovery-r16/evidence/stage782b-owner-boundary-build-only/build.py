#!/usr/bin/env python3
"""Stage782B exact owner-boundary correction BUILD ONLY; no native launch."""
import hashlib,importlib.util,io,json,os,pathlib,shutil,subprocess,sys,zipfile
P=pathlib.Path;H=lambda b:hashlib.sha256(b).hexdigest()
here=P(__file__).resolve().parent;repo=here.parent.parent.parent
design=repo/'recovery-r16/candidates/stage782-heartbeat-native-contrast-design'
previous=repo/'recovery-r16/evidence/stage778b-activation-build-only'
def module(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
raw=module('raw_splice',design/'raw_splice.py')
# restore_archived has no run on import. Compose exact actual archived baseline.
restore=module('restore_archived',design/'restore_archived.py')
def run(*a,**kw):subprocess.run([str(x) for x in a],check=True,**kw)
def fh(p):return H(P(p).read_bytes())
if len(sys.argv)!=7:raise SystemExit('usage: build.py STAGE782_BUILD STAGE778B STAGE775B STAGE782_NATIVE STAGE703_OUTER OUTPUT')
buildArchive,bArchive,mArchive,nArchive,frozenArchive,out=map(lambda x:P(x).resolve(),sys.argv[1:])
assert not out.exists()
assert fh(buildArchive)=='553e9287e55a13be97d7f715256d2c37c21a7deb43fbe41b5308a85b1afbe559'
assert fh(bArchive)=='34eff0186766a12ccbeef35cc1b084d15461fbf836050e35c26db6d37d97d2ed'
assert fh(mArchive)=='649441a3fdc410a86470c122841fa3877fc5fdfff55ff7e50bfeb39744b9835e'
assert fh(nArchive)=='1966831506480bfd26d28b9e060d271b24244a1e6b8cf2e51de8cabf8d2285e1'
with zipfile.ZipFile(buildArchive) as z:baseFixture=z.read('build771/fixture-trace.jar')
old,actualMetrics,oldProof,_=restore.verify(buildArchive.read_bytes(),baseFixture)
proof=json.loads(oldProof);p='org/powernukkitx/';m=p+'terra/probe/Stage763OwnerPhaseProbe.class'
with zipfile.ZipFile(bArchive) as z:
 assert z.testzip() is None and H(z.read('build-proof.json'))=='fb053645414bbd430006447558b93bce6d4ffde103c1be5d3225308d24d52fbd'
 payload={n:z.read('candidate-classes/'+n) for n in proof['payloadSHA']}
 assert all(H(v)==proof['payloadSHA'][n] for n,v in payload.items())
with zipfile.ZipFile(mArchive) as z:
 assert z.testzip() is None;oldMetrics=z.read('build775/NetworkReadinessProbe.jar')
engine,ep=raw.splice(old,{n:v for n,v in payload.items() if n.startswith(p) and n!=m},{n:v for n,v in payload.items() if n.startswith('stage778/')})
metrics,mp=raw.splice(oldMetrics,{m:payload[m]}, {})
assert ep==proof['engine'] and mp==proof['metrics'] and metrics==actualMetrics
out.mkdir();work=out/'work';work.mkdir()
fixture=work/'fixture-trace.jar';fixture.write_bytes(old)
baseEngine=work/'baseline-engine.jar';baseEngine.write_bytes(engine)
baseMetrics=work/'baseline-metrics.jar';baseMetrics.write_bytes(metrics)
def compile_one(source,cp,d):
 d.mkdir();run('javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',cp,'-d',d,source)
 return {f.relative_to(d).as_posix():f.read_bytes() for f in d.rglob('*.class')}
oldHelper=previous/'HeartbeatProbe.java'
oldHelperClasses=compile_one(oldHelper,fixture,work/'old-helper')
assert set(oldHelperClasses)=={'stage778/HeartbeatProbe.class','stage778/HeartbeatProbe$Session.class'}
assert all(v==payload[n] for n,v in oldHelperClasses.items())
newHelperSrc=work/'new-helper-src';newHelperSrc.mkdir()
run(sys.executable,here/'derive_helper.py',oldHelper,newHelperSrc/'HeartbeatProbe.java')
newHelper=compile_one(newHelperSrc/'HeartbeatProbe.java',fixture,work/'new-helper')
assert set(newHelper)==set(oldHelperClasses)
newEngine,nep=raw.splice(engine,newHelper,{})
assert nep['exactArchiveInverse'] and nep['inverseSHA']==H(engine) and nep['changedEntries']==sorted(newHelper) and not nep['addedEntries']
eng=work/'candidate-engine.jar';eng.write_bytes(newEngine)
with zipfile.ZipFile(eng) as z:
 for n in (p+'level/Level.class',p+'scheduler/ServerScheduler.class'):assert z.read(n)==payload[n]
base=repo/'recovery-r16/candidates/stage763-owner-cadence-phase-audit/Stage763OwnerPhaseProbe.java'
layout=repo/'recovery-r16/candidates/stage763-stage771-owner-composition-design/derive_layout.py'
ms775=work/'775-source';ms775.mkdir();run(sys.executable,layout,base,ms775/'Stage763OwnerPhaseProbe.java')
pins={n:H(v) for n,v in payload.items() if n!=m}
pfile=work/'old-pins.json';pfile.write_text(json.dumps(pins))
ms778=work/'778-source';ms778.mkdir();run(sys.executable,previous/'derive_metrics.py',ms775/'Stage763OwnerPhaseProbe.java',pfile,ms778/'Stage763OwnerPhaseProbe.java')
assert fh(ms778/'Stage763OwnerPhaseProbe.java')=='194ad61adcad777603e51dfd9455cc323a59ae1e3a6baf80e08a1751774e80d1'
oldm=compile_one(ms778/'Stage763OwnerPhaseProbe.java',baseEngine,work/'old-metrics')
assert set(oldm)=={m} and oldm[m]==payload[m]
pfile=work/'new-pins.json';pfile.write_text(json.dumps({n:H(v) for n,v in newHelper.items()}))
ms=work/'new-metrics-src';ms.mkdir()
run(sys.executable,here/'derive_metrics.py',ms778/'Stage763OwnerPhaseProbe.java',pfile,ms/'Stage763OwnerPhaseProbe.java')
newm=compile_one(ms/'Stage763OwnerPhaseProbe.java',eng,work/'new-metrics')
assert set(newm)=={m}
newMetrics,nmp=raw.splice(metrics,newm,{})
assert nmp['exactArchiveInverse'] and nmp['inverseSHA']==H(metrics) and nmp['changedEntries']==[m] and not nmp['addedEntries']
met=work/'candidate-metrics.jar';met.write_bytes(newMetrics)
rc=module('rawexact',repo/'recovery-r16/evidence/stage773b-independent-raw-bytecode-proof/rawcomp.py')
def compare(a,b,allowed,required,stable):
 x=rc.CF(a);y=rc.CF(b);same=[];changed=[]
 for k in sorted(set(x.methods)|set(y.methods)):
  l=rc.method(x,k,x.methods[k])[0] if k in x.methods else None
  r=rc.method(y,k,y.methods[k])[0] if k in y.methods else None
  if l==r:same.append(k[0]+k[1])
  else:
   assert k[0] in allowed or (k[0].startswith('lambda$ownerHeartbeat$') and 'ownerHeartbeat' in allowed),k
   changed.append(k[0]+k[1])
 assert required<={v.split('(')[0] for v in changed}
 assert all(any(v.startswith(n+'(') for v in same) for n in stable)
 return {'same':same,'changed':changed}
hproof=compare(oldHelperClasses['stage778/HeartbeatProbe.class'],newHelper['stage778/HeartbeatProbe.class'],
 {'armVerified','ownerHeartbeat','stop','activationBoundary','clearPending','refusePending','finishPending','cancelPending','activationWitness'},
 {'armVerified','ownerHeartbeat','stop','activationBoundary','clearPending','refusePending','finishPending','cancelPending','activationWitness'},
 {'sync','collect','snapshot','active','prepare','eligible','caller','hash','regular','marker'})
sproof=compare(oldHelperClasses['stage778/HeartbeatProbe$Session.class'],newHelper['stage778/HeartbeatProbe$Session.class'],
 {'<init>'},{'<init>'},{'cpuNow','selected'})
mproof=compare(oldm[m],newm[m],{'validHeartbeatImage','observe','observeHeartbeat'},{'validHeartbeatImage','observe','observeHeartbeat'},
 {'eligible','sameOwner','arm','validWindow','validLayout','validTraceImage','create','close','refuse','marker','digest','regular','availableForContract'})
guard=work/'guard';guard.mkdir();run('javac','--release','25','-proc:none','-d',guard,previous/'VerifyActivation.java')
root=work/'build771'/'paired-on';(root/'engine').mkdir(parents=True);(root/'plugins').mkdir()
assert fh(frozenArchive)=='5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'
with zipfile.ZipFile(frozenArchive) as z:kit=z.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')
assert H(kit)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
with zipfile.ZipFile(io.BytesIO(kit)) as z:frozen=z.read('powernukkitx.jar')
coreSHA=H(frozen);assert coreSHA=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
(root/'powernukkitx.jar').write_bytes(frozen);shutil.copyfile(eng,root/'engine/powernukkitx.jar');shutil.copyfile(met,root/'plugins/NetworkReadinessProbe.jar')
for n,s in {'.pnxterra-nexuz-bench':'PNXRTP-NEXUZ-BENCH-v1\n','.pnxterra-stage695-cloud-test':'PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(root)+'\n','.pnxterra-stage771-prearm':'PNXRTP-STAGE771-PREARM-v1\n'+str(root)+'\n'+coreSHA+'\n','.pnxterra-stage763-owner-phase':'PNXRTP-STAGE763-OWNER-PHASE-v1\n'+str(root)+'\n'+coreSHA+'\n','.pnxterra-stage778-heartbeat':'PNXRTP-STAGE778-HEARTBEAT-v1\n'+str(root)+'\n'+coreSHA+'\n02a22c138bcdcfaf94cd1a3285e40bbaca8be758028f8b07b2c42417494d9270\n'}.items():(root/n).write_text(s)
cp=str(guard)+os.pathsep+str(root/'engine/powernukkitx.jar')
for mode in ['off','positive','missing-marker']:
 if mode=='missing-marker':(root/'.pnxterra-stage778-heartbeat').unlink()
 run('java','-Xverify:all','-Dpnxterra.stage771.prearmTrace=true','-Dpnxterra.stage763.ownerPhaseProfile=true','-Dpnx.stage778.heartbeatProbe='+str(mode!='off').lower(),'-cp',cp,'VerifyActivation',root/'plugins/NetworkReadinessProbe.jar',mode,cwd=root)
stub=work/'stub-src';stub.mkdir()
for rel,source in json.loads((here/'synthetic-sources.json').read_text()).items():
 f=stub/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(source)
classes=work/'synthetic-classes';classes.mkdir()
run('javac','--release','25','-proc:none','-d',classes,newHelperSrc/'HeartbeatProbe.java',*sorted(stub.rglob('*.java')))
for mode in ('positive','badField','badCount','badTick','badPlayer','wrongOwner','stopBefore'):
 run('java','-Xverify:all','-Dpnx.stage778.heartbeatProbe=true','-cp',classes,'stage782b.Contract',mode)
traceSrc=repo/'recovery-r16/candidates/stage776-native-owner-trace-composition/trace.py'
newTrace=work/'trace.py';run(sys.executable,here/'derive_trace.py',traceSrc,newTrace);run(sys.executable,newTrace,'--self-test')
t=module('corrected_trace',newTrace)
with zipfile.ZipFile(nArchive) as z:
 assert z.testzip() is None
 class ZPath:
  def __init__(self,n):self.n=n
  def __truediv__(self,q):return ZPath(self.n+'/'+q)
  def read_text(self,errors='strict'):return z.read(self.n).decode(errors=errors)
 opinions={}
 for mode in t.MODES:
  try:opinions[mode]=t.arm(ZPath('pair-evidence/'+mode),mode)['exactSuccessfulTrace']
  except KeyError:opinions[mode]=False
 assert opinions=={'off':True,'off-cold':True,'on':False,'on-cold':False}
 original=json.loads(z.read('pair-evidence/stage776-prearm-trace.json'));assert not original['allActualPrearmSuccess']
 strict=json.loads(z.read('pair-evidence/paired-stage782-strict.json'));assert not strict['productionAcceptance'] and strict['issues']
offline={'actualOldArchiveSHA':fh(nArchive),'offlineCorrectedTraceOpinion':opinions,'allActualPrearmSuccess':False,'strictPass':False,'originalTraceNotOverwritten':True,'nativeRun':False}
(out/'offline-trace-replay.json').write_text(json.dumps(offline,indent=2)+'\n')
newParser=work/'heartbeat.py';run(sys.executable,here/'derive_heartbeat.py',design/'heartbeat.py',newParser);run(sys.executable,newParser,'--self-test')
report={'scope':'build only, native not run','baselineEngineSHA':H(engine),'baselineMetricsSHA':H(metrics),'engineRawInverse':nep,'metricsRawInverse':nmp,
 'newPayloadSHA':{n:H(v) for n,v in {**newHelper,**newm}.items()},'unchangedActualLevelSchedulerPayloads':True,
 'oldHelperAndMetricsRecompiledExact':True,'helperMethods':hproof,'sessionMethods':sproof,'metricsMethods':mproof,
 'sourceSHA':{'helper':fh(newHelperSrc/'HeartbeatProbe.java'),'metrics':fh(ms/'Stage763OwnerPhaseProbe.java'),'trace':fh(newTrace),'heartbeatParser':fh(newParser)},'actualSetupGuardContract':True,'syntheticBoundaryContracts':7,'ordinalParserSyntheticPositive':True,'offlineTraceReplay':offline,
 'actualOwnerActivationProven':False,'actualOrdinalCoverageProven':False,'nativeActivationAuthorized':False}
for n,v in {**newHelper,**newm}.items():
 f=out/'candidate-classes'/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
(out/'build-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE782B_BUILD_ONLY actual setup, synthetic boundary, exact raw inverse and offline trace replay; no native')
