#!/usr/bin/env python3
"""Stage796 exact raw composition of independent Stage712 and actual Stage794.
No native, no class rewrite, no host. Original sparse adapter stays immutable."""
import copy, hashlib, io, json, pathlib, sys, zipfile, stat
SHA703='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
SHA794='af2809137300b6816103136608f7ac96821d09d92da522465c4c6cbffc50348e'
CANDIDATE_OUTER='5b12072c488a7188de2f5e4c8468d2e596308d30df5c1fcbd6f4a72b3c8ab18d'
CHANGED={
  "org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.class": [
    "ce3ae895d3a3474a2ec5d089b1991127b78bf92fcc818395ba2d117ab565e910",
    "76775c8be29a400e8191d575eacf9dbe29bf6d99f8ee4f0379b7a4ce2a9e7739"
  ],
  "org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGate.class": [
    "0afcd7d1e2ee24dc663eb4c0b16f6021cc091e27a8c5cb85762eebce7b758ced",
    "a20455091a8a84dea8416b5f22a8e7138489e602848e9ca96b12a378f924ef6a"
  ],
  "org/powernukkitx/terra/crosschunk/journal/PlacementJournal.class": [
    "7556b5afdff483f70377e986d035c34cf8fd9078533f9ad56b395120dd912731",
    "bc69b0c584845babaeced8834fa8d6bd8510a848e6f02672e795dd999324f165"
  ]
}
ADDED={
  "org/powernukkitx/terra/crosschunk/journal/CanonicalCompactionAdmission794$PreAdmissionRefused.class": "45c1271e3e4b4903c751694023538ec08c9ab6b4ae757cd70377ac08644ce29b",
  "org/powernukkitx/terra/crosschunk/journal/CanonicalCompactionAdmission794.class": "c79704716e8dcd0fd1a9ad74c0c28901d136a3c14593a95ed6f1112438c5b26e"
}
S712='org/powernukkitx/terra/crosschunk/bounds/'
SPARSE_CHANGED={S712+'P121SparseReach.class':'181e10b7c5f3990fe1783d37e9fbacf2e3497b3a0779dab948b230c43f9881ce'}
SPARSE_ADDED={S712+'SparseVerifyMirror712.class':'bb3a80abd886a7e90a5ad50bfc94e9cf7aa5654151c1388d9bdf146b89091fc1',
             S712+'SparseVerifyMirror712$Entry.class':'59fc8cedc7b3d7f8b322fce9259a9ce9d3778af7c55d1c807cb1117056215ee3'}

def sha(b):return hashlib.sha256(b).hexdigest()
def members(z):
    assert z.testzip() is None
    d={i.filename:i for i in z.infolist()}
    assert len(d)==len(z.infolist())
    for name,i in d.items():
        p=pathlib.PurePosixPath(name)
        assert not p.is_absolute() and '..' not in p.parts and '\\' not in name
        assert stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG,stat.S_IFDIR)
    return d

def compose(base,sparse,outer):
    assert sha(base)==SHA703 and sha(outer)==CANDIDATE_OUTER and len(outer)==11616640
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        a=members(z);assert len(a)==8
        cand=z.read('stage794-output/PNX-Terra-Stage794-UNACCEPTED.jar')
        assert len(cand)==12588850 and sha(cand)==SHA794
        q=json.loads(z.read('stage794-output/overlay-proof.json'))
        assert q['changed']==CHANGED and q['added']==ADDED and q['candidateSha']==SHA794 and q['allPriorOtherFilesExact'] and q['deterministicTwice']
        assert b'P121_STAGE794_CONTRACTS_PASS enabled=true' in z.read('stage794-output/contracts-true.log')
    with zipfile.ZipFile(io.BytesIO(base)) as a,zipfile.ZipFile(io.BytesIO(sparse)) as b,zipfile.ZipFile(io.BytesIO(cand)) as c:
        aa,bb,cc=members(a),members(b),members(c)
        assert set(bb)==set(aa)|set(SPARSE_ADDED) and set(cc)==set(aa)|set(ADDED)
        assert {k for k in aa if a.read(k)!=b.read(k)}==set(SPARSE_CHANGED)
        assert {k for k in aa if a.read(k)!=c.read(k)}==set(CHANGED)
        assert not (set(SPARSE_CHANGED)|set(SPARSE_ADDED))&(set(CHANGED)|set(ADDED))
        for k,d in {**SPARSE_CHANGED,**SPARSE_ADDED}.items():assert sha(b.read(k))==d
        for k,(old,new) in CHANGED.items():assert sha(a.read(k))==sha(b.read(k))==old and sha(c.read(k))==new
        for k,d in ADDED.items():assert sha(c.read(k))==d
        # The checkpoint encoder/reader and heap-budget implementation are untouched.
        journal='org/powernukkitx/terra/crosschunk/journal/'
        for k,d in {'JournalCheckpoint.class':'4307df7930905721e75e1cc5afd77b379600f1274cefed433e56953acab00345',
                    'JournalHeapBudget.class':'d6f1f56c17a42551f2c23c565c342d11325301232f2f04ecf566e1a0374af925'}.items():
            assert sha(a.read(journal+k))==sha(b.read(journal+k))==sha(c.read(journal+k))==d
        def build():
            sink=io.BytesIO()
            with zipfile.ZipFile(sink,'w') as w:
                for k,info in bb.items():w.writestr(copy.copy(info),c.read(k) if k in CHANGED else b.read(k))
                for k in sorted(ADDED):w.writestr(copy.copy(cc[k]),c.read(k))
            return sink.getvalue()
        combined=build();assert combined==build()
        with zipfile.ZipFile(io.BytesIO(combined)) as d:
            dd=members(d);assert set(dd)==set(bb)|set(ADDED)
            assert {k for k in bb if b.read(k)!=d.read(k)}==set(CHANGED)
            assert all(d.read(k)==c.read(k) for k in set(CHANGED)|set(ADDED))
            assert all(dd[k].external_attr==bb[k].external_attr and dd[k].create_system==bb[k].create_system for k in bb)
            assert all(dd[k].external_attr==cc[k].external_attr and dd[k].create_system==cc[k].create_system for k in ADDED)
            # Exact inverse raw member set/bytes/modes to original Stage712; no binary repatch.
            inverse={k:(b.read(k) if k in CHANGED else d.read(k),dd[k].external_attr,dd[k].create_system) for k in dd if k not in ADDED}
            assert inverse=={k:(b.read(k),bb[k].external_attr,bb[k].create_system) for k in bb}
            proof={'stage703SHA256':SHA703,'sparseStage712SHA256':sha(sparse),'candidateStage794SHA256':SHA794,
                   'candidateOuterSHA256':CANDIDATE_OUTER,'combinedSHA256':sha(combined),'combinedBytes':len(combined),
                   'changed':CHANGED,'added':ADDED,'sparseRetained':{**SPARSE_CHANGED,**SPARSE_ADDED},
                   'unchangedSparseMembers':len(bb)-len(CHANGED),'exactRawInverse':True,'deterministicTwice':True,
                   'nativeRun':False,'productionAcceptance':False}
        return combined,proof

if __name__=='__main__':
    old,sparse,outer,out,report=map(pathlib.Path,sys.argv[1:])
    assert not out.exists() and not report.exists()
    combined,proof=compose(old.read_bytes(),sparse.read_bytes(),outer.read_bytes())
    out.write_bytes(combined);report.write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))
