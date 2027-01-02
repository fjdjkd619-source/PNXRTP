#!/usr/bin/env python3
"""Stage793 exact Stage776 hosted driver derivation. No changes to native classes or client."""
from pathlib import Path
import hashlib,json,shutil,ast
B=Path('build705/stage776-driver'); O=Path('build705/stage793-driver')
S=Path(__file__).resolve().parent
def h(s):return hashlib.sha256(s.encode()).hexdigest()
original=(B/'run.py').read_text()
assert h(original)=='993b58c18c5d713a4a093ef22a0aa294a8b1bc895b71075fc90440c865446c02'
def segment(a,b):
    assert original.count(a)==1 and (b is None or original.count(b)==1)
    i=original.index(a);j=len(original) if b is None else original.index(b,i)
    return original[i:j]
reps=json.loads("[[\"from fixture_config import checkpoint,restore\",\"from fixture_config import checkpoint\\nimport join_guard\"],[\"assert ARM in ('off','on') and ROOT.is_dir() and E.is_dir()\",\"assert os.environ.get('GITHUB_ACTIONS')=='true' and ARM=='off' and ROOT.is_dir() and E.is_dir()\"],[\"seed=int(os.environ['PNX_STAGE705_SEED']);assert seed in (999,20261228)\",\"seed=int(os.environ['PNX_STAGE705_SEED']);assert seed==999 and os.environ['PNX_STAGE705_DUAL']=='false'\"],[\"restoreProof=restore(ROOT,E,ARM)\",\"restoreProof=join_guard.restore(ROOT,E,ARM)\"],[\"receipt_sha=sha(policy[0])\",\"receipt_sha=sha(policy[0])\\ninitialPins=join_guard.pins(ROOT)\\nassert ROOT==ROOT.resolve() and ' ' not in str(ROOT) and ROOT.is_relative_to(pathlib.Path.cwd().resolve())\"],[\"'-Dpnxterra.stage763.ownerPhaseProfile='+str(ARM=='on').lower(),'-Dpnxterra.stage771.prearmTrace=true',\",\"'-Dpnxterra.stage763.ownerPhaseProfile=false','-Dpnxterra.stage771.prearmTrace=true',\\n            '-Dpnxrtp.stage686.autoTravel=false','-Dpnxrtp.stage738.offlineProbePipeline=true','-Dpnxrtp.stage762.offlinePersistedBatchPipeline=false',\\n            '-Dpnxrtp.nightly.enabled=true',f'-Dpnxrtp.nightly.root={ROOT}','-Dpnxrtp.nightly.softBytes=20000000000','-Dpnxrtp.nightly.reserveBytes=2000000000',\"],[\"server=None;clients={};spawn={};armed=False;startup=None;error=None;state='STARTUP_TIMEOUT'\",\"server=None;clients={};join=None;startup=None;error=None;state='STARTUP_TIMEOUT'\"],[\"try:server.stdin.write(b'stop\\\\n');server.stdin.flush();server.wait(timeout=180)\",\"try:\\n                server.stdin.write(b'rtpgen stop\\\\n');server.stdin.flush();time.sleep(1)\\n                server.stdin.write(b'stop\\\\n');server.stdin.flush();server.wait(timeout=180)\"],[\"receipt_after=sha(policy[0])\",\"receipt_after=sha(policy[0])\\nassert join_guard.pins(ROOT)==initialPins\"]]")
reps.extend([
    (segment("        begin=time.monotonic();state='CLIENT_REFUSED_OR_TIMEOUT'","except Exception as exc:error="),"        state='JOIN_GUARD_IN_PROGRESS'\n        join=join_guard.run(ROOT,E,server,clients,java,PROBE,JAR,port,env,sample_cgroup,COLD)\n        state='JOIN_GUARD_COMPLETE'\n"),
    (segment("# Independent stopped WAL parse: exact version/sequence and CRC per frame.","rleRows=[]"),"# Independent stopped WAL parse: actual CRC32C, world/version/sequence and raw.\nphysical=None;wal_error=None;raw_error=None;raw={}\ntry:\n    assert server is not None and server.returncode==0\n    physical=join_guard.stopped_physical(ROOT,E)\nexcept Exception as exc:wal_error=type(exc).__name__+': '+str(exc)\nlog=text(E/'server.log');rawLog=log+'\\n'+text(ROOT/'logs/server.log')\ntry:raw=join_guard.physical.raw(rawLog)\nexcept Exception as exc:raw_error=type(exc).__name__+': '+str(exc)\n"),
    (segment("rleRows=[]",None),"result={'scope':'Stage793 actual hosted loopback native join/guard/logout only; no Nexuz, mobile, movement or release claim','cold':COLD,'expectedPort':port,'expectedUdp':media,'restoreProof':restoreProof,'checkpointProof':checkpointProof,\n        'cloudPathMarkerBound':marker.read_text()=='PNXRTP-STAGE695-CLOUD-TEST-v1\\n'+str(ROOT)+'\\n','localLoopbackOnly':True,'arm':ARM,'seed':seed,'adapterSha':ADAPTER_SHA,'frozenCoreSha':CORE_SHA,'localFixtureCoreSha':fixture_core_sha,\n        'policyBefore':receipt_sha,'policyAfter':receipt_after,'pins':initialPins,'cpus':sorted(server_affinity),'startupSeconds':startup,'join':join,'state':state,'error':error,'serverExit':None if server is None else server.returncode,\n        'clientExit':{n:c.returncode for n,c in clients.items()},'nativeCgroupAttached':'P121_HARD_TARGET_CGROUP_ATTACHED' in log,'raw':raw,'physical':physical,'walError':wal_error,'rawError':raw_error,\n        'durableError':any(b in rawLog for b in join_guard.BAD),'actualJoinGuardGate':bool(not COLD and join and join.get('heldNoNewEntries') and join.get('automaticResumeObserved') and join.get('completedArea')),\n        'productionAcceptance':False,'originalStrictMovementNotRun':True,'cgroupSamples':cgroupSamples}\nassert result['cloudPathMarkerBound']\nif not join_guard.finish(ROOT,E,result,log,rawLog):raise RuntimeError('Stage793 persistence proof red')\nprint('P121_STAGE793_RESULT',json.dumps({k:v for k,v in result.items() if k not in ('raw','physical','pins','cgroupSamples','join')}),flush=True)\n")])
r=original
for a,b in reps:
    assert r.count(a)==1,a
    r=r.replace(a,b,1)
undo=r
for a,b in reversed(reps):
    assert undo.count(b)==1,b
    undo=undo.replace(b,a,1)
assert undo==original
assert h(r)=='1c905244139da24fd8c97b55c1f34550ca0020f82c63253320a8f9cc49774868'
ast.parse(r);O.mkdir(exist_ok=False)
(O/'run.py').write_text(r)
shutil.copyfile(B/'fixture_config.py',O/'fixture_config.py')
P=Path('recovery-r16/candidates/saved-area-native-playback/proof.py')
blob=lambda b:hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()
assert blob(P.read_bytes())=='e84ff956112d53220b662a3d51ae7d931c1093e1'
shutil.copyfile(P,O/'physical_proof.py')
for n in ('join_guard.py','audit.py','contracts.py'):shutil.copyfile(S/n,O/n)
print(json.dumps({'original':h(original),'derived':h(r),'inverse':True,'nativeClassesUnchanged':True,'exactReconnectClientUnchanged':True,'physicalWalProofSourceExact':True}))
