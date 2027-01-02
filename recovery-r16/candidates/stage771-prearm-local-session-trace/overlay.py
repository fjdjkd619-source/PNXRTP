#!/usr/bin/env python3
import pathlib,zipfile,hashlib,sys,json
base,classes,out,proof=map(pathlib.Path,sys.argv[1:])
p='org/powernukkitx/network/process/handler/'
h=lambda b:hashlib.sha256(b).hexdigest()
changes={x.relative_to(classes).as_posix():x.read_bytes() for x in classes.rglob('*.class')}
assert changes and all(n.startswith((p+'LoginHandler',p+'Stage771PrearmTrace')) for n in changes)
assert p+'LoginHandler.class' in changes and p+'Stage771PrearmTrace.class' in changes and p+'Stage771PrearmTrace$TraceCounter.class' in changes
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out,'w') as b:
    assert a.testzip() is None and len(a.namelist())==len(set(a.namelist()))
    for e in a.infolist(): b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    for n in sorted(set(changes)-set(a.namelist())):
        e=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));e.create_system=3;e.external_attr=0o100644<<16;e.compress_type=zipfile.ZIP_DEFLATED
        b.writestr(e,changes[n],compresslevel=6)
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
    assert b.testzip() is None and len(b.namelist())==len(set(b.namelist()))
    old=set(a.namelist());new=set(b.namelist())
    diff={n for n in old if a.read(n)!=b.read(n)}
    assert old<=new and diff<=set(changes) and new-old==set(changes)-old
    assert all(b.read(n)==v for n,v in changes.items())
    assert p+'LoginHandler.class' in diff
    assert all(n.startswith(p+'Stage771PrearmTrace') for n in new-old)
    evidence={"baseFixtureSHA":h(base.read_bytes()),"candidateFixtureSHA":h(out.read_bytes()),"baseEntries":len(old),"unchanged":len(old-diff),"changed":{n:h(b.read(n)) for n in sorted(diff)},"added":{n:h(b.read(n)) for n in sorted(new-old)},"allOtherEntriesExact":True,"nativeRun":False}
proof.write_text(json.dumps(evidence,indent=2,sort_keys=True)+"\n")
print("P121_STAGE771_OVERLAY",json.dumps(evidence,sort_keys=True))
