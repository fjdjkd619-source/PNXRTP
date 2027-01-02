#!/usr/bin/env python3
"""Stage781 exact actual Stage777b archived class composition; no source rebuild of the selected diagnostic."""
import zipfile,pathlib,hashlib,json,sys
H=lambda b:hashlib.sha256(b).hexdigest()
B=pathlib.Path("build781")
PINS={
  "build777b/input.log": {
    "size": 168,
    "sha": "d7d5a252f340bd22bea7d870e5fd3c27c3ab9a513f4e590168d60691ef37098a"
  },
  "build777b/input-proof.json": {
    "size": 4751,
    "sha": "90d9cd3ef7cdd0fda02a8f771991cb8ceea9903b979810aa322bacf1270876b3"
  },
  "build777b/metrics.log": {
    "size": 302,
    "sha": "b6d9f1a671f10391f69982e5fa77f36d4f8e1f22958723c02a651b3b82cdfc88"
  },
  "build777b/overlay.log": {
    "size": 716,
    "sha": "cddf0898d1b6d805456ee76158f23d7b1f47f061e1396d99e0b27110a102e682"
  },
  "build777b/overlay-proof.json": {
    "size": 856,
    "sha": "9220e7e22dccf24eaf3fbbfa4a7c199e8f143457d582f6b123ff602b289a6d67"
  },
  "build777b/contract.log": {
    "size": 271,
    "sha": "f4cc3fa33e136a700495a112f07ff5155ab02910c3aad5fe4c2d936c00416e13"
  },
  "build777b/NetworkReadinessProbe.jar": {
    "size": 39179,
    "sha": "bff18d3d605c0e0b22ff05f64f5cb9cd1e2b258f09fa22b5411fd539074a8a04"
  },
  "build777b/classes/org/powernukkitx/level/Stage777PublisherProbe$Row.class": {
    "size": 1614,
    "sha": "687fc42bfe4faf39e6fbdb19d4414c277130cf03756321a421079a56d0eaebec"
  },
  "build777b/classes/org/powernukkitx/level/Stage777PublisherProbe$State.class": {
    "size": 1013,
    "sha": "42d343f10d15fbff0036fce56ae831e802891f6c19e5e69812f8b35fce2cec22"
  },
  "build777b/classes/org/powernukkitx/level/Stage777PublisherProbe.class": {
    "size": 17783,
    "sha": "73745d1d8c984b1958fcb7f39398dbc281c67c7ae4495ad711188c8d6bd7e303"
  },
  "build777b/777-old/org/powernukkitx/level/PlayerChunkManager.class": {
    "size": 24594,
    "sha": "102ddd3668e3ddf69cd5bca333fd6399282a3a043784fc08de244da3a2b93872"
  },
  "build705/exact-fixture-identity.log": {
    "size": 1327,
    "sha": "8130a799e3e402f56bd5da8c1bfb64571fc8b2a3ea56a070b6d4ea94a85c06e9"
  },
  "build705/exact-sparse-mirror.log": {
    "size": 1363,
    "sha": "99f161c009e099b2fcd563addc88ff857d4691449917e97ca8ec56338f022ccd"
  },
  "build771/proof/rawcomp-report.json": {
    "size": 22808,
    "sha": "eb81e72fc26949538e51d557fd7d27acb2a6257a92f530dfaf19ec48dcdf40e2"
  },
  "build771/proof/raw-gate.log": {
    "size": 22948,
    "sha": "154d2c4f3019e94f47636e7d19a6a0bbc49a31852102bfd3345982eb9ebf4c4a"
  }
}
ARC='8a897d7f18642a591347832bf9d646e811123288679398fe5fd62b8ff5710a7a'
BASE='3a77e8861bb15b0cbab0a0fde14bafa56ec42ba1557e976a682f5d42750b42b0'
FINAL='b0d5ea76aaaef5d57b89909d7ac40047cf7edc0e3165dce5f60563cccab4d540'
ADAPTER='e8830d332ace1e1f4c72599a5416381b500771998bf8829423c4c47cb375e3bd'
METRICS='bff18d3d605c0e0b22ff05f64f5cb9cd1e2b258f09fa22b5411fd539074a8a04'
PCM='org/powernukkitx/level/PlayerChunkManager.class'
PREFIX='org/powernukkitx/level/Stage777PublisherProbe'
def need(x,m):assert x,m
def rows(z):
 names=z.namelist();need(len(names)==len(set(names)),'duplicate ZIP entries');return {n:H(z.read(n)) for n in names}
