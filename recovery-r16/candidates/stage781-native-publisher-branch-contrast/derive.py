#!/usr/bin/env python3
"""Stage781 exact Stage773c driver/strict and Stage776 trace derivation; publisher observation only."""
import pathlib,hashlib,shutil,json
R=[
 ["'d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'","'bff18d3d605c0e0b22ff05f64f5cb9cd1e2b258f09fa22b5411fd539074a8a04'"],
 ["'-Dpnxterra.stage763.ownerPhaseProfile=false','-Dpnxterra.stage771.prearmTrace='+str(ARM=='on').lower(),","'-Dpnxterra.stage763.ownerPhaseProfile=false','-Dpnxterra.stage771.prearmTrace=true','-Dpnxterra.stage777.publisherBranches='+str(ARM=='on').lower(),'-Dpnxterra.stage777.engineSHA='+fixture_core_sha,'-Dpnxterra.stage777.adapterSHA='+ADAPTER_SHA,"],
 ["'-Dpnx.fixture.coTravel=true','-Dpnxterra.stage771.prearmTrace='+str(ARM=='on').lower(),","'-Dpnx.fixture.coTravel=true','-Dpnxterra.stage771.prearmTrace=true',"],
 ["nativeMarker=ROOT/'.pnxterra-stage763-owner-phase'","pubMarker=ROOT/'.pnxterra-stage777-publisher'\nassert pubMarker.is_file() and not pubMarker.is_symlink() and pubMarker.read_text()=='PNXRTP-STAGE777B-PUBLISHER-v1\\n'+str(ROOT)+'\\n'+CORE_SHA+'\\n102ddd3668e3ddf69cd5bca333fd6399282a3a043784fc08de244da3a2b93872\\n'+fixture_core_sha+'\\n'+ADAPTER_SHA+'\\ne8830d332ace1e1f4c72599a5416381b500771998bf8829423c4c47cb375e3bd\\n'+metrics_sha+'\\n'\nnativeMarker=ROOT/'.pnxterra-stage763-owner-phase'"],
 ["Stage773 exact Stage771 prearm trace only, Stage703 local fixture and Stage712 verify-only mirror, native hosted loopback","Stage781 exact publisher branch diagnostic with shared Stage771 trace ON and Stage763 owner profile OFF, Stage703 local fixture and Stage712 verify-only mirror, native hosted loopback"],
 ["result['stage773ConfiguredFlags']={'stage771PrearmTrace':ARM=='on','ownerPhaseProfile':False,'verifyMirror':True,'behaviorChanged':False}","result['stage773ConfiguredFlags']={'stage771PrearmTrace':True,'ownerPhaseProfile':False,'verifyMirror':True,'behaviorChanged':False}\nresult['stage781ConfiguredFlags']={'stage771PrearmTrace':True,'ownerPhaseProfile':False,'verifyMirror':True,'verifyTrace':True,'publisherBranches':ARM=='on','behaviorChanged':False}"]
]
S=[["prearm local session diagnostic only","publisher branch diagnostic with Stage771 trace shared"],["Only Stage771 bounded local prearm trace flag differs","Only Stage777 bounded publisher branch observer flag differs"],["paired-stage773-strict.json","paired-stage781-strict.json"],["P121_STAGE773_STRICT_PAIR","P121_STAGE781_STRICT_PAIR"]]
T=[["d['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False}","d['stage781ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':False,'verifyMirror':True,'verifyTrace':True,'publisherBranches':mode.startswith('on'),'behaviorChanged':False}"],["stage776-prearm-trace.json","stage781-prearm-trace.json"],["P121_STAGE776_PREARM_TRACE","P121_STAGE781_PREARM_TRACE"],["P121_STAGE776_TRACE_CONTRACT","P121_STAGE781_TRACE_CONTRACT"]]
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
if __name__=='__main__':
    base=pathlib.Path("build705/stage773-driver");out=pathlib.Path("build705/stage781-driver");out.mkdir(exist_ok=False)
    r=(base/"run.py").read_text();s=(base/"strict.py").read_text();t=pathlib.Path("recovery-r16/candidates/stage776-native-owner-trace-composition/trace.py").read_text()
    assert h(r)=="3683a2069903711f12c3aa74b61ff3a95ec3176b5fdb85e802e1ba6b4a7310ba" and h(s)=="bcdb408337442211e138acff44ffc7157170117d86aaedafe9e5158d7603743c"
    assert h(t)=="4f6a7791bff5f9d34bb297c480bf988499f6b1151934826a2f0dc1b55fdf4135"
    x=derive(r,R);y=derive(s,S);z=derive(t,T)
    assert [h(x),h(y),h(z)]==["9194e5bf071f939e281e3de8dd4930e813c3cd106fd67bd720bf861cdb6a62bd","cd32ca8a0cd3e52f7da32649a23fdf15f2276a2b2bbb196d23b0820ee00c5cf7","4fc22b85174c932b39dd6ef1e494e7bc3271219b6b640411408bf66a2f1be63b"]
    for name,body in (("run.py",x),("strict.py",y),("trace.py",z)):
        compile(body,name,"exec");(out/name).write_text(body)
    shutil.copyfile(base/"fixture_config.py",out/"fixture_config.py")
    print("P121_STAGE781_DERIVE",json.dumps({"run":h(x),"strict":h(y),"trace":h(z),"inverse":True,"strictThresholdsChanged":False,"traceAlwaysOn":True,"ownerAlwaysOff":True},sort_keys=True))
