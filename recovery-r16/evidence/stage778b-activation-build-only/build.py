#!/usr/bin/env python3
"""Stage778B activation composition BUILD ONLY, inputs from exact Stage776 setup + actual Stage778A artifact."""
import copy,hashlib,importlib.util,io,json,os,pathlib,re,shutil,subprocess,sys,zipfile
P=pathlib.Path
H=lambda b:hashlib.sha256(b).hexdigest()
here=P(__file__).resolve().parent
repo=here.parent.parent.parent
def run(*a,**kw):subprocess.run([str(x) for x in a],check=True,**kw)
def filehash(p):return H(P(p).read_bytes())
if len(sys.argv)!=7:raise SystemExit('usage: build.py frozen-core fixture-trace stage775b-metrics stage778a-artifact build771-root output')
frozen,trace,metrics,artifact,build771,out=map(lambda x:P(x).resolve(),sys.argv[1:])
assert build771.name=='build771' and build771.is_dir() and not out.exists()
assert filehash(frozen)=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
assert filehash(metrics)=='2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a'
assert filehash(artifact)=='02a22c138bcdcfaf94cd1a3285e40bbaca8be758028f8b07b2c42417494d9270'
p='org/powernukkitx/';m='org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class'
oldcore={p+'level/Level.class':'1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01',p+'scheduler/ServerScheduler.class':'a4c95759a66ddad917ebc438e4fa2494fe4e2c0a24f6413df7b128257e3eccf8',p+'network/process/handler/LoginHandler.class':'04d9c82899ae8f154f4d38490c0d08fe46bbf67463f9b299125dc11bb220bb57',p+'network/process/handler/Stage771PrearmTrace.class':'1b41d36c0c75032d2a363ce00d8d4998d4188ca511ac5231af4450db9924392f',p+'network/process/handler/Stage771PrearmTrace$TraceCounter.class':'521f50133baedd5105027beacc82cb752e93762d17974b111433cbf51e7a85b9'}
with zipfile.ZipFile(trace) as z:
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    assert all(H(z.read(n))==h for n,h in oldcore.items())
    assert not any(n.startswith('stage778/') for n in z.namelist())
with zipfile.ZipFile(metrics) as z:
    assert z.testzip() is None and H(z.read(m))=='24985e0bafef4c4424402528848861b9bc69952db7bddc62f999dcf1c15da105'
    assert H(z.read(p+'terra/probe/R16NetworkReadinessProbe.class'))=='761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21'
with zipfile.ZipFile(artifact) as z:
    assert z.testzip() is None and H(z.read('build-proof.json'))=='c5998307673afca73677e325e50b2f5d571789408bee3d1a4fc600220b5362ea'
    proof=json.loads(z.read('build-proof.json'))
    assert proof['actualClassVerification'] and proof['syntheticContracts'] and proof['rawEntryInverseExact'] and not proof['nativeActivationAuthorized']
    changes={n:z.read('candidate-classes/'+n) for n in proof['patchedClassSHA256']}
    assert all(H(b)==proof['patchedClassSHA256'][n] for n,b in changes.items())
    for n,h in proof['addedClasses'].items():assert H(z.read('candidate-classes/'+n))==h
    assert set(changes)=={p+'level/Level.class',p+'scheduler/ServerScheduler.class'}
out.mkdir();work=out/'work';work.mkdir()
coreclasses=work/'core-classes';coreclasses.mkdir()
run('javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',trace,'-d',coreclasses,here/'HeartbeatProbe.java')
newhelpers={f.relative_to(coreclasses).as_posix():f.read_bytes() for f in coreclasses.rglob('*.class')}
assert set(newhelpers)=={'stage778/HeartbeatProbe.class','stage778/HeartbeatProbe$Session.class'}
changes.update(newhelpers)
pins={n:H(b) for n,b in changes.items()}
(work/'pins.json').write_text(json.dumps(pins,indent=2)+'\n')
def overlay(before,after,changed):
    with zipfile.ZipFile(before) as a:
        names=a.namelist();nameSet=set(names);assert len(names)==len(nameSet)
        with zipfile.ZipFile(after,'w') as b:
            for info in a.infolist():b.writestr(copy.copy(info),changed.get(info.filename,a.read(info)))
            for n in sorted(set(changed)-set(names)):b.writestr(n,changed[n])
            b.comment=a.comment
        with zipfile.ZipFile(after) as b:
            assert b.testzip() is None and b.namelist()==names+sorted(set(changed)-set(names))
            assert all(b.read(n)==changed.get(n,a.read(n)) for n in names)
            assert all(b.read(n)==v for n,v in changed.items())
            # Reconstruct payload inverse independently; byte-exact archive rollback keeps actual original file.
            inverse=io.BytesIO()
            with zipfile.ZipFile(inverse,'w') as inv:
                for info in b.infolist():
                    if info.filename in nameSet:inv.writestr(copy.copy(info),a.read(info.filename) if info.filename in changed else b.read(info.filename))
                inv.comment=b.comment
            with zipfile.ZipFile(inverse) as inv:
                assert inv.namelist()==names and inv.testzip() is None and all(inv.read(n)==a.read(n) for n in names)
    return {'originalSHA':filehash(before),'reencodedOverlaySHA':filehash(after),'originalEntries':len(names),'changedEntries':sorted(set(changed)&set(names)),'addedEntries':sorted(set(changed)-set(names)),'payloadInverseExact':True,'exactArchiveMetadataProven':False}
