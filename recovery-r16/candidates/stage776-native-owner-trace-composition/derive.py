#!/usr/bin/env python3
"""Stage776 exact flags/artifact/trace-only adaptation of actual Stage773c driver and Stage767 owner parser."""
import pathlib,hashlib,shutil,json
R=[["'d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'","'2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a'"],["'-Dpnxterra.stage763.ownerPhaseProfile=false','-Dpnxterra.stage771.prearmTrace='+str(ARM=='on').lower(),","'-Dpnxterra.stage763.ownerPhaseProfile='+str(ARM=='on').lower(),'-Dpnxterra.stage771.prearmTrace=true',"],["'-Dpnx.fixture.coTravel=true','-Dpnxterra.stage771.prearmTrace='+str(ARM=='on').lower(),","'-Dpnx.fixture.coTravel=true','-Dpnxterra.stage771.prearmTrace=true',"],["Stage773 exact Stage771 prearm trace only, Stage703 local fixture and Stage712 verify-only mirror, native hosted loopback","Stage776 exact owner phase diagnostic under shared Stage771 trace, Stage703 local fixture and Stage712 verify-only mirror, native hosted loopback"],["result['stage767ConfiguredFlags']={'ownerPhaseProfile':False,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False}","result['stage767ConfiguredFlags']={'ownerPhaseProfile':ARM=='on','verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False}"],["result['stage773ConfiguredFlags']={'stage771PrearmTrace':ARM=='on','ownerPhaseProfile':False,'verifyMirror':True,'behaviorChanged':False}","result['stage776ConfiguredFlags']={'stage771PrearmTrace':True,'ownerPhaseProfile':ARM=='on','verifyMirror':True,'behaviorChanged':False}"]]
S=[["prearm local session diagnostic only","owner phase diagnostic with both Stage771 prearm traces enabled"],["Only Stage771 bounded local prearm trace flag differs","Only Stage763 bounded native owner phase profiler flag differs"],["paired-stage773-strict.json","paired-stage776-strict.json"],["P121_STAGE773_STRICT_PAIR","P121_STAGE776_STRICT_PAIR"]]
A=[["METRICS_SHA='d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'","METRICS_SHA='2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a'"],["    state=json.loads((p/'result.json').read_text());on=mode.startswith('on')","    state=json.loads((p/'result.json').read_text());on=mode.startswith('on')\n    trace=json.loads((p.parent/'stage776-prearm-trace.json').read_text())\n    req(trace['arms'][mode]['exactSuccessfulTrace'],'both actual Stage771 sessions must be positively traced on each arm')\n    req(state['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':on,'verifyMirror':True,'behaviorChanged':False},'same prearm trace both arms, only owner flag differs')"],["strict-stage767-exit.txt","strict-stage776-exit.txt"],["stage767-owner-phase-witness.json","stage776-owner-phase-witness.json"],["P121_STAGE767_PROFILE_RESULT","P121_STAGE776_PROFILE_RESULT"],["actual cloud native existing Level profiler, no behavior or cadence change; bounded window attribution only and strict native movement preserved; no performance/phone/Nexuz/release claim","actual cloud native existing Level profiler with both Stage771 prearm traces positively observed; no behavior or cadence change, bounded owner windows and strict native movement; no performance/phone/Nexuz/release claim"]]
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def derive(s,rs):
    o=s
    for a,b in rs:
        assert s.count(a)==1,a;s=s.replace(a,b,1)
    r=s
    for a,b in reversed(rs):
        assert r.count(b)==1,b;r=r.replace(b,a,1)
    assert r==o
    return s
base=pathlib.Path("build705/stage773-driver");out=pathlib.Path("build705/stage776-driver");out.mkdir(exist_ok=False)
r=(base/"run.py").read_text();s=(base/"strict.py").read_text();a=pathlib.Path("recovery-r16/candidates/stage767-native-owner-phase-windows/analyze.py").read_text()
assert h(r)=="3683a2069903711f12c3aa74b61ff3a95ec3176b5fdb85e802e1ba6b4a7310ba" and h(s)=="bcdb408337442211e138acff44ffc7157170117d86aaedafe9e5158d7603743c" and h(a)=="066e9a3276f23a58a8757d375bcf50338417199688588ba438c16aa6bc283af5"
x=derive(r,R);y=derive(s,S);z=derive(a,A)
assert h(x)=="993b58c18c5d713a4a093ef22a0aa294a8b1bc895b71075fc90440c865446c02" and h(y)=="f631fe90b88eeca88f2ad60cb173cef9010686ccbe75d2310f94dcbfe6b81107" and h(z)=="a9294a47d8d6b518e8a07b0f71df7f21f5777ea70ab5aad403abacb1fbe0ee96"
for name,body in (("run.py",x),("strict.py",y),("analyze.py",z)):
    compile(body,name,"exec");(out/name).write_text(body)
shutil.copyfile(base/"fixture_config.py",out/"fixture_config.py")
print("P121_STAGE776_DERIVE",json.dumps({"run":h(x),"strict":h(y),"ownerParser":h(z),"inverse":True,"strictThresholdsChanged":False,"traceAlwaysOn":True},sort_keys=True))
