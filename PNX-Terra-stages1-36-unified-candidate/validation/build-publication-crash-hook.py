#!/usr/bin/env python3
"""Build a test-only actual save-before-ACK kill boundary overlay, exact Stage69/V9.
No production classes or configuration files are modified on disk.
"""
import argparse,hashlib,subprocess,tempfile,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
REL='org/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser()
    for n in ('core','adapter','jdk','output'):p.add_argument(n,type=Path)
    a=p.parse_args()
    assert sha(a.core)=='84867ac7440a250ae897dc9115df08aae9d377b6910eecced937587dee46ed6a'
    assert sha(a.adapter)=='cdcce80d01ba3802066bf994a42fbc6ea5ddab95fc848cec0a8ee9014716f5f3'
    source=HERE.parent/'source'/(REL+'.java')
    assert sha(source)=='e5a4731009d96cd40d9f65079909ab741501706e619130375309d1608d058719'
    assert not a.output.exists()
    needle='            durableSaved = true;'
    instr='''            // TEST-ONLY exact disposable copy crash gate, never packaged in clean artifact.
            if (Boolean.getBoolean("pnxterra.testOnly.pauseAfterEastSave") && prepared.target.equals(new ChunkPos(1,0))) {
                var root=java.nio.file.Path.of(".").toRealPath();
                var marker=java.nio.file.Files.readString(root.resolve(".pnxterra-grouped-native-derived-fixture"));
                if(!marker.equals("pnxterra-grouped-native-derived-v1\\n"+root+"\\n"))throw new IOException("Wrong crash diagnostic marker");
                if(journalRead(journal,()->journal.isChunkApplied(worldKey,prepared.target,prepared.digest)))throw new IOException("East ACK unexpectedly present");
                System.out.println("PAUSE_AFTER_DURABLE_EAST_SAVE_BEFORE_ACK "+prepared.digest);
                System.out.flush();
                for(;;)Thread.sleep(1000L);
            }'''
    s=source.read_text();assert s.count(needle)==1
    with tempfile.TemporaryDirectory() as t:
        t=Path(t);src=t/'src'/(REL+'.java');src.parent.mkdir(parents=True)
        src.write_text(s.replace(needle,needle+'\n'+instr,1))
        classes=t/'classes';classes.mkdir()
        subprocess.run([str(a.jdk.resolve()/'bin/javac'),'--release','21','-J-XX:ActiveProcessorCount=1','-proc:none','-cp',str(a.core.resolve())+':'+str(a.adapter.resolve()),'-d',str(classes),str(src)],check=True)
        entry=REL+'.class'
        with zipfile.ZipFile(a.adapter) as orig,zipfile.ZipFile(a.output,'x') as out:
            assert orig.namelist().count(entry)==1
            for i in orig.infolist():out.writestr(i,(classes/entry).read_bytes() if i.filename==entry else orig.read(i))
        with zipfile.ZipFile(a.adapter) as orig,zipfile.ZipFile(a.output) as out:
            assert orig.namelist()==out.namelist()
            assert [n for n in orig.namelist() if orig.read(n)!=out.read(n)]==[entry]
    print('EXACT_ONE_CLASS_CRASH_HOOK',sha(a.output))
    assert sha(a.output)=='8779f6bfd1eb1c1630770643868ae593525815a0e262616b447878283f98a408'
if __name__=='__main__':main()
