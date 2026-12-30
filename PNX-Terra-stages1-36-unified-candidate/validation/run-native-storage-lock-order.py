#!/usr/bin/env python3
"""Actual native LevelDB storage monitor lock order, red/green marked worlds."""
import argparse,pathlib,runpy,subprocess
HERE=pathlib.Path(__file__).resolve().parent
OLD='ee1af3f334e49b6ad5861e40af8fd3fbc3ff15a27811c92231c75fc80111bd81'
NEW='18c5509130db8d2bfd64ddb6de870fbd916a3a717e691133e4c88e1c614cbfa2'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('old','new','jdk','output'):p.add_argument(n,type=pathlib.Path)
    a=p.parse_args();old,new,jdk,out=(getattr(a,n).resolve() for n in ('old','new','jdk','output'))
    m=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'))
    assert m['sha'](old)==OLD and m['sha'](new)==NEW and not out.exists()
    out.mkdir();cl=out/'classes';cl.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(old),'-d',str(cl),str(HERE/'NativeStorageLockOrderProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeStorageLockOrderProbe\nversion: "1.0.0"\nmain: org.powernukkitx.level.format.leveldb.NativeStorageLockOrderProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    for name,core,kill in [('red',old,True),('green',new,False)]:
        case=out/name;m['make'](case,jar)
        m['run'](case,core,jdk/'bin/java','lock-'+name,'NATIVE_STORAGE_LOCK_ORDER_'+name.upper(),kill=kill)
if __name__=='__main__':main()
