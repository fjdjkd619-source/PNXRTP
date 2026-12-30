#!/usr/bin/env python3
"""Build ONLY a disposable trace Core from the exact clean Stage214 binary and Stage229 source pin (unchanged two classes)."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

CORE_PIN = "503a9c3948aca9a77425f07b22b6228b2b0188f6"
CORE_SHA = "edbed75c448874b09939c5aebeffa36e65f98f0c161fd86e613861bd6b11c5c4"
SOURCES = {
    "org/powernukkitx/block/BlockFallable": "1ebbb58894603c7a63b8cb640b1170bf8781e49712b6f008a6adb816680b3fdb",
    "org/powernukkitx/entity/item/EntityFallingBlock": "bae5d7429efc74f9211cd3363ac09530455c0e6d3dcd296c9474b4278dbbca78",
}

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("core", "source", "jdk", "output"):
        p.add_argument("--"+key, required=True,type=Path)
    p.add_argument("--stage70",action="store_true",help="exact newer clean Stage70 Core, same two pinned source bytes")
    p.add_argument("--stage142",action="store_true",help="exact clean Stage142 Core, same two pinned source bytes")
    a=p.parse_args(); core,source,jdk,out=[getattr(a,k).resolve() for k in ("core","source","jdk","output")]
    require(not out.exists(), "existing output refused")
    require(not (a.stage70 and a.stage142), "select one exact clean core pin")
    if a.stage142:
        require(sha(core)=="d1825fcd43caec68da618cbff020eb790287b89b3bfb9af339aacc42ae610256", "unexpected clean Stage142 binary")
        require(subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()==CORE_PIN,"unexpected Core pin")
    elif a.stage70:
        require(sha(core)=="84867ac7440a250ae897dc9115df08aae9d377b6910eecced937587dee46ed6a", "unexpected Stage70 clean binary")
        require(subprocess.run(["git","-C",str(source),"merge-base","--is-ancestor","3bebe8d22ea9b460ca3026eef55c77cde86f46e8","HEAD"],check=False).returncode==0,"unexpected Stage70 source ancestry")
    else:
        require(sha(core)==CORE_SHA, "unexpected clean binary")
        require(subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()==CORE_PIN,"unexpected Core pin")
    with tempfile.TemporaryDirectory() as t:
        work=Path(t); classes=work/"classes"; classes.mkdir(); src=[]
        for name,digest in SOURCES.items():
            rel=Path("src/main/java")/(name+".java"); original=source/rel
            require(original.is_file() and not original.is_symlink() and sha(original)==digest,"unexpected source: "+name)
            dest=work/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(original,dest);src.append(str(dest))
        subprocess.run(["patch","--batch","--fuzz=0","-p1","-i",str(Path(__file__).with_name("native-gravel-trace-fixture.patch"))],cwd=work,check=True)
        subprocess.run([str(jdk/"bin/javac"),"--release","21","-proc:none","-J-XX:ActiveProcessorCount=1","-Xlint:all","-Werror","-cp",str(core),"-d",str(classes),*src],check=True)
        replacements={n+".class" for n in SOURCES};found={f.relative_to(classes).as_posix() for f in classes.rglob("*.class")}
        require(found==replacements,"unexpected compiled class set")
        candidate=work/"core.jar"
        # jar uf rewrites versioned module descriptors; preserve every unrelated
        # uncompressed member and its metadata rather than using that updater.
        with zipfile.ZipFile(core) as old,zipfile.ZipFile(candidate,"x") as new:
            new.comment=old.comment
            for info in old.infolist():
                new.writestr(info,(classes/info.filename).read_bytes() if info.filename in replacements else old.read(info))
        with zipfile.ZipFile(core) as old,zipfile.ZipFile(candidate) as new:
            require(set(old.namelist())==set(new.namelist()),"unexpected JAR member changes")
            require(len(old.namelist())==len(set(old.namelist())) and len(new.namelist())==len(set(new.namelist())),"duplicate member")
            delta={n for n in old.namelist() if old.read(n)!=new.read(n)}
            require(delta==replacements,"unexpected JAR byte delta: "+str(delta))
        with out.open("xb") as f,candidate.open("rb") as g: shutil.copyfileobj(g,f)
    print("NATIVE_GRAVEL_TRACE_FIXTURE_ONLY sha256="+sha(out)+" changed="+str(sorted(replacements)))

if __name__=="__main__": main()
