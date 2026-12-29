#!/usr/bin/env python3
"""Actual marked isolated native ordinary update leak red/green."""
import pathlib,runpy,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def main():
    core,jdk,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:4])
    mode=sys.argv[4];assert mode in ('ordinary-red','ordinary-green','ordinary-release') and not out.exists()
    h=runpy.run_path(str(HERE/'run-private-group-checkpoint.py'));make,run=h['make'],h['run']
    out.mkdir();cl=out/'classes';cl.mkdir()
    subprocess.run([str(jdk/'bin/javac'),'--release','21','-Xlint:all','-Werror','-proc:none','-cp',str(core),'-d',str(cl),str(HERE/'NativeHeldOrdinaryUpdatesProbe.java')],check=True)
    (cl/'plugin.yml').write_text('name: NativeHeldOrdinaryUpdatesProbe\nversion: "1.0.0"\nmain: org.powernukkitx.terra.validation.NativeHeldOrdinaryUpdatesProbe\napi: 3.0.0\nload: POSTWORLD\n')
    jar=out/'probe.jar';subprocess.run([str(jdk/'bin/jar'),'cf',str(jar),'-C',str(cl),'.'],check=True)
    w=out/'world-fixture';make(w,jar);run(w,core,jdk/'bin/java',mode,'HELD_ORDINARY_'+mode.split('-')[1].upper(),True)
if __name__=='__main__':main()
