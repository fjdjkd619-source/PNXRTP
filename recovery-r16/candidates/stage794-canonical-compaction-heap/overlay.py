#!/usr/bin/env python3
"""Stage794 exact independent JAR overlay, no production deployment."""
import copy,hashlib,io,json,pathlib,sys,zipfile,stat
sha=lambda b:hashlib.sha256(b).hexdigest()
src,classes,out=map(pathlib.Path,sys.argv[1:])
assert sha(src.read_bytes())=="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"
P="org/powernukkitx/terra/crosschunk/journal/"
changed={P+"PlacementJournal.class",P+"JournalEventSpool.class",P+"JournalMaintenanceGate.class"}
added={P+"CanonicalCompactionAdmission794.class",P+"CanonicalCompactionAdmission794$PreAdmissionRefused.class"}
replacement={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob("*.class")}
assert set(replacement)==changed|added
with zipfile.ZipFile(src) as z:
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    entries={i.filename:i for i in z.infolist()}
    for n in entries:
        q=pathlib.PurePosixPath(n)
        assert not q.is_absolute() and ".." not in q.parts and "\\" not in n
    assert changed<=entries.keys() and not added&entries.keys()
    def build():
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as w:
            for n,i in entries.items():
                w.writestr(copy.copy(i),replacement[n] if n in changed else z.read(n))
            for n in sorted(added):
                i=zipfile.ZipInfo(n,date_time=(2027,1,2,0,0,0));i.create_system=3
                i.external_attr=(stat.S_IFREG|0o644)<<16;i.compress_type=zipfile.ZIP_DEFLATED
                w.writestr(i,replacement[n])
        return buf.getvalue()
    b=build();assert b==build()
    with zipfile.ZipFile(io.BytesIO(b)) as n:
        assert n.testzip() is None and len(n.namelist())==len(set(n.namelist())) and set(n.namelist())==entries.keys()|added
        delta={k for k in entries if z.read(k)!=n.read(k)}
        assert delta==changed
        assert all(n.read(k)==replacement[k] for k in changed|added)
        assert all(n.getinfo(k).external_attr==entries[k].external_attr for k in entries)
        proof={"oldSha":sha(src.read_bytes()),"candidateSha":sha(b),"candidateBytes":len(b),
          "changed":{k:[sha(z.read(k)),sha(n.read(k))] for k in sorted(changed)},
          "added":{k:sha(n.read(k)) for k in sorted(added)},"unchanged":len(entries)-len(changed),
          "allPriorOtherFilesExact":True,"deterministicTwice":True,"nativeRun":False,"productionAcceptance":False}
out.mkdir(parents=True,exist_ok=False)
(out/"PNX-Terra-Stage794-UNACCEPTED.jar").write_bytes(b)
(out/"overlay-proof.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
print(json.dumps(proof,sort_keys=True))
