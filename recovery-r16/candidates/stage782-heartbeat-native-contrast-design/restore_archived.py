#!/usr/bin/env python3
"""Stage782 native preflight: exact actual raw build archive, no native launch."""
import hashlib,io,json,pathlib,sys,zipfile
H=lambda b:hashlib.sha256(b).hexdigest()
PINS={
    "build782/compose-proof.json": "18b7097838f8cbd1d31475e4b969ba7d8da16ca8bc4a898e05c5e523c554da42",
    "build782/raw-guard.log": "0c29679ffac6086f8af3e4eeebcb1241022939003c363faf811103c5f1341ede",
    "build782/NetworkReadinessProbe.jar": "4fd5a23cbbd80d51c4e184b552a41bfdd3e156f090b2b35383b3181931251345",
    "build771/fixture-trace.jar": "fdd46dfde84fd3be21274f6acae20e81a91aa448bfc7afcbbde402d773e8614f",
    "build771/proof/raw-gate.log": "95ccb45f4aac765d3b909c7fcabbe6cd961487674b5cab00decfa242418e1066",
    "build776/proof/exact-metrics.json": "84e7c3403031dcb3d3a4c89781235d84f7d2fa3cd97f8adcf192b1282904e7e4",
    "build705/767-fixture-core-sha.txt": "1c5d6bd5f4dcf31f113c611635826e6ab8205f619ae518fc16e4efb8e545bcd4",
    "build705/767-metrics-sha.txt": "f40b6147d900fd1ceea60f944e31bc02038bc5132471f8f37f2db8a8a0f3d0bc"
}
OUTER='553e9287e55a13be97d7f715256d2c37c21a7deb43fbe41b5308a85b1afbe559'
ORIGINAL='fdd46dfde84fd3be21274f6acae20e81a91aa448bfc7afcbbde402d773e8614f'
ENGINE='ab3623cb810a57b3f7b5b87419a876e038ec8a17b55ba39c6f83ee61a86174bf'
METRICS='4fd5a23cbbd80d51c4e184b552a41bfdd3e156f090b2b35383b3181931251345'
def verify(raw,fresh):
 assert len(raw)==89805706 and H(raw)==OUTER
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==8
  assert {n:H(z.read(n)) for n in z.namelist()}==PINS
  old=z.read('build771/fixture-trace.jar');metrics=z.read('build782/NetworkReadinessProbe.jar');proof=z.read('build782/compose-proof.json')
  p=json.loads(proof);assert p['artifactSHA']=='34eff0186766a12ccbeef35cc1b084d15461fbf836050e35c26db6d37d97d2ed'
  assert H(old)==ORIGINAL==p['engine']['originalSHA']==p['engine']['inverseSHA']
  assert H(metrics)==METRICS==p['metrics']['candidateSHA']
  assert p['engine']['candidateSHA']==ENGINE and p['engine']['originalEntries']==44358 and p['engine']['untouchedRawLocalRecordsExact']==44356
  assert p['metrics']['originalEntries']==9 and p['metrics']['untouchedRawLocalRecordsExact']==8
  assert all(p[k]['allOriginalMetadataExact'] and p[k]['exactArchiveInverse'] and not p[k]['nativeRun'] for k in ('engine','metrics'))
  assert p['prearmAndMetricsGatesReused'] and not p['nativeRun'] and not p['nativeActivationAuthorized']
  assert z.read('build705/767-fixture-core-sha.txt').decode().strip()==ENGINE and z.read('build705/767-metrics-sha.txt').decode().strip()==METRICS
  guard=z.read('build782/raw-guard.log').decode().splitlines()
  assert [l for l in guard if l.startswith('P121_STAGE778B_BUILD_GUARD')]==['P121_STAGE778B_BUILD_GUARD mode='+mode+' setupOnly=true ordinalPlanExact=true noServerOrLevelStarted=true' for mode in ('off','positive','missing-marker')]
  assert sum(l.startswith('P121_STAGE763_PROFILE_READY ') for l in guard)==2 and sum(l=='P121_STAGE763_PROFILE_REFUSE guard=IllegalStateException' for l in guard)==1
  assert 'P121_STAGE773C_EXACT_RAW_GATE classes=17 unchangedMethods=142 allowedChanged=13 unallowed=0 oldAndNewClassPins=47 nativeRunBeforeGate=false' in z.read('build771/proof/raw-gate.log').decode()
  g=json.loads(z.read('build776/proof/exact-metrics.json'));assert g['actualCandidateEngineTracePins'] and g['exactGuardBuildEvidence'] and g['noNativeRunHere']
 with zipfile.ZipFile(io.BytesIO(old)) as a,zipfile.ZipFile(io.BytesIO(fresh)) as b:
  assert a.testzip() is None and b.testzip() is None
  assert a.namelist()==b.namelist() and len(a.namelist())==len(set(a.namelist()))==44358
  assert all(a.read(n)==b.read(n) for n in a.namelist()),'fresh recreated fixture payload differs from actual archived setup fixture'
 return old,metrics,proof,{'archiveSHA':OUTER,'archivedOriginalFixtureSHA':ORIGINAL,'freshFixtureSHA':H(fresh),'freshFixtureEntryPayloadsExact':True,'freshFixtureEntryCount':44358,'expectedRawEngineSHA':ENGINE,'expectedRawMetricsSHA':METRICS,'actualSetupGuardPinsVerified':True,'nativeRun':False}
def main():
 archive,fresh,out=map(pathlib.Path,sys.argv[1:])
 assert not out.exists()
 old,metrics,proof,record=verify(archive.read_bytes(),fresh.read_bytes())
 out.mkdir()
 (out/'fixture-trace.jar').write_bytes(old)
 (out/'NetworkReadinessProbe.jar').write_bytes(metrics)
 (out/'compose-proof.json').write_bytes(proof)
 (out/'restore-proof.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
 print('P121_STAGE782_ARCHIVED_RAW_RESTORE',json.dumps(record,sort_keys=True))
if __name__=='__main__':main()
