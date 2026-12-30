#!/usr/bin/env python3
"""Build a separate diagnostic adapter from exact Study07 binary/source. Never a release."""
import argparse,hashlib,subprocess,tempfile,shutil,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
CORE='5c6feb78e6e9b372b5e4dbfa95a9fde157f180c3e45712c8ce900a799363fbdc'
ADAPTER='da64c50a7a32b4882d804add4210fed90e7860be5064bde10df544f74f61884c'
PKG='org/powernukkitx/terra/crosschunk/journal/'
SOURCES={'PlacementJournal':'28aafc10abf6cf0f9d43bfc2eff2079ef7f37987b17470fef2dc049290d980ed','JournalShardedIndex':'a8914ae198ecbd1490d0bc9342874a3a9b27cbfe2922522514b1b9d47fd081ab'}
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def historical_source(rel,digest):
    # Historical Study07 fixtures must not silently compile the latest production
    # source against a pinned old binary. Prefer the exact checkout; otherwise
    # recover the pinned bytes from the local history (with SHA verification).
    original=HERE.parent/'source'/rel
    if sha(original)==digest:return original.read_bytes()
    repo=HERE.parents[1]
    path=str(original.relative_to(repo))
    refs=subprocess.check_output(['git','log','--format=%H','--',path],cwd=repo,text=True).splitlines()
    for ref in refs:
        result=subprocess.run(['git','show',f'{ref}:{path}'],cwd=repo,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
        if result.returncode==0 and hashlib.sha256(result.stdout).hexdigest()==digest:return result.stdout
    raise ValueError(f'pinned Study07 source unavailable in local history: {path} (expected {digest})')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('core','adapter','jdk','output'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--reuse-preflight',action='store_true',help='separate v4 identity-reuse experiment');a=p.parse_args();core,adapter,jdk,out=(getattr(a,k).resolve() for k in ('core','adapter','jdk','output'));require(not out.exists() and sha(core)==CORE and sha(adapter)==ADAPTER,'exact Study07 binaries and fresh output required')
    with tempfile.TemporaryDirectory() as t:
        work=Path(t);classes=work/'classes';classes.mkdir();src=[]
        for name,digest in SOURCES.items():
            rel=PKG+name+'.java';dest=work/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(historical_source(rel,digest));require(sha(dest)==digest,'unexpected source '+name);src.append(str(dest))
        subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-leveldb-derived-index.patch')],cwd=work,check=True)
        fixture=work/PKG/'FixtureLevelDbDerivedIndex.java';shutil.copy2(HERE/'FixtureLevelDbDerivedIndex.java',fixture)
        if a.reuse_preflight:
            subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-leveldb-preflight-reuse.patch')],cwd=work,check=True)
        subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-J-XX:ActiveProcessorCount=1','-Xlint:all','-Werror','-cp',str(core)+':'+str(adapter),'-d',str(classes),*src,str(fixture)],check=True)
        replacements={f.relative_to(classes).as_posix() for f in classes.rglob('*.class')};allowed=tuple(PKG+n for n in (*SOURCES,'FixtureLevelDbDerivedIndex'))
        require(replacements and all(n.startswith(allowed) for n in replacements),'unexpected compiled classes');candidate=work/'candidate.jar'
        with zipfile.ZipFile(adapter) as old,zipfile.ZipFile(candidate,'x') as new:
            new.comment=old.comment
            for info in old.infolist():new.writestr(info,(classes/info.filename).read_bytes() if info.filename in replacements else old.read(info))
            for name in sorted(replacements-set(old.namelist())):new.write(classes/name,name)
        with zipfile.ZipFile(adapter) as old,zipfile.ZipFile(candidate) as new:
            oldkeys,newkeys=set(old.namelist()),set(new.namelist());require(oldkeys<=newkeys and newkeys-oldkeys<=replacements,'unexpected JAR members');require(len(old.namelist())==len(oldkeys) and len(new.namelist())==len(newkeys),'duplicate JAR entry');delta={n for n in oldkeys if old.read(n)!=new.read(n)}|newkeys-oldkeys;require(delta<=replacements and all(PKG+n+'.class' in delta for n in (*SOURCES,'FixtureLevelDbDerivedIndex')),'unexpected JAR delta')
        with out.open('xb') as f,candidate.open('rb') as g:shutil.copyfileobj(g,f)
    print('FIXTURE_DERIVED_BATCH_ADAPTER_ONLY sha256='+sha(out)+' changedAdded='+str(sorted(delta)))
if __name__=='__main__':main()
