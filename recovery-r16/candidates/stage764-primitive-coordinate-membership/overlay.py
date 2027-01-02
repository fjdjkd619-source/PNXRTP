#!/usr/bin/env python3
"""Stage764 exact frozen two-jar overlay; class-only evidence, no deployable package."""
import hashlib,json,sys,zipfile,zlib
from pathlib import Path
C="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"
A="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"
BM="org/powernukkitx/level/generator/object/BlockManager.class"
T="org/powernukkitx/level/generator/object/Stage764CoordinateTrace.class"
W="org/powernukkitx/terra/delegate/PNXServerWorld.class"
P="org/powernukkitx/terra/delegate/Stage764CoordinatePermit.class"
sha=lambda b:hashlib.sha256(b).hexdigest()
def file_sha(p):
    with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def one(before,root,after,expected,changed,added):
    assert file_sha(before)==expected
    classes={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*.class")}
    assert set(classes)==changed|added
    with zipfile.ZipFile(before) as a,zipfile.ZipFile(after,"x") as b:
        names=a.namelist();assert len(names)==len(set(names)) and a.testzip() is None
        assert changed<=set(names) and not added&set(names)
        for e in a.infolist():b.writestr(e,classes[e.filename] if e.filename in classes else a.read(e))
        for n in sorted(added):
            e=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0))
            e.create_system=3;e.external_attr=0o100644<<16;e.compress_type=zipfile.ZIP_DEFLATED
            b.writestr(e,classes[n],compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    with zipfile.ZipFile(before) as a,zipfile.ZipFile(after) as b:
        assert b.testzip() is None and len(b.namelist())==len(set(b.namelist()))
        assert set(b.namelist())==set(a.namelist())|added
        assert {n for n in a.namelist() if sha(a.read(n))!=sha(b.read(n))}==changed
        assert all(b.read(n)==classes[n] for n in classes)
        for n in added:
            e=b.getinfo(n);assert e.date_time==(1980,1,1,0,0,0) and e.create_system==3 and e.external_attr>>16==0o100644 and e.compress_type==zipfile.ZIP_DEFLATED
        return {"sourceSHA256":expected,"fixtureSHA256":file_sha(after),"changed":sorted(changed),"added":sorted(added),"classSHA256":{n:sha(b.read(n)) for n in sorted(classes)},"retained":len(a.namelist())-len(changed),"addedMetadata":{"dateTime":[1980,1,1,0,0,0],"createSystem":3,"unixMode":"100644","compression":"DEFLATED","compressionLevel":6}}
if __name__=="__main__":
    assert len(sys.argv)==8
    core,adapter,core_dir,adapter_dir,new_core,new_adapter,proof=map(Path,sys.argv[1:])
    result={"productionAcceptance":False,"nativeRun":False,"selected":False,"defaultOFF":True,"rankOrAuthorityChange":False,"deterministicAddedZipMetadata":True,"zlibRuntimeVersion":zlib.ZLIB_RUNTIME_VERSION,
            "core":one(core,core_dir,new_core,C,{BM},{T}),"adapter":one(adapter,adapter_dir,new_adapter,A,{W},{P})}
    proof.write_text(json.dumps(result,indent=2)+"\n")
    print("P121_STAGE764_OVERLAY",json.dumps(result,sort_keys=True))
