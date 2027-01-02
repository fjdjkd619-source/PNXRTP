#!/usr/bin/env python3
"""Stage798 direct target experiment: use exact Stage796 fixture startup and stop."""
import hashlib
import pathlib
import shutil
import json

O=pathlib.Path('build705/saved-area-driver')
S=pathlib.Path(__file__).resolve().parent
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def replace_exact(s,changes):
    old=s
    for a,b in changes:
        assert s.count(a)==1,a;s=s.replace(a,b,1)
    inverse=s
    for a,b in reversed(changes):
        assert inverse.count(b)==1,b;inverse=inverse.replace(b,a,1)
    assert inverse==old
    return s
r=(O/'run.py').read_text();assert h(r)=='1b208d0e014348573ed74327573a78bf5f161a2575bdac7f8f602b5ae2a7af4b'
a=(O/'authority.py').read_text()
assert a==(S.parent/'stage796-saved-area-compaction-repeat/authority.py').read_text()
startup="        if startup is None:raise RuntimeError('native server did not start')"
p=r.index(startup)+len(startup)
stop_start=r.index("except Exception as exc:error=",p)
stop_end=r.index("sample_cgroup()\nassert sha(ADDON)==ADAPTER_SHA",stop_start)
stop=r[stop_start:stop_end]
assert "saved_area.issue(server,'rtpgen stop');time.sleep(1)" in stop and "server.wait(timeout=180)" in stop
prefix=r[:p]
reps=[
 ("import saved_area,proof","import saved_area,proof,target_support"),
 ("assert os.environ['PNX_SAVED_PHASE'] in ('pregen','play')\nPREGEN=os.environ['PNX_SAVED_PHASE']=='pregen'\nassert COLD!=PREGEN",
  "PHASE=os.environ['PNX_TARGET_PHASE'];assert PHASE in ('old','fresh','cold') and COLD==(PHASE=='cold')\nPREGEN=not COLD\nEXPECTED=os.environ['PNX_TARGET_HASH'];assert EXPECTED==target_support.HASHES[PHASE]"),
 ("assert ROOT.name=='paired-'+ARM and ROOT.parent.name=='build771', 'local disposable fixture only'",
  "assert ROOT.name==('paired-off-target-old' if PHASE=='old' else 'paired-off-target-candidate') and ROOT.parent.name=='build771', 'local disposable target fixture only'"),
 ("restoreProof=saved_area.restore_pregenerated(ROOT,E,ARM)","restoreProof=target_support.restore_target(ROOT,E)"),
 ("initialPins=saved_area.pins(ROOT)",
  "initialPins=saved_area.pins(ROOT)\ninitialPins['plugins/Stage797TargetProbe-TEST-ONLY.jar']=sha(ROOT/'plugins/Stage797TargetProbe-TEST-ONLY.jar')\nassert initialPins['plugins/Stage797TargetProbe-TEST-ONLY.jar']==target_support.PROBE_SHA\nassert ADAPTER_SHA==target_support.ADAPTERS[PHASE]\nassert (ROOT/'.pnxterra-stage797-target-probe').read_text()=='PNXRTP-STAGE797-CLOUD-TARGET-v1\\n'+str(ROOT)+'\\n'"),
 ("'-Dpnxterra.stage794.canonicalHeap=true',",
  "'-Dpnxterra.stage794.canonicalHeap=true','-Dpnxterra.stage797.targetProbeRoot='+str(ROOT),'-Dpnxterra.stage797.targetProbePhase='+PHASE,'-Dpnxterra.stage797.targetProbeHash='+EXPECTED,")
]
assert prefix.count("'-Dpnxterra.stage794.canonicalHeap=true',")==1
prefix2=replace_exact(prefix,reps)
new=prefix2+"""
        state='TARGET_MONITORING'
        state=target_support.wait_target(server,ROOT,E,PHASE,EXPECTED,sample_cgroup)
"""+stop+"""
sample_cgroup()
target_support.finish(ROOT,E,PHASE,EXPECTED,server,startup,state,error,policy[0],receipt_sha,
                      initialPins,restoreProof,cgroupSamples,metrics_sha,fixture_core_sha)
"""
# Keep the original authority and only add observation of the exact native witness in its existing parser.
changes=[
 ("self.max_event=0","self.max_event=0;self.targetWitnesses=[]"),
 ("                r.data(1048576)\n            physics=r.count(2_000_000)",
  "                body=r.data(1048576)\n                if pos==(-13,-26,-478):\n                    self.targetWitnesses.append({'seq':s,'anchor':[x,z],'feature':feature,'structure':structure,'origin':[ox,oy,oz],'rotation':rot,'ordinal':ordinal,'pos':list(pos),'type':name,'nbtHex':body.hex(),'nbtSHA':sha(body)})\n            physics=r.count(2_000_000)"),
 ("'uniqueLogicalIdentities':{str(k):len(v) for k,v in hist.ids.items()}}",
  "'uniqueLogicalIdentities':{str(k):len(v) for k,v in hist.ids.items()},'targetWitnesses':hist.targetWitnesses}")
]
aa=replace_exact(a,changes)
assert h(prefix)=='7f8c1c24900cfe9030e4afe3271b77a0868c62ed8bbbea770c0596fe63bdaedd' and h(stop)=='f14513f03ef71e88dbd4111a8307ec32d20ee655375886ad5efacd6241386b76'
assert h(new)=='b385836e87dedd41603604d109c00eecddeb5a71ce54925b446acc4f1767cd56' and h(aa)=='8c625a2bbb3689d7c465508b9654226d1a08ba8ab7411ee4704963cf1d3d2afd'
compile(new,'run798.py','exec');compile(aa,'authority_target.py','exec')
(O/'run798.py').write_text(new);(O/'authority_target.py').write_text(aa)
shutil.copyfile(S/'target_support.py',O/'target_support.py')
shutil.copyfile(S/'gate798.py',O/'gate798.py')
print(json.dumps({'actualStage796Run':h(r),'originalPrefix':h(prefix),'newPrefix':h(prefix2),'originalStop':h(stop),
                  'newRun':h(new),'originalAuthority':h(a),'targetAuthority':h(aa),'exactPrefixInverse':True,
                  'exactOriginalStop':True,'exactAuthorityInverse':True,'nativeMovementNotRun':True,
                  'productionAcceptance':False}))