engine=work/'engine.jar';engineProof=overlay(trace,engine,changes)
base=repo/'recovery-r16/candidates/stage763-owner-cadence-phase-audit/Stage763OwnerPhaseProbe.java'
derive=repo/'recovery-r16/candidates/stage763-stage771-owner-composition-design/derive_layout.py'
source=work/'775b-source';source.mkdir()
run(sys.executable,derive,base,source/'Stage763OwnerPhaseProbe.java')
assert filehash(source/'Stage763OwnerPhaseProbe.java')=='7db20ddf4aa4e1ae1f3c9ca3f8fcd0162f9a6fe8fca0c8b6398f9551392198b0'
baseclasses=work/'775b-classes';baseclasses.mkdir()
run('javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',frozen,'-d',baseclasses,source/'Stage763OwnerPhaseProbe.java')
assert filehash(baseclasses/m)=='24985e0bafef4c4424402528848861b9bc69952db7bddc62f999dcf1c15da105'
newsrc=work/'778b-source';newsrc.mkdir()
run(sys.executable,here/'derive_metrics.py',source/'Stage763OwnerPhaseProbe.java',work/'pins.json',newsrc/'Stage763OwnerPhaseProbe.java')
newclasses=work/'778b-classes';newclasses.mkdir()
run('javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',engine,'-d',newclasses,newsrc/'Stage763OwnerPhaseProbe.java')
assert {f.relative_to(newclasses).as_posix() for f in newclasses.rglob('*.class')}=={m}
metrics2=work/'metrics.jar';metricsProof=overlay(metrics,metrics2,{m:(newclasses/m).read_bytes()})
# Existing raw CP/bootstrap/control-flow/handler/stackmap normalized comparison.
raw=repo/'recovery-r16/evidence/stage773b-independent-raw-bytecode-proof/rawcomp.py'
spec=importlib.util.spec_from_file_location('rawexact',raw);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
x=r.CF((baseclasses/m).read_bytes());y=r.CF((newclasses/m).read_bytes())
changed=[];same=[]
for k in sorted(set(x.methods)|set(y.methods)):
    a=r.method(x,k,x.methods[k])[0] if k in x.methods else None
    b=r.method(y,k,y.methods[k])[0] if k in y.methods else None
    if a==b:same.append(k[0]+k[1])
    else:
        assert k[0] in {'create','observe','close','validHeartbeatImage','observeHeartbeat'},k
        changed.append(k[0]+k[1])
assert {v.split('(')[0] for v in changed}=={'create','observe','close','validHeartbeatImage','observeHeartbeat'}
assert all(any(v.startswith(n+'(') for v in same) for n in ['sameOwner','eligible','arm','validWindow','refuse','marker','digest','regular','availableForContract','validLayout','validTraceImage'])
verify=work/'verify';verify.mkdir();run('javac','--release','25','-proc:none','-d',verify,here/'VerifyActivation.java')
# Exact existing root naming contract. No server starts, no Server/Level initialization.
root=build771/'paired-on';assert not root.exists();root.mkdir()
(root/'engine').mkdir();(root/'plugins').mkdir()
shutil.copyfile(frozen,root/'powernukkitx.jar');shutil.copyfile(engine,root/'engine/powernukkitx.jar');shutil.copyfile(metrics2,root/'plugins/NetworkReadinessProbe.jar')
coreSHA=filehash(frozen)
for n,s in {'.pnxterra-nexuz-bench':'PNXRTP-NEXUZ-BENCH-v1\n','.pnxterra-stage695-cloud-test':'PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(root)+'\n','.pnxterra-stage771-prearm':'PNXRTP-STAGE771-PREARM-v1\n'+str(root)+'\n'+coreSHA+'\n','.pnxterra-stage763-owner-phase':'PNXRTP-STAGE763-OWNER-PHASE-v1\n'+str(root)+'\n'+coreSHA+'\n','.pnxterra-stage778-heartbeat':'PNXRTP-STAGE778-HEARTBEAT-v1\n'+str(root)+'\n'+coreSHA+'\n'+filehash(artifact)+'\n'}.items():(root/n).write_text(s)
cp=str(verify)+os.pathsep+str(root/'engine/powernukkitx.jar')
for mode in ['off','positive','missing-marker']:
    if mode=='missing-marker':(root/'.pnxterra-stage778-heartbeat').unlink()
    run('java','-Xverify:all','-Dpnxterra.stage771.prearmTrace=true','-Dpnxterra.stage763.ownerPhaseProfile=true','-Dpnx.stage778.heartbeatProbe='+str(mode!='off').lower(),'-cp',cp,'VerifyActivation',root/'plugins/NetworkReadinessProbe.jar',mode,cwd=root)
assert filehash(frozen)==coreSHA
report={'scope':'build only, native not run','engineOverlay':engineProof,'metricsOverlay':metricsProof,'corePayloadSHA':pins,'metricsPayloadSHA':filehash(newclasses/m),'stage775bRecompiledExact':True,'sameMetricsMethods':same,'changedMetricsMethods':changed,'positiveSetupGuardContract':True,'invalidMarkerAndArbitraryCallerNegative':True,'actualOwnerPrearmProven':False,'nativeActivationAuthorized':False,'actualOrdinalPlan':{'start':0,'stride':32,'count':32,'last':992},'actualOrdinalCoverageProven':False}
for n,b in {**changes,m:(newclasses/m).read_bytes()}.items():
    f=out/'candidate-classes'/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
(out/'build-proof.json').write_text(json.dumps(report,indent=2)+'\n')
print('P121_STAGE778B_BUILD_ONLY candidate payloads, activation setup contracts, no native')
