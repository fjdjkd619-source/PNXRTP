#!/usr/bin/env python3
"""Stage796 smallest additive derivation from original actual r512 generated driver.
No motion/client/route/timeout/strict gate edits."""
import hashlib,json,pathlib,shutil
O=pathlib.Path('build705/saved-area-driver')
S=pathlib.Path(__file__).resolve().parent
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def blob(s):
    b=s.encode();return hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest()
def derive(s,reps):
    before=s
    for a,b in reps:
        assert s.count(a)==1,a;s=s.replace(a,b,1)
    back=s
    for a,b in reversed(reps):
        assert back.count(b)==1,b;back=back.replace(b,a,1)
    assert back==before
    return s
r=(O/'run.py').read_text();a=(O/'saved_area.py').read_text()
assert h(r)=='6a6f28285627e85e46eb35cfb4770b9314d7a718ab82bd0d5f6f8b4926fb6079'
assert blob(a)=='ce1f9f936c9bfd428eb5f61b58193a5c6906886b'
assert h((O/'strict.py').read_text())=='f631fe90b88eeca88f2ad60cb173cef9010686ccbe75d2310f94dcbfe6b81107'
assert blob((O/'proof.py').read_text())=='e84ff956112d53220b662a3d51ae7d931c1093e1'
assert blob((O/'gate.py').read_text())=='5013748f6d4a7dfcd71d56d7d5b8d4fbe5136b3a'
assert blob((O/'contracts.py').read_text())=='2b52883f5a539eb1d295b06ffdc686ed2d1f8745'
assert blob((O/'fixture_config.py').read_text())=='befaa53cb1a9e20c76391e6935b03d6c0f88da69'
R=[
 ("'-Dpnxterra.stage763.ownerPhaseProfile=false','-Dpnxterra.stage771.prearmTrace=true','-Dpnxrtp.stage686.autoTravel=false','-Dpnxrtp.stage738.offlineProbePipeline='+str(PREGEN).lower(),",
  "'-Dpnxterra.stage763.ownerPhaseProfile=false','-Dpnxterra.stage771.prearmTrace=true','-Dpnxrtp.stage686.autoTravel=false','-Dpnxrtp.stage738.offlineProbePipeline='+str(PREGEN).lower(),'-Dpnxterra.stage794.canonicalHeap=true',"),
 ("Stage776 exact owner phase diagnostic under shared Stage771 trace, Stage703 local fixture and Stage712 verify-only mirror, native hosted loopback",
  "Stage796 exact r512 saved-area repeat, Stage712 verify-only sparse mirror plus opt-in actual Stage794 canonical journal overlay, native hosted loopback"),
 ("    assert server is not None and server.returncode==0\n    physical,stage743WalArchive=saved_area.physical(ROOT,E,PREGEN,ARM)\n    acks=physical['acks'];frames=physical['frames']",
  "    assert server is not None and server.poll() is not None\n    physical,stage743WalArchive=saved_area.physical(ROOT,E,PREGEN,ARM)\n    acks=physical['acks'];frames=physical['frames']\n    assert server.returncode==0,'native non-graceful stop: archive forensic only'"),
 ("result['stage767ConfiguredFlags']={'ownerPhaseProfile':ARM=='on','verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False}",
  "result['stage767ConfiguredFlags']={'ownerPhaseProfile':False,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':True}\nresult['stage796CanonicalHeap']=True"),
]
start=a.index('def physical(root,e,pregen,arm):');end=a.index('def pregen_finish(',start)
A=[
 ('import proof\n','import proof,authority\n'),
 (a[start:end],"def physical(root,e,pregen,arm):\n    return authority.capture(root,e,pregen,arm)\n"),
 ("        record['persistenceProof']=proof.persisted_proof(record,physical)\n        assert (e/'pregen-status.json').is_file()",
  "        record['persistenceProof']=proof.persisted_proof(record,physical)\n        record['stage796PregenProof']=authority.pregen_checks(e,record,physical,log,raw_log)\n        assert (e/'pregen-status.json').is_file()"),
]
rr=derive(r,R);aa=derive(a,A)
assert h(rr)=='1b208d0e014348573ed74327573a78bf5f161a2575bdac7f8f602b5ae2a7af4b'
assert h(aa)=='bec2b41064f217a84eb785c9daff7d7d31e543f5458da798132492c65d673433'
compile(rr,'stage796 run.py','exec');compile(aa,'stage796 saved_area.py','exec')
assert r.count("while server.poll() is None and time.monotonic()-begin<780:")==rr.count("while server.poll() is None and time.monotonic()-begin<780:")==1
assert a.count('while time.monotonic()-begin<8700:')==aa.count('while time.monotonic()-begin<8700:')==1
assert a[a.index('def offline('):a.index('def physical(')]==aa[aa.index('def offline('):aa.index('def physical(')]
# Exact original enclosed native client block, no gait/near/receipt/TPS changes.
p="        else:\n            saved_area.idle(server,E)"
q="except Exception as exc:error="
assert r[r.index(p):r.index(q)]==rr[rr.index(p):rr.index(q)]
(O/'run.py').write_text(rr);(O/'saved_area.py').write_text(aa)
for n in ('authority.py','prior.py','replay_gate.py','authority_contracts.py'):shutil.copyfile(S/n,O/n)
print(json.dumps({'originalRun':h(r),'derivedRun':h(rr),'originalSavedArea':h(a),'derivedSavedArea':h(aa),
                  'inverse':True,'strictGateByteExact':True,'nativeClientBlockByteExact':True,
                  'offlineAndRestoreFunctionsByteExact':True,'145minuteNativeLimitUnchanged':True,
                  'nativeRun':False,'productionAcceptance':False}))
