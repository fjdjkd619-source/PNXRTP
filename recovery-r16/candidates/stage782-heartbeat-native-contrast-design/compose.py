#!/usr/bin/env python3
"""Stage782 exact actual Stage778B class payload raw ZIP composition; no native start."""
import hashlib,io,json,pathlib,sys,zipfile
from raw_splice import splice
P=pathlib.Path
H=lambda b:hashlib.sha256(b).hexdigest()
if len(sys.argv)!=7:raise SystemExit('usage: compose.py Stage778B.zip fixture-trace.jar Stage775b-metrics.jar Stage773c-raw-gate.log Stage776-exact-metrics.json new-output')
artifact,engine,metrics,rawGate,metricsGate,out=map(P,sys.argv[1:])
assert not out.exists()
assert 'P121_STAGE773C_EXACT_RAW_GATE classes=17 unchangedMethods=142 allowedChanged=13 unallowed=0 oldAndNewClassPins=47 nativeRunBeforeGate=false' in rawGate.read_text()
g=json.loads(metricsGate.read_text())
assert g['sourceArtifact']==18457217207 and g['metricsJarSHA']=='2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a' and g['actualCandidateEngineTracePins'] and g['exactGuardBuildEvidence'] and g['noNativeRunHere']
raw=artifact.read_bytes();assert H(raw)=='34eff0186766a12ccbeef35cc1b084d15461fbf836050e35c26db6d37d97d2ed'
p='org/powernukkitx/';m=p+'terra/probe/Stage763OwnerPhaseProbe.class'
expected={p+'level/Level.class':'8915761fef1c31a258bbce183c76ea7ed55d2844d7bf5bc68d93034702802482',p+'scheduler/ServerScheduler.class':'30a515c3088665e653705344f80096de55d06e47a08767833081079448a16376','stage778/HeartbeatProbe$Session.class':'259c2bfc7f72a7ee02269209753b48adc46fc709e915a0f9c3067b4616b444c5','stage778/HeartbeatProbe.class':'a6c1de33c758b6b5829e95b255ba5f90aa569ce6173f6260dcc1cebace372c08',m:'436df2fb609a40cae3607767c59c1c4c23293e433a79629b3e149d018f702162'}
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None and set(z.namelist())=={'build-proof.json'}|{'candidate-classes/'+n for n in expected}
 assert H(z.read('build-proof.json'))=='fb053645414bbd430006447558b93bce6d4ffde103c1be5d3225308d24d52fbd'
 proof=json.loads(z.read('build-proof.json'))
 assert proof['positiveSetupGuardContract'] and proof['invalidMarkerAndArbitraryCallerNegative'] and not proof['nativeActivationAuthorized']
 assert proof['actualOrdinalPlan']=={'start':0,'stride':32,'count':32,'last':992}
 payload={n:z.read('candidate-classes/'+n) for n in expected};assert all(H(payload[n])==h for n,h in expected.items())
oldEngine=engine.read_bytes();oldMetrics=metrics.read_bytes()
assert H(oldMetrics)==g['metricsJarSHA']
with zipfile.ZipFile(io.BytesIO(oldEngine)) as z:
 assert len(z.namelist())==44358 and len(set(z.namelist()))==44358
 pins={p+'level/Level.class':'1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01',p+'scheduler/ServerScheduler.class':'a4c95759a66ddad917ebc438e4fa2494fe4e2c0a24f6413df7b128257e3eccf8',p+'network/process/handler/LoginHandler.class':'04d9c82899ae8f154f4d38490c0d08fe46bbf67463f9b299125dc11bb220bb57',p+'network/process/handler/Stage771PrearmTrace.class':'1b41d36c0c75032d2a363ce00d8d4998d4188ca511ac5231af4450db9924392f',p+'network/process/handler/Stage771PrearmTrace$TraceCounter.class':'521f50133baedd5105027beacc82cb752e93762d17974b111433cbf51e7a85b9'}
 assert all(H(z.read(n))==h for n,h in pins.items())
with zipfile.ZipFile(io.BytesIO(oldMetrics)) as z:
 assert len(z.namelist())==9 and H(z.read(m))=='24985e0bafef4c4424402528848861b9bc69952db7bddc62f999dcf1c15da105'
 assert H(z.read(p+'terra/probe/R16NetworkReadinessProbe.class'))=='761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21'
changes={n:payload[n] for n in expected if n.startswith(p) and n!=m};add={n:payload[n] for n in expected if n.startswith('stage778/')}
e,ep=splice(oldEngine,changes,add);mm,mp=splice(oldMetrics,{m:payload[m]}, {})
assert H(engine.read_bytes())==ep['originalSHA'] and H(metrics.read_bytes())==mp['originalSHA']
assert ep['exactArchiveInverse'] and mp['exactArchiveInverse']
out.mkdir()
(out/'fixture-heartbeat.jar').write_bytes(e);(out/'NetworkReadinessProbe.jar').write_bytes(mm)
record={'artifactSHA':H(raw),'payloadSHA':expected,'engine':ep,'metrics':mp,'prearmAndMetricsGatesReused':True,'nativeRun':False,'nativeActivationAuthorized':False}
(out/'compose-proof.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
print('P121_STAGE782_RAW_COMPOSITION',json.dumps(record,sort_keys=True))
