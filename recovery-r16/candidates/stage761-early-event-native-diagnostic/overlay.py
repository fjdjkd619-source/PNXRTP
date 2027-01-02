#!/usr/bin/env python3
"""Exact corrected Stage760d build artifact class overlay onto disposable auth/UUID + Stage712 fixture only."""
import hashlib,json,sys,zipfile
from pathlib import Path
C="org/powernukkitx/level/generator/ChunkGenerationManager.class"
P="org/powernukkitx/level/PlayerChunkManager.class"
S="org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler.class"
H="org/powernukkitx/level/generator/EarlyBarrierEvent760"
SOURCE_CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"
SOURCE_ADAPTER="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"
OLD={C:"af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35",
     P:"3f5539749918d335f8b98bf68f59584cae50c230241ca431745dcd5d3525668c",
     S:"fc916edd914b025b1e8e4bd1298519cf79c4fdfc9c911936794e245fbe7b79b6"}
NEW={C:"ee76fd4dd9b222cf1a8c224cefde0e000f2aa3fa197e4d8e586be02f5a3b5813",
     P:"b5db141e684e3e684e60df79a9350396f396afc21d2cb85a36c121ac94adc0a0",
     S:"8e3d9b9e410eae340a634d60234a18b030094664222f11c3b664359edf51577d"}
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def overlay(before,after,classes,changed):
    with zipfile.ZipFile(before) as a,zipfile.ZipFile(after,'x') as b:
        names=a.namelist();assert len(names)==len(set(names)) and a.testzip() is None
        assert all(sha(a.read(n))==OLD[n] for n in changed)
        assert not any(n.startswith(H) or "ExactBarrierRank749" in n for n in names)
        assert set(classes)&set(names)==changed
        for e in a.infolist():b.writestr(e,classes[e.filename] if e.filename in classes else a.read(e))
        for n in sorted(set(classes)-set(names)):b.writestr(n,classes[n],compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(before) as a,zipfile.ZipFile(after) as b:
        assert b.testzip() is None and len(b.namelist())==len(set(b.namelist())) and set(a.namelist())<=set(b.namelist())
        diff={n for n in a.namelist() if sha(a.read(n))!=sha(b.read(n))}
        added=set(b.namelist())-set(a.namelist())
        assert diff==changed and added==set(classes)-changed
        assert all(b.read(n)==v for n,v in classes.items())
    return {'baselineSHA256':fs(before),'combinedFixtureSHA256':fs(after),'changed':sorted(diff),'added':sorted(added),'classes':{n:sha(v) for n,v in classes.items()}}
def main():
    assert len(sys.argv)==8
    art,pins_path,core_before,adapter_before,core_after,adapter_after,proof_path=map(Path,sys.argv[1:])
    pins=json.loads(pins_path.read_text())
    assert art.stat().st_size==pins['artifactSize'] and fs(art)==pins['artifactSHA256']
    with zipfile.ZipFile(art) as z:
        names=z.namelist();assert len(names)==len(set(names))==21 and z.testzip() is None
        p=json.loads(z.read('overlay-proof.json'))
        assert {k:p[k] for k in ('productionAcceptance','nativeRun','selected','rankOrAuthorityChange','defaultOFF')}=={
            'productionAcceptance':False,'nativeRun':False,'selected':False,'rankOrAuthorityChange':False,'defaultOFF':True}
        assert p['core']['sourceSHA256']==SOURCE_CORE and p['adapter']['sourceSHA256']==SOURCE_ADAPTER
        assert p['core']['fixtureSHA256']==pins['coreOverlaySHA256'] and p['adapter']['fixtureSHA256']==pins['adapterOverlaySHA256']
        assert set(p['core']['changed'])=={C,P} and len(p['core']['added'])==8 and H+'.class' in p['core']['added']
        assert all(n==H+'.class' or n.startswith(H+'$') for n in p['core']['added'])
        assert set(p['adapter']['changed'])=={S} and not p['adapter']['added']
        assert p['core']['classSHA256']==pins['coreClassSHA256'] and p['adapter']['classSHA256']==pins['adapterClassSHA256']
        assert p['core']['classSHA256'][C]==NEW[C] and p['core']['classSHA256'][P]==NEW[P] and p['adapter']['classSHA256'][S]==NEW[S]
        core={n:z.read('core-classes/'+n) for n in p['core']['classSHA256']}
        adapter={n:z.read('adapter-classes/'+n) for n in p['adapter']['classSHA256']}
        assert {n:sha(v) for n,v in core.items()}==p['core']['classSHA256']
        assert {n:sha(v) for n,v in adapter.items()}==p['adapter']['classSHA256']
        assert set(n for n in names if n.startswith('core-classes/'))=={'core-classes/'+n for n in core}
        assert set(n for n in names if n.startswith('adapter-classes/'))=={'adapter-classes/'+n for n in adapter}
        assert z.read('transform.log').count(b'P121_STAGE760_INVERSE_EXACT')==3
        assert b'P121_STAGE760_SAME_METHODREF adapter adapter 948 3' in z.read('same-methodref.log')
        assert b'P121_STAGE760_SAME_METHODREF pcm owner 872 5' in z.read('same-methodref.log')
        for mode,active in [('off','false'),('active','true')]:
            log=z.read(mode+'-contract.log').decode()
            assert 'P121_STAGE760_ROOT_TOKEN_QUOTA_CONTRACT_PASS' in log
            assert 'P121_STAGE760_FIXTURE_GUARD_PASS' in log
            assert 'P121_STAGE760_ACTUAL_PLUGIN_LOADER_LINK_PASS activeFixture='+active+' nativeTokenContract=true' in log
            assert 'active='+active+' nativeServer=false' in log and 'P121_STAGE760_CONTRACT_PASS Java=25' in log
    result={'buildArtifact':pins,'core':overlay(core_before,core_after,core,{C,P}),
        'adapter':overlay(adapter_before,adapter_after,adapter,{S}),
        'rankOrAuthorityChange':False,'productionAcceptance':False,'liveDeploy':False,'nativeRunAtComposition':False}
    proof_path.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE761_EXACT_DIAGNOSTIC_COMPOSITION',json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