def canonical(d):return H(''.join(n+'\t'+d[n]+'\n' for n in sorted(d)).encode())
def main():
 a=B/'777b-archive.zip';need(a.stat().st_size==53514 and H(a.read_bytes())==ARC,'actual archived build pin')
 with zipfile.ZipFile(a) as z:
  need(set(z.namelist())==set(PINS) and len(z.namelist())==15 and z.testzip() is None,'all actual archived members exact/CRC')
  need(all(len(z.read(n))==v['size'] and H(z.read(n))==v['sha'] for n,v in PINS.items()),'actual archived member hashes')
  inp=json.loads(z.read('build777b/input-proof.json'));out=json.loads(z.read('build777b/overlay-proof.json'))
  need(inp['core']['canonicalEntrySHA']==BASE and inp['adapter']['canonicalEntrySHA']==ADAPTER and out['canonicalEntrySHA']==FINAL,'actual archived payload proofs')
  need(inp['nativeRun'] is False and out['nativeRun'] is False and out['otherEntriesExact'] is True,'actual archived build-only limits')
  need(b'P121_STAGE777B_BUILD_CONTRACT_PASS rawClone=true actualCandidateLoader=true actualSplitMetricsLoader=true actualAdapterPayload=true flagsPositive=2 flagsNegative=4 layoutPositive=2 layoutNegative=6 rowPositive=5 rowNegative=4 noNative=true' in z.read('build777b/contract.log'),'actual Java25 proof')
  changes={PCM:z.read('build777b/777-old/'+PCM)}
  for n in (PREFIX+'.class',PREFIX+'$Row.class',PREFIX+'$State.class'):changes[n]=z.read('build777b/classes/'+n)
  need({n:H(v) for n,v in changes.items()}==out['changes'],'actual archived candidate class images')
  metrics=z.read('build777b/NetworkReadinessProbe.jar');need(H(metrics)==METRICS,'actual archived metrics')
 base=pathlib.Path('build771/fixture-trace.jar');adapter=pathlib.Path('build705/712-adapter.jar')
 with zipfile.ZipFile(base) as z:
  original=rows(z);need(len(original)==44358 and canonical(original)==BASE,'exact full rebuilt local fixture payload against actual Stage777b')
  need(all(original[n]==h for n,h in inp['core']['deltaPins'].items()),'all exact actual local auth/UUID/trace payloads')
  need(original[PCM]=='3f5539749918d335f8b98bf68f59584cae50c230241ca431745dcd5d3525668c','actual original PCM')
 with zipfile.ZipFile(adapter) as z:
  d=rows(z);need(len(d)==6339 and canonical(d)==ADAPTER,'exact full adapter payload against actual Stage777b')
 candidate=B/'candidate.jar'
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(candidate,'w') as b:
  names=a.namelist();need(set(changes)&set(names)=={PCM},'exact original whitelist')
  for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
  for k in sorted(set(changes)-set(names)):b.writestr(k,changes[k],compress_type=zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(candidate) as z:
  n=rows(z);need(len(n)==44361 and canonical(n)==FINAL and z.testzip() is None,'exact whole actual candidate payload')
  need(set(n)-set(original)==set(changes)-{PCM} and {k for k in original if n[k]!=original[k]}=={PCM},'no other engine payload change')
 (B/'NetworkReadinessProbe.jar').write_bytes(metrics)
 report={'sourceArtifact':18461655405,'archiveSha':ARC,'allMemberPinsExact':True,'actualRebuiltBaseWholeSHA':H(base.read_bytes()),'actualRebuiltBaseCanonicalSHA':BASE,'actualCandidateWholeSHA':H(candidate.read_bytes()),'actualCandidateCanonicalSHA':FINAL,'actualAdapterWholeSHA':H(adapter.read_bytes()),'actualAdapterCanonicalSHA':ADAPTER,'actualMetricsSHA':METRICS,'actualChanges':{n:H(v) for n,v in changes.items()},'historicalWholeJarMetadataIdentityNotClaimed':True,'noNativeRunHere':True}
 (B/'composition-proof.json').write_text(json.dumps(report,indent=2));print('P121_STAGE781_ACTUAL_EXACT_COMPOSITION',json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
