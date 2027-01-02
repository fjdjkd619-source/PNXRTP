#!/usr/bin/env python3
"""Independent Stage789 overlay and full checksum inventory verifier."""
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
assert sha(a)=="66924cbf47cf3d970ea8ac175430f26171a14e36bd93288bc12dfdec643fcde5"
assert sha(c)=="ab91c2b8e59624e57178476bc5b0d493151d28465125934a8b369fc27bc280f8"
old_archive=members(a,"prior outer")['PNXRTP-STAGE774-OFFLINE-COLD-BENCHMARK-ONLY.zip'][0]
plugin=members(c,"candidate outer")['stage786-output/PNXRTP-Stage786-NIGHTLY-UNACCEPTED.jar'][0]
assert sha(old_archive)=="9e2d65b5eabb565d1078ca093d3c8a45199afbc372ef527be4f95a7dc06aa46d"
assert sha(plugin)=="fd6caa5666e362789b8be3d861c16ff8023eda0a5c0ebae93ccd3af023cfa2b0"
result=(out/'PNXRTP-STAGE789-NIGHTLY-BENCHMARK-ONLY.zip').read_bytes()
old,new=members(old_archive,"prior inner"),members(result,"result")
added=sorted(set(new)-set(old))
changed=sorted(n for n in old if old[n][0]!=new[n][0])
assert len(old)==1991 and len(new)==1993 and set(old)<=set(new)
assert added==['STAGE789-NIGHTLY-BENCHMARK-RU.md','start-nightly-prewarm.sh']
assert changed==['ENGINE_SHA256SUMS','MANIFEST.json','SHA256SUMS','plugins/PNXRTP-1.2.0-P121.jar']
assert all(old[n][1:]==new[n][1:] for n in old)
assert new['plugins/PNXRTP-1.2.0-P121.jar'][0]==plugin
here=Path(__file__).parent
for n in added:assert new[n][0]==(here/n).read_bytes()
assert stat.S_IMODE(new['start-nightly-prewarm.sh'][1]>>16)==0o755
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
assert len(h)==1989 and set(h)=={n for n in new if not n.endswith('/')} - {'SHA256SUMS'}
m=json.loads(new['MANIFEST.json'][0]);before=json.loads(old['MANIFEST.json'][0])
assert m['priorStage774OfflineBenchmark']==before['offlineBenchmark'] and m['priorStage757OfflineBenchmark']==before['priorStage757OfflineBenchmark']
assert all(m[k]==v for k,v in before.items() if k not in ('status','candidateLabel','pregenPlugin','offlineBenchmark'))
assert not m['productionAcceptance'] and not m['includesExistingWorlds'] and m['strictStoppedPhysicalGate'].startswith('RED 60;')
n=m['offlineBenchmark'];assert not n['defaultEnabled'] and n['manualSpawnOnly'] and n['explicitCanonicalQuotaRoot']
assert n['softBytes']==20000000000 and n['reserveBytes']==2000000000 and n['effectiveSoftRefusalBytes']==18000000000
assert n['actualHostedFiniteRawAckCount']==113 and n['actualHostedLowBudgetRefusal'] and not n['actualAcceptedDrainBoundaryProven'] and not n['actualJoinTested'] and not n['nativeOfflineSafetyGate']
assert not n['realHostVerified'] and not n['release'] and not n['deploymentAuthorized']
v=json.loads((out/'verification.json').read_text())
assert v['archiveSha256']==sha(result) and v['archiveBytes']==len(result) and v['unchangedFiles']==1984
assert (out/'PNXRTP-STAGE789-NIGHTLY-BENCHMARK-ONLY.zip.sha256').read_text()==sha(result)+"  PNXRTP-STAGE789-NIGHTLY-BENCHMARK-ONLY.zip\n"
proof={'archiveSha256':sha(result),'archiveBytes':len(result),'baseEntries':len(old),'resultEntries':len(new),'unchangedFiles':1984,
       'addedSha256':{n:sha(new[n][0]) for n in added},'changedOldNewSha256':{n:[sha(old[n][0]),sha(new[n][0])] for n in changed},
       'engineHashRows':len(eng_new),'archiveHashRows':len(h),'modesAndBodiesExact':True,'productionAcceptance':False,
       'actualJoinTested':False,'actualAcceptedDrainBoundaryProven':False,'runtimeExecuted':False,'realHostAccessed':False}
(out/'independent-overlay-proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
print(json.dumps(proof,sort_keys=True))
