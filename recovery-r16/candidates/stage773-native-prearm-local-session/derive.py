#!/usr/bin/env python3
import pathlib,hashlib,shutil,json
R=[["assert ROOT.name=='paired-'+ARM and ROOT.parent.name=='build705'","assert ROOT.name=='paired-'+ARM and ROOT.parent.name=='build771'"],["'-Dpnxterra.stage763.ownerPhaseProfile='+str(ARM=='on').lower(),","'-Dpnxterra.stage763.ownerPhaseProfile=false','-Dpnxterra.stage771.prearmTrace='+str(ARM=='on').lower(),"],["'-Dpnx.fixture.coTravel=true','-Dpnx.fixture.stage720ColdSettle='","'-Dpnx.fixture.coTravel=true','-Dpnxterra.stage771.prearmTrace='+str(ARM=='on').lower(),'-Dpnx.fixture.stage720ColdSettle='"],["nativeMarker=ROOT/'.pnxterra-stage763-owner-phase'","traceMarker=ROOT/'.pnxterra-stage771-prearm'\nassert traceMarker.is_file() and not traceMarker.is_symlink() and traceMarker.read_text()=='PNXRTP-STAGE771-PREARM-v1\\n'+str(ROOT)+'\\n'+CORE_SHA+'\\n'\nassert PROBE==ROOT.parent/'probe-classes'\nnativeMarker=ROOT/'.pnxterra-stage763-owner-phase'"],["Stage767 exact built-in owner phase profiler diagnostic only, Stage703 core and Stage712 verify-only mirror, native hosted loopback","Stage773 exact Stage771 prearm trace only, Stage703 local fixture and Stage712 verify-only mirror, native hosted loopback"],["result['stage767ConfiguredFlags']={'ownerPhaseProfile':ARM=='on','verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False}","result['stage767ConfiguredFlags']={'ownerPhaseProfile':False,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False}\nresult['stage773ConfiguredFlags']={'stage771PrearmTrace':ARM=='on','ownerPhaseProfile':False,'verifyMirror':True,'behaviorChanged':False}"]]
S=[["built-in owner phase profiler diagnostic only","prearm local session diagnostic only"],["Only built-in Level profiler observation differs","Only Stage771 bounded local prearm trace flag differs"],["paired-stage767-strict.json","paired-stage773-strict.json"],["P121_STAGE767_STRICT_PAIR","P121_STAGE773_STRICT_PAIR"]]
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
base=pathlib.Path("build705/stage767-driver");out=pathlib.Path("build705/stage773-driver");out.mkdir(exist_ok=False)
r=(base/"run.py").read_text();s=(base/"strict.py").read_text()
assert h(r)=="faa147299ac2ba5a7cbe9530846bca378a88d3a2b792924be232fd99c07fba1a" and h(s)=="e5c837c0526fb3c83cc30efba83573c589db7c00a772293b39afe3f2c0bf0473"
a=derive(r,R);b=derive(s,S)
assert h(a)=="3683a2069903711f12c3aa74b61ff3a95ec3176b5fdb85e802e1ba6b4a7310ba" and h(b)=="bcdb408337442211e138acff44ffc7157170117d86aaedafe9e5158d7603743c"
compile(a,"run.py","exec");compile(b,"strict.py","exec")
(out/"run.py").write_text(a);(out/"strict.py").write_text(b);shutil.copyfile(base/"fixture_config.py",out/"fixture_config.py")
print("P121_STAGE773_DERIVE",json.dumps({"run":h(a),"strict":h(b),"inverse":True,"strictThresholdsChanged":False,"ownerProfileAlwaysOff":True},sort_keys=True))
