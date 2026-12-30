#!/usr/bin/env python3
"""Actual red/green terrain serializer failure with native loaded chunk.
Use only the previous marked disposable private group seed.
"""
import argparse,pathlib,runpy,subprocess
HERE=pathlib.Path(__file__).resolve().parent
OLD='15a0cbc9a96d65a95ca6f907a3db85e2f5c63cfc246392cda0a24ce8a004532b'
NEW='ee1af3f334e49b6ad5861e40af8fd3fbc3ff15a27811c92231c75fc80111bd81'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('old','new','jdk','source','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();old,new,jdk,src,out=(getattr(a,n).resolve() for n in ('old','new','jdk','source','output'))
    m=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'))
    sha=m['sha'];assert sha(old)==OLD and sha(new)==NEW and not out.exists()
    assert (src/'.pnxterra-private-group-fixture').read_text()==m['mark'](src)
    initial={x.relative_to(src):sha(x) for x in (src/'worlds').rglob('*') if x.is_file()}
    out.mkdir();cl=out/'classes';cl.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(old),'-d',str(cl),str(HERE/'NativePrivateGroupCheckpointProbe.java'),str(HERE/'InspectPrivateGroupCheckpoint.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativePrivateGroupCheckpointProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativePrivateGroupCheckpointProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    for name,core,result in [('red',old,'SWALLOWED'),('green',new,'REFUSED')]:
        case=out/(name+'-killed');m['make'](case,jar,src)
        m['run'](case,core,jdk/'bin/java','serializer-fault','PRIVATE_GROUP_STRICT_TERRAIN_'+result,True)
        m['offline'](case,core,cl,jdk/'bin/java','old')
    assert all(sha(src/p)==s for p,s in initial.items()),'stopped source modified'
if __name__=='__main__':main()
