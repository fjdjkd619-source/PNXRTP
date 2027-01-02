#!/usr/bin/env python3
"""Independent Stage792 overlay and full checksum inventory verifier."""
import hashlib,io,json,stat,sys,zipfile
from pathlib import Path
assert len(sys.argv)==4
bo,co,out=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
def members(data,kind):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None,kind
        return {i.filename:(z.read(i),i.external_attr,i.create_system) for i in z.infolist()}
a=bo.read_bytes();c=co.read_bytes()
assert sha(a)=="e73654230a2e3aab510bb7d66b89b1b93b6898d050a8cb324320bd19eac68bc9"
assert sha(c)=="cde4c9a1c96a21320f8e8a1223f43ce1feaeb9831b33d91511c6f9dcd98370b0"
old_archive=members(a,"prior outer")['PNXRTP-STAGE789-NIGHTLY-BENCHMARK-ONLY.zip'][0]
plugin=members(c,"candidate outer")['stage790-output/PNXRTP-Stage790-DEADLINE-UNACCEPTED.jar'][0]
assert sha(old_archive)=="4d97c54f922acef2217a98a1a07b714b44c0d3d1872578a506dbbe2ca5aa978f"
assert sha(plugin)=="4a721156fbb33b182a4ce8ae5757ade17695b38135f151e35e98084ed3719182"
result=(out/'PNXRTP-STAGE792-NIGHTLY-DEADLINE-BENCHMARK-ONLY.zip').read_bytes()
old,new=members(old_archive,"prior inner"),members(result,"result")
added=sorted(set(new)-set(old))
changed=sorted(n for n in old if old[n][0]!=new[n][0])
assert len(old)==1993 and len(new)==1995 and set(old)<=set(new)
assert added==['STAGE792-NIGHTLY-DEADLINE-BENCHMARK-RU.md','start-nightly-deadline-bench.sh']
assert changed==['ENGINE_SHA256SUMS','MANIFEST.json','SHA256SUMS','plugins/PNXRTP-1.2.0-P121.jar']
assert all(old[n][1:]==new[n][1:] for n in old)
assert new['plugins/PNXRTP-1.2.0-P121.jar'][0]==plugin
here=Path(__file__).parent
for n in added:assert new[n][0]==(here/n).read_bytes()
assert stat.S_IMODE(new['start-nightly-deadline-bench.sh'][1]>>16)==0o755
assert {n for n in new if n.startswith('worlds/') and not n.endswith('/')}=={'worlds/world/config.json'}
def hashes(n,tree):
    rows={}
    for line in tree[n][0].decode().splitlines():
        d,r=line.split('  ',1);assert r not in rows and sha(tree[r][0])==d
        rows[r]=d
    return rows
eng_old=hashes('ENGINE_SHA256SUMS',old);eng_new=hashes('ENGINE_SHA256SUMS',new)
assert len(eng_old)==len(eng_new)==1935 and set(eng_old)==set(eng_new)
assert {n for n in eng_old if eng_old[n]!=eng_new[n]}=={'plugins/PNXRTP-1.2.0-P121.jar'}
h=hashes('SHA256SUMS',new)
assert len(h)==1991 and set(h)=={n for n in new if not n.endswith('/')} - {'SHA256SUMS'}
m=json.loads(new['MANIFEST.json'][0]);before=json.loads(old['MANIFEST.json'][0])
assert m['priorStage789OfflineBenchmark']==before['offlineBenchmark'] and m['priorStage774OfflineBenchmark']==before['priorStage774OfflineBenchmark'] and m['priorStage757OfflineBenchmark']==before['priorStage757OfflineBenchmark']
assert all(m[k]==v for k,v in before.items() if k not in ('status','candidateLabel','pregenPlugin','offlineBenchmark'))
assert not m['productionAcceptance'] and not m['includesExistingWorlds'] and m['strictStoppedPhysicalGate'].startswith('RED 60;')
n=m['offlineBenchmark'];assert not n['defaultEnabled'] and n['manualSpawnOnly'] and n['explicitCanonicalQuotaRoot']
assert n['softBytes']==20000000000 and n['reserveBytes']==2000000000 and n['effectiveSoftRefusalBytes']==18000000000
assert n['actualHostedFiniteRawAckCount']==113 and n['actualHostedLowBudgetRefusal'] and not n['actualDiskAcceptedDrainBoundaryProven'] and not n['actualJoinTested']
assert n['actualHostedDeadlineGate'] and n['actualDeadlineAcceptedDrainBoundaryProven'] and n['actualHostedDeadlineSeconds']==45
assert n['explicitBudgetSeconds']=={'min':1,'max':86400,'example':28800} and n['manualStartRequired'] and n['noAutoStop'] and n['noAutoRearm'] and n['restartUnarmed'] and not n['unattendedEightHourProof']
assert not n['realHostVerified'] and not n['release'] and not n['deploymentAuthorized']
v=json.loads((out/'verification.json').read_text())
assert v['archiveSha256']==sha(result) and v['archiveBytes']==len(result) and v['unchangedFiles']==1986
assert (out/'PNXRTP-STAGE792-NIGHTLY-DEADLINE-BENCHMARK-ONLY.zip.sha256').read_text()==sha(result)+"  PNXRTP-STAGE792-NIGHTLY-DEADLINE-BENCHMARK-ONLY.zip\n"
proof={'archiveSha256':sha(result),'archiveBytes':len(result),'baseEntries':len(old),'resultEntries':len(new),'unchangedFiles':1986,
       'addedSha256':{n:sha(new[n][0]) for n in added},'changedOldNewSha256':{n:[sha(old[n][0]),sha(new[n][0])] for n in changed},
       'engineHashRows':len(eng_new),'archiveHashRows':len(h),'modesAndBodiesExact':True,'productionAcceptance':False,
       'actualJoinTested':False,'actualDeadlineAcceptedDrainBoundaryProven':True,'actualDiskAcceptedDrainBoundaryProven':False,'runtimeExecuted':False,'realHostAccessed':False}
(out/'independent-overlay-proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
print(json.dumps(proof,sort_keys=True))
