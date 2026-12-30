#!/usr/bin/env python3
"""Build a separate V5 diagnostic overlay. Requires a verified grouping-base artifact;
the expected SHA is explicit because clean CI byte hashes change on rebuild.
The canonical journal sources are pinned. Nothing is staged into release builds."""
import argparse, hashlib, subprocess, shutil, tempfile, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
PKG='org/powernukkitx/terra/crosschunk/journal/'
SOURCES={
    'PlacementJournal':'8b2cb5bd5626630bd3a7ba786df25337a27f88d5f6310e0aff2f2dfd6f4fb569',
    'JournalShardedIndex':'a8914ae198ecbd1490d0bc9342874a3a9b27cbfe2922522514b1b9d47fd081ab',
}
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('core','adapter','jdk','output'):parser.add_argument('--'+name,required=True,type=Path)
    for name in ('core-sha','adapter-sha'):parser.add_argument('--'+name,required=True)
    parser.add_argument('--cold-recovery',action='store_true',help='separate V6 constructor-only replay grouping')
    parser.add_argument('--cold-plan',action='store_true',help='separate V7 bounded ordered cold plan, grouped scratch spool and owned-value admission')
    parser.add_argument('--buffered-read',action='store_true',help='separate V8 buffered CRC-checked WAL reads')
    parser.add_argument('--borrow-envelope',action='store_true',help='separate V9 exclusive recovery child lease proof')
    a=parser.parse_args();
    require(not a.borrow_envelope or a.buffered_read,'V9 requires V8 diagnostic')
    require(not a.buffered_read or a.cold_plan,'V8 requires V7 cold planning')
    require(not a.cold_plan or a.cold_recovery,'V7 requires V6 cold grouping')
    sources=dict(SOURCES)
    if a.cold_plan:sources['JournalEventSpool']='1c532f8b4e782e963d6aa3c14a755c0485d8f2dd91619c1f5395644944bc1485'
    if a.borrow_envelope:sources.update(JournalHeapBudget='d0036e327699b0b64e78c9e3a43642fc6eaac8df5d05a13cdc11a84eaccb5a0f',JournalMaintenanceGate='8f72039973cca0bcfee2cd16b26dc8283eedd44a0adb707330def3c32a2c57a2')
    core,adapter,jdk,out=(getattr(a,k).resolve() for k in ('core','adapter','jdk','output'))
    require(not out.exists() and sha(core)==a.core_sha and sha(adapter)==a.adapter_sha,'exact verified base artifact and fresh output required')
    with zipfile.ZipFile(adapter) as z:
        require(PKG+'DiagnosticAnchorPlacementBuffer.class' in z.namelist() and PKG+'FixtureGroupedLevelDbDerivedIndex.class' not in z.namelist(),'base grouping adapter required, no prior V5')
    with tempfile.TemporaryDirectory() as t:
        work=Path(t);classes=work/'classes';classes.mkdir();src=[]
        for name,digest in sources.items():
            rel=PKG+name+'.java';original=HERE.parent/'source'/rel
            if sha(original)==digest:
                data=original.read_bytes()
            else:
                repo=HERE.parents[1];relative=str(original.relative_to(repo))
                data=None
                for ref in subprocess.check_output(['git','log','--format=%H','--',relative],cwd=repo,text=True).splitlines():
                    candidate=subprocess.run(['git','show',f'{ref}:{relative}'],cwd=repo,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
                    if candidate.returncode==0 and hashlib.sha256(candidate.stdout).hexdigest()==digest:
                        data=candidate.stdout;break
                require(data is not None,'exact historical source unavailable: '+name)
            dest=work/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data);src.append(str(dest))
        subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-grouped-native-v5.patch')],cwd=work,check=True)
        fixture=work/PKG/'FixtureGroupedLevelDbDerivedIndex.java';shutil.copy2(HERE/fixture.name,fixture)
        if a.cold_recovery:
            subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-grouped-native-v6-cold.patch')],cwd=work,check=True)
        if a.cold_plan:
            subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-grouped-native-v7-plan.patch')],cwd=work,check=True)
        if a.buffered_read:
            subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-grouped-native-v8-buffered.patch')],cwd=work,check=True)
        if a.borrow_envelope:
            subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'fixture-grouped-native-v9-envelope.patch')],cwd=work,check=True)
        subprocess.run([str(jdk/'bin/javac'),'--release','21','-proc:none','-J-XX:ActiveProcessorCount=1','-Xlint:all','-Werror','-cp',str(core)+':'+str(adapter),'-d',str(classes),*src,str(fixture)],check=True)
        replacements={f.relative_to(classes).as_posix() for f in classes.rglob('*.class')}
        allowed=tuple(PKG+n for n in (*sources,'FixtureGroupedLevelDbDerivedIndex'))
        require(replacements and all(n.startswith(allowed) for n in replacements),'unexpected compiled classes')
        candidate=work/'out.jar'
        with zipfile.ZipFile(adapter) as old,zipfile.ZipFile(candidate,'x') as new:
            new.comment=old.comment
            for info in old.infolist():new.writestr(info,(classes/info.filename).read_bytes() if info.filename in replacements else old.read(info))
            for name in sorted(replacements-set(old.namelist())):new.write(classes/name,name)
        with zipfile.ZipFile(adapter) as old,zipfile.ZipFile(candidate) as new:
            before,after=set(old.namelist()),set(new.namelist())
            require(before<=after and len(before)==len(old.namelist()) and len(after)==len(new.namelist()),'jar inventory mismatch')
            delta={n for n in before if old.read(n)!=new.read(n)}|after-before
            require(delta<=replacements and all(PKG+n+'.class' in delta for n in (*sources,'FixtureGroupedLevelDbDerivedIndex')),'unexpected JAR delta')
        with out.open('xb') as f,candidate.open('rb') as g:shutil.copyfileobj(g,f)
    print(('GROUPED_NATIVE_V9_ENVELOPE_ONLY' if a.borrow_envelope else 'GROUPED_NATIVE_V8_BUFFERED_ONLY' if a.buffered_read else 'GROUPED_NATIVE_V7_COLD_PLAN_ONLY' if a.cold_plan else 'GROUPED_NATIVE_V6_COLD_ONLY' if a.cold_recovery else 'GROUPED_NATIVE_V5_ONLY')+' sha256='+sha(out)+' changedAdded='+str(sorted(delta)))
if __name__=='__main__':main()
