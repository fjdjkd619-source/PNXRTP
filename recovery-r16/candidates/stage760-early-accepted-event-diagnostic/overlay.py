#!/usr/bin/env python3
"""Byte-exact entry proof for isolated two-JAR build fixture; never package a deployable ZIP."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"
ADAPTER="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0"
M="org/powernukkitx/level/generator/ChunkGenerationManager.class"
P="org/powernukkitx/level/PlayerChunkManager.class"
H="org/powernukkitx/level/generator/EarlyBarrierEvent760"
S="org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler.class"

def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with open(p,"rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def one(before,root,after,expected_sha,changed,helper):
    assert file_sha(before)==expected_sha
    additions={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*.class")}
    assert set(changed)<=additions.keys()
    if helper:
        assert H+".class" in additions
        assert all(n in changed or n==H+".class" or n.startswith(H+"$") for n in additions)
    else:
        assert additions.keys()==changed
    with zipfile.ZipFile(before) as a,zipfile.ZipFile(after,"x") as b:
        names=a.namelist()
        assert len(names)==len(set(names)) and a.testzip() is None
        assert not any(n.startswith(H) for n in names)
        for e in a.infolist():
            b.writestr(e,additions[e.filename] if e.filename in additions else a.read(e))
        for n in sorted(set(additions)-set(names)):
            b.writestr(n,additions[n],compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(before) as a,zipfile.ZipFile(after) as b:
        assert b.testzip() is None and len(b.namelist())==len(set(b.namelist()))
        assert not set(a.namelist())-set(b.namelist())
        diff={n for n in a.namelist() if sha(a.read(n))!=sha(b.read(n))}
        added=set(b.namelist())-set(a.namelist())
        assert diff==changed and added==set(additions)-changed
        assert helper==bool(added)
        assert all(b.read(n)==additions[n] for n in additions)
        return {"sourceSHA256":expected_sha,"fixtureSHA256":file_sha(after),
                "changed":sorted(diff),"added":sorted(added),"classSHA256":{n:sha(b.read(n)) for n in sorted(additions)}}

if __name__=="__main__":
    assert len(sys.argv)==8
    core,adapter,core_dir,adapter_dir,new_core,new_adapter,proof=map(Path,sys.argv[1:])
    result={"productionAcceptance":False,"nativeRun":False,"selected":False,
            "rankOrAuthorityChange":False,"defaultOFF":True,
            "core":one(core,core_dir,new_core,CORE,{M,P},True),
            "adapter":one(adapter,adapter_dir,new_adapter,ADAPTER,{S},False)}
    proof.write_text(json.dumps(result,indent=2)+"\n")
    print("P121_STAGE760_OVERLAY",json.dumps(result,sort_keys=True))
