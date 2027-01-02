#!/usr/bin/env python3
"""Stage767 consumes only independently verified Stage763 final build artifact.
Never overlays a native core/adapter class. Exact metrics image proof only.
"""
import hashlib,io,json,sys,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
OUTER_SHA='a7a8d588c59cbf321a1ac9566c1f3be4c38a5bf940079058781180d74b25a879'
METRICS_SHA='d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'
FILES={
'native-methods.json':'e0f80d7603667713508e8ffe60d4328d6ac533686bf626aa484a5d0567c19944',
'contract.log':'93e940df5faeb09145dda2b3356956c484c4f8a4f77d6138f23f93abb72c515b',
'output-sha.txt':'ef22da7dc8670d42923c657490fb0128d5f5300432f26320ce1290e713d47083',
'metrics-proof.log':'5cfa3a4356850e908dfd82b1c29ce76d87456bfe7562f7e9c9a717ecd674e3a5',
'NetworkReadinessProbe.jar':METRICS_SHA}
EMPTY='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
JAR={
'META-INF/':EMPTY,'META-INF/MANIFEST.MF':'b2cf9a7f2c47c219e6e1214f70b16349884be0541aa6c3d088ee24fed76a5b0f',
'org/':EMPTY,'org/powernukkitx/':EMPTY,'org/powernukkitx/terra/':EMPTY,'org/powernukkitx/terra/probe/':EMPTY,
'org/powernukkitx/terra/probe/R16NetworkReadinessProbe.class':'761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21',
'org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class':'a9253b9c027758906e4f1cfbc511c90b83eb9f0acc0d1ac2ce97a4382b60dc53',
'plugin.yml':'6ce2d47db683a16aaa0c21a157a418c4945cb9947a5b814310e86a5e23f5b9d6'}
CORE={
'org/powernukkitx/level/Level.class':'1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01',
'org/powernukkitx/level/PlayerChunkManager.class':'3f5539749918d335f8b98bf68f59584cae50c230241ca431745dcd5d3525668c',
'org/powernukkitx/level/generator/ChunkGenerationManager.class':'af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35',
'org/powernukkitx/level/lighting/InitialLightingManager.class':'9aa7204e8c540633aabc0791c5c4f7ff5e87510a0890a1c7831baf923cc75c3a',
'org/powernukkitx/scheduler/ServerScheduler.class':'a4c95759a66ddad917ebc438e4fa2494fe4e2c0a24f6413df7b128257e3eccf8'}
ADAPTER={
'org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.class':'b00e63edfae06e3437b807639e68540a04c614557bfd3d3da7b658abed3e0d94',
'org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler.class':'fc916edd914b025b1e8e4bd1298519cf79c4fdfc9c911936794e245fbe7b79b6'}
def check_hashes(z,expected):
    names=z.namelist();assert len(names)==len(set(names))==len(expected) and set(names)==set(expected) and z.testzip() is None
    assert {n:H(z.read(n)) for n in names}==expected
def main(argv):
    a,frozen,fixture,adapter,out,proof=map(Path,argv)
    raw=a.read_bytes();assert len(raw)==34826 and H(raw)==OUTER_SHA
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        check_hashes(z,FILES)
        b=z.read('NetworkReadinessProbe.jar')
        assert len(b)==19555 and H(b)==METRICS_SHA
        native=json.loads(z.read('native-methods.json'))
        assert {k:len(v['methods']) for k,v in native.items()}=={'org/powernukkitx/level/Level':11,'org/powernukkitx/level/generator/ChunkGenerationManager':7,'org/powernukkitx/scheduler/ServerScheduler':2}
        logs=z.read('contract.log').decode()
        assert logs.count('P121_STAGE763_OWNER_PHASE_CONTRACTS expected=true windows=2positive+12negative noServerOrLevelStarted=true')==2
        assert logs.count('P121_STAGE763_OWNER_PHASE_CONTRACTS expected=false windows=2positive+12negative noServerOrLevelStarted=true')==6
        assert logs.count('P121_STAGE763_PROFILE_READY nativeLevelSHA='+CORE['org/powernukkitx/level/Level.class']+' noCoreOverlay=true')==2
    with zipfile.ZipFile(io.BytesIO(b)) as z:check_hashes(z,JAR)
    assert H(frozen.read_bytes())=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
    with zipfile.ZipFile(frozen) as f,zipfile.ZipFile(fixture) as g,zipfile.ZipFile(adapter) as a:
        assert all(H(f.read(n))==H(g.read(n))==h for n,h in CORE.items())
        assert all(H(a.read(n))==h for n,h in ADAPTER.items())
        assert not any('EarlyBarrierEvent760' in n or 'Stage763OwnerPhaseProbe' in n for n in g.namelist()+a.namelist())
        assert not any(n in g.namelist() or n in a.namelist() for n in JAR if n.endswith('.class'))
    with out.open('xb') as f:f.write(b)
    report={'sourceBuildRun':53266781389,'sourceArtifact':18453550529,'sourceArtifactSHA256':OUTER_SHA,'metricsJarSHA256':METRICS_SHA,
      'metricsEntries':JAR,'nativeCorePinnedUnchanged':CORE,'nativeAdapterPinnedUnchanged':ADAPTER,'nativeCoreOrAdapterOverlayHere':False,'productionAcceptance':False}
    proof.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE767_EXACT_METRICS_ARTIFACT',json.dumps(report,sort_keys=True))
if __name__=='__main__':main(sys.argv[1:])
