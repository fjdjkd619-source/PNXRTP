#!/usr/bin/env python3
"""Stage782 exact driver/strict/owner-parser adaptation of actual Stage776 generated source; no native execution."""
import hashlib,json,pathlib,shutil,sys
P=pathlib.Path
H=lambda s:hashlib.sha256(s.encode()).hexdigest()
if len(sys.argv)!=4:raise SystemExit('usage: derive.py build705/stage776-driver compose-proof.json new-driver-directory')
base,proofFile,out=map(P,sys.argv[1:]);proof=json.loads(proofFile.read_text());metrics=proof['metrics']['candidateSHA']
assert len(metrics)==64 and all(c in '0123456789abcdef' for c in metrics)
assert proof['metrics']['exactArchiveInverse'] and proof['engine']['exactArchiveInverse']
R=[
 ("'2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a'","'"+metrics+"'"),
 ("'-Dpnxterra.stage763.ownerPhaseProfile='+str(ARM=='on').lower(),'-Dpnxterra.stage771.prearmTrace=true',","'-Dpnxterra.stage763.ownerPhaseProfile=true','-Dpnxterra.stage771.prearmTrace=true','-Dpnx.stage778.heartbeatProbe='+str(ARM=='on').lower(),"),
 ("nativeMarker=ROOT/'.pnxterra-stage763-owner-phase'","heartbeatMarker=ROOT/'.pnxterra-stage778-heartbeat'\nassert heartbeatMarker.is_file() and not heartbeatMarker.is_symlink() and heartbeatMarker.read_text()=='PNXRTP-STAGE778-HEARTBEAT-v1\\n'+str(ROOT)+'\\n'+CORE_SHA+'\\n02a22c138bcdcfaf94cd1a3285e40bbaca8be758028f8b07b2c42417494d9270\\n'\nnativeMarker=ROOT/'.pnxterra-stage763-owner-phase'"),
 ("Stage776 exact owner phase diagnostic under shared Stage771 trace, Stage703 local fixture and Stage712 verify-only mirror, native hosted loopback","Stage782 exact owner heartbeat attribution under shared Stage771 trace and Stage763 profiler, native hosted loopback"),
 ("result['stage767ConfiguredFlags']={'ownerPhaseProfile':ARM=='on','verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False}","result['stage767ConfiguredFlags']={'ownerPhaseProfile':True,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False}"),
 ("result['stage776ConfiguredFlags']={'stage771PrearmTrace':True,'ownerPhaseProfile':ARM=='on','verifyMirror':True,'behaviorChanged':False}","result['stage776ConfiguredFlags']={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'verifyMirror':True,'behaviorChanged':False}\nresult['stage782ConfiguredFlags']={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'heartbeatProbe':ARM=='on','verifyMirror':True,'behaviorChanged':False}")
]
S=[
 ("owner phase diagnostic with both Stage771 prearm traces enabled","heartbeat scheduler observer contrast with both Stage771 traces and Stage763 owner phase profiles enabled"),
 ("Only Stage763 bounded native owner phase profiler flag differs","Only Stage778B bounded heartbeat probe flag differs"),
 ("paired-stage776-strict.json","paired-stage782-strict.json"),
 ("P121_STAGE776_STRICT_PAIR","P121_STAGE782_STRICT_PAIR")
]
A=[
 ("LEVEL_SHA='1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01'","LEVEL_SHA='8915761fef1c31a258bbce183c76ea7ed55d2844d7bf5bc68d93034702802482'"),
 ("METRICS_SHA='2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a'","METRICS_SHA='"+metrics+"'"),
 ('READY="P121_STAGE763_PROFILE_READY nativeLevelSHA="+LEVEL_SHA+" noCoreOverlay=true"','READY="P121_STAGE763_PROFILE_READY nativeLevelSHA="+LEVEL_SHA+" noCoreOverlay=false"'),
 ("req(state['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':on,'verifyMirror':True,'behaviorChanged':False},'same prearm trace both arms, only owner flag differs')","req(state['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'verifyMirror':True,'behaviorChanged':False},'same prearm trace and owner profile both arms')\n    req(state['stage782ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'heartbeatProbe':on,'verifyMirror':True,'behaviorChanged':False},'only heartbeat flag differs')"),
 ("req(state['stage767ConfiguredFlags']=={'ownerPhaseProfile':on,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False},'exact observer flag contrast')","req(state['stage767ConfiguredFlags']=={'ownerPhaseProfile':True,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False},'both owner profilers enabled')"),
 ("    if not on:\n        if ready or arms or refusals or rawrows:issues.append('default-off native profiler marker unexpectedly present')\n        return result\n","    # Stage782 requires the same positive owner profile in both arms. Heartbeat OFF markers checked separately.\n"),
 ("strict-stage776-exit.txt","strict-stage782-exit.txt"),("stage776-owner-phase-witness.json","stage782-owner-phase-witness.json"),("P121_STAGE776_PROFILE_RESULT","P121_STAGE782_PROFILE_RESULT")
]
def apply(s,rs):
 original=s
 for a,b in rs:
  assert s.count(a)==1,a;s=s.replace(a,b,1)
 back=s
 for a,b in reversed(rs):
  assert back.count(b)==1,b;back=back.replace(b,a,1)
 assert back==original
 return s
expected={'run.py':'993b58c18c5d713a4a093ef22a0aa294a8b1bc895b71075fc90440c865446c02','strict.py':'f631fe90b88eeca88f2ad60cb173cef9010686ccbe75d2310f94dcbfe6b81107','analyze.py':'a9294a47d8d6b518e8a07b0f71df7f21f5777ea70ab5aad403abacb1fbe0ee96'}
out.mkdir(exist_ok=False);result={}
for name,rows in [('run.py',R),('strict.py',S),('analyze.py',A)]:
 s=(base/name).read_text();assert H(s)==expected[name],name
 candidate=apply(s,rows);compile(candidate,name,'exec');(out/name).write_text(candidate);result[name]=H(candidate)
shutil.copyfile(base/'fixture_config.py',out/'fixture_config.py')
print('P121_STAGE782_DERIVE',json.dumps({'outputs':result,'inverse':True,'strictThresholdsChanged':False,'traceAndOwnerProfileBothOn':True,'heartbeatFlagOnly':True,'nativeRun':False},sort_keys=True))
